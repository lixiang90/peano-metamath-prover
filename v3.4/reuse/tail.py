"""Finish holes from the recorded search frontier, without restarting the base search.

A late rule may discharge the *last* open goal of an already expanded state
using its visible assumptions. It is never a new branch in this mode. Every
goal unification and every attempted new assumption binding consumes a trial.
Storing the variable cost of each attempted rule permits exact subset replays.
"""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

from evolution.access import Access
from evolution.board import Problem, RigidHeads
from evolution.control import Controller, Guidance
from evolution.features import Space
from evolution.harness import Decisions
from evolution.match import bits
from evolution.proof import Derivation, replay, rules
from evolution.search import Answer, Budget
from evolution.terms import distinct, leaves, subst, unify

from .obstacles import run_queue


def bitset(ids):
    mask = 0
    for i in ids:
        if i < 0:
            raise ValueError("negative option")
        mask |= 1 << int(i)
    return mask


def flatten(g, entries, q, path, limit=30000):
    """A flat shelf contains proved rules whose own proofs use axioms only."""
    start = len(g.blueprints)
    stack = []
    for idx in reversed(path):
        if idx < 0:
            if -idx > len(q.premises):
                raise ValueError("unknown premise")
            stack.append((idx,))
            continue
        d = None if idx < start else entries[idx - start]
        arity = len((g.blueprints[idx].statement if d is None else d.q).premises)
        if len(stack) < arity:
            raise ValueError("truncated trace")
        params = [stack.pop() for _ in range(arity)]
        if d is None:
            part = (idx, *(v for p in params for v in p))
        else:
            if any(k >= start for k in d.path):
                raise ValueError("derived dependency in flat shelf")
            part = tuple(v for k in d.path for v in ((k,) if k >= 0 else params[-1 - k]))
        if len(part) > limit:
            raise ValueError("proof exceeds expansion bound")
        stack.append(part)
    if len(stack) != 1:
        raise ValueError("trailing steps")
    return Derivation(q, stack[0])


def audit_path(g, db, entries, q, path):
    if not path:
        return False
    replay(g, db, Derivation(q, tuple(path)))
    flat = flatten(g, entries, q, path)
    replay(g, g.blueprints, flat)
    return all(-1 - i in flat.path for i in range(len(q.premises)))


@dataclass(frozen=True, slots=True)
class Trial:
    idx: int
    cost: int
    rank: int
    depth: int
    path: tuple = ()

    def public(self):
        return self.idx, self.cost, self.rank, self.depth, self.path

    @classmethod
    def read(cls, row):
        return cls(*row[:4], tuple(row[4]))


def select(base, trials, mask, budget):
    """Exactly reproduce the first permitted completion, including exhaustion."""
    if base.path:
        return base, None
    used = base.tested
    for trial in trials:
        if not mask & (1 << trial.idx):
            continue
        used += trial.cost
        if used <= budget.tests and trial.path:
            return Answer(trial.path, base.expanded, used, "bridge"), trial.idx
        if used >= budget.tests:
            return Answer((), base.expanded, budget.tests, "limit"), None
    return Answer((), base.expanded, used, base.reason), None


class Index:
    """Lossless discrimination nets at *both* the goal and each premise slot."""

    def __init__(self, g, entries, depth=4):
        self.g = g
        self.entries = entries
        self.heads = RigidHeads(g.outputs, depth)
        self.full = (1 << len(entries)) - 1
        n = max((len(d.q.premises) for d in entries), default=0)
        self.slots = [RigidHeads(g.outputs, depth) for _ in range(n)]
        self.must = [0] * n
        for j, d in enumerate(entries):
            q = d.q
            self.heads.add(j, q.goal, q.sorts)
            for k, p in enumerate(q.premises):
                self.slots[k].add(j, p, q.sorts)
                self.must[k] |= 1 << j
        # An instance-local cache cannot retain other theories across job boundaries.
        self.shifted = lru_cache(maxsize=24000)(self._shift)

    def _shift(self, k, gap):
        return self.entries[k].q.shifted(gap)

    def prepare(self, rigid, mask):
        allowed = mask & self.full
        tables = []
        for k, index in enumerate(self.slots):
            # An assumption may be used more than once.
            if not allowed & self.must[k]:
                break
            merged = 0
            rows = []
            for t in rigid.premises:
                possible = index.mask(t, (), rigid.sorts)
                rows.append(possible)
                merged |= possible
            allowed &= ~self.must[k] | merged
            tables.append(rows)
        return allowed, tables


def application(index, problem, turn, idx, facts, offset, cap):
    """Simultaneously match a rule and the hypotheses it must consume.

    The cost of testing the conclusion is one. A lookup of an already exact
    assumption uses the same dictionary as the ordinary solver. Any additional
    binding obtained by unification costs another trial, even on a dead branch.
    """
    if cap < 1:
        raise ValueError("positive cap required")
    if len(turn.state.pending) != 1 or not turn.address:
        raise ValueError("not a proper final hole")
    state = turn.state
    goal = problem.rigid
    gap = len(state.types)
    rule = index.shifted(idx, gap)
    types = state.types + rule.sorts
    env = state.env.copy()
    valid = problem.valid
    constraints = state.dv + rule.dv
    outputs = index.g.outputs
    used = 1
    if not unify(turn.term, rule.goal, env, types, outputs, goal.sorts):
        return used, ()
    if constraints and distinct(constraints, env, valid) is None:
        return used, ()
    found = [None] * len(rule.premises)
    pending = []
    for j, t in enumerate(rule.premises):
        x = subst(t, env)
        ref = problem.facts.get(x)
        if ref is not None:
            found[j] = ref
        elif not any(v >= 0 for v in leaves(x)):
            return used, ()
        else:
            possible = [i for i, mask in enumerate(facts[j]) if mask & (1 << idx)]
            if not possible:
                return used, ()
            pending.append((len(possible), j, x, possible))
    pending.sort()

    def satisfy(at, e):
        nonlocal used
        if at == len(pending):
            return True
        _, j, term, possible = pending[at]
        x = subst(term, e)
        ref = problem.facts.get(x)
        if ref is not None:
            found[j] = ref
            return satisfy(at + 1, e)
        if not any(v >= 0 for v in leaves(x)):
            return False
        for i in possible:
            if used >= cap:
                break
            used += 1
            other = e.copy()
            if not unify(x, goal.premises[i], other, types, outputs, goal.sorts):
                continue
            if constraints and distinct(constraints, other, valid) is None:
                continue
            found[j] = -1 - i
            if satisfy(at + 1, other):
                return True
        return False

    if not satisfy(0, env):
        return used, ()
    address = turn.address
    trace = [*state.steps, (address, offset + idx)]
    trace.extend(((*address, i), v) for i, v in enumerate(found))
    return used, tuple(v for _, v in sorted(trace))


class Engine:
    """One unchanged foreground solver and a selectable collection of completion rules."""

    def __init__(self, g, model, prior, entries, settings, *, check=True):
        self.g = g
        self.model = model
        self.prior = prior
        self.extra = entries
        self.offset = len(g.blueprints) + len(prior)
        self.library = [*prior, *entries]
        self.db = rules(g, self.library) if check else None
        self.index = Index(g, entries)
        self.budget = Budget(**settings["budget"])
        self.guide = settings["guide"]
        self.decisions = Decisions(**settings["decisions"])
        self.cap = settings.get("cap", 10)
        self.committed = settings.get("committed", 0)
        if not 0 <= self.committed <= len(prior):
            raise ValueError("incomplete first generation")
        end = len(prior) - self.committed
        self.first = Index(g, prior[end:]) if self.committed else None
        self.controller = Controller(Space(g), model, prior[:end])
        self.controller.pointwise = True
        self.controller.solver.access = Access(settings.get("access", "smaller"))
        self.stats = Counter()

    def search(self, q):
        c = self.controller
        problem = Problem(c.solver, q, None, self.budget)
        guidance = None if self.guide == "none" else Guidance(c, q, self.decisions, self.guide)
        goals = []

        def observe(turn):
            if turn.address and len(turn.state.pending) == 1 and len(turn.address) < self.budget.height:
                goals.append(turn)

        base = run_queue(problem, guidance, observe)
        if self.first is not None:
            tape = self.scan(
                base,
                problem,
                goals,
                self.first.full,
                index=self.first,
                offset=self.offset - self.committed,
            )
            base, j = select(base, tape, self.first.full, self.budget)
            self.stats.update(first=int(j is not None), first_tests=sum(v.cost for v in tape))
        self.stats.update(
            queries=1,
            solved=int(bool(base.path)),
            expanded=base.expanded,
            tested=base.tested,
            holes=len(goals),
        )
        return base, problem, goals

    def scan(self, base, problem, holes, mask, *, exhaustive=False, index=None, offset=None):
        index = self.index if index is None else index
        offset = self.offset if offset is None else offset
        remaining = self.budget.tests - base.tested
        if base.path or not holes or remaining <= 0 or not mask:
            return []
        allowed, positions = index.prepare(problem.rigid, mask)
        trials = []
        for rank, turn in enumerate(holes):
            group = index.heads.mask(turn.term, turn.state.types, problem.query.sorts) & allowed
            self.stats.update(lookups=1, indexed=group.bit_count())
            for j in bits(group):
                cap = self.cap if exhaustive else min(self.cap, remaining)
                cost, path = application(index, problem, turn, j, positions, offset, cap)
                trials.append(Trial(j, cost, rank, len(turn.address), path))
                self.stats.update(considered=1, extra_tests=cost, hits=int(bool(path)))
                if not exhaustive:
                    remaining -= cost
                    if path or remaining <= 0:
                        return trials
        return trials

    def solve(self, q, mask):
        base, p, holes = self.search(q)
        trials = self.scan(base, p, holes, mask)
        return select(base, trials, mask, self.budget)

    def checked(self, q, path):
        if self.db is None:
            raise ValueError("audit disabled")
        return audit_path(self.g, self.db, self.library, q, path)
