"""Use typed, proven rules while other goals are pending.

Every extra match spends ordinary unification credits. Creating a new state
never evaluates it for free. All continuations go back to the common agenda.
No assumption is invented as a proved fact.
"""

from collections import Counter
from dataclasses import dataclass
from time import process_time

from evolution.access import Access
from evolution.board import Move, Problem, State
from evolution.control import Controller, Guidance
from evolution.features import Space
from evolution.harness import Decisions
from evolution.match import bits
from evolution.proof import rules
from evolution.search import Budget, ranking
from evolution.terms import distinct, leaves, size, subst, unify

from .constraints import Shared
from .obstacles import run_queue
from .tail import Index, audit_path


@dataclass(slots=True)
class Action:
    steps: int
    final: tuple = ()
    edge: object = None


def eligible(index, facts, mask, one):
    """Return all entries that may match every slot or all but one slot."""
    exact = mask & index.full
    one_off = 0
    rows = []
    for j, table in enumerate(index.slots):
        if not (exact | one_off) & index.must[j]:
            break
        allowed = 0
        row = []
        for t in facts.premises:
            m = table.mask(t, (), facts.sorts)
            row.append(m)
            allowed |= m
        rows.append(row)
        missing = index.must[j] & ~allowed
        one_off = ((one_off & ~missing) | (exact & missing)) if one else 0
        exact &= ~missing
    return exact, one_off, rows


def advance(index, j, offset, turn, p, slots, cap, residual, *, fast_rigid=False):
    """Find the first simultaneous binding with at most one smaller, rigid premise left."""
    if cap <= 0:
        raise ValueError("empty allowance")
    s = turn.state
    public = p.rigid
    q = index.shifted(j, len(s.types))
    types = (*s.types, *q.sorts)
    initial = s.env.copy()
    dv = (*s.dv, *q.dv)
    outputs = index.g.outputs
    used = 1
    if len(s.pending) - 1 + len(q.premises) > p.budget.max_pending:
        return Action(used)
    if not unify(turn.term, q.goal, initial, types, outputs, public.sorts):
        return Action(used)
    if dv and distinct(dv, initial, p.valid) is None:
        return Action(used)
    todo = []
    for k, t in enumerate(q.premises):
        choices = [i for i, mask in enumerate(slots[k]) if mask & (1 << j)]
        x = subst(t, initial)
        exact = p.facts.get(x)
        if exact is not None:
            todo.append((-1, k, t, ()))
        elif not choices or not any(v >= 0 for v in leaves(x)):
            if not residual:
                return Action(used)
            todo.append((0, k, t, ()))
        else:
            todo.append((len(choices), k, t, choices))
    todo.sort()
    max_size = size(turn.term)

    def walk(at, env, spare):
        nonlocal used
        if at == len(todo):
            if spare is not None:
                term = subst(q.premises[spare], env)
                if term not in p.facts:
                    if any(v >= 0 for v in leaves(term)) or size(term) >= max_size:
                        return None
            return env
        _, k, t, candidates = todo[at]
        goal = subst(t, env)
        if goal in p.facts:
            return walk(at + 1, env, spare)
        # Replaying the completion-only engine: earlier matches may just
        # have grounded this slot. Failed rigid lookups spend no unification.
        # Live search keeps its original charging convention by default.
        if fast_rigid and not residual and not any(v >= 0 for v in leaves(goal)):
            return None
        for i in candidates:
            if used == cap:
                break
            used += 1
            e = env.copy()
            if not unify(goal, public.premises[i], e, types, outputs, public.sorts):
                continue
            if dv and distinct(dv, e, p.valid) is None:
                continue
            result = walk(at + 1, e, spare)
            if result is not None:
                return result
        if spare is None and residual:
            return walk(at + 1, env, k)
        return None

    env = walk(0, initial, None)
    if env is None:
        return Action(used)
    current = turn.address
    idx = offset + j
    trace = [*s.steps, (current, idx)]
    remain = []
    pending = [((*current, k), t) for k, t in enumerate(q.premises)]
    pending.extend((addr, t) for addr, t in s.pending if addr != current)
    for addr, t in pending:
        x = subst(t, env)
        ref = p.facts.get(x)
        if ref is not None:
            trace.append((addr, ref))
        else:
            remain.append((addr, x))
    if not remain:
        # Never solve the complete initial statement by one library lookup.
        if not current:
            return Action(used)
        return Action(used, tuple(idx for _, idx in sorted(trace)))
    pairs = distinct(dv, env, p.valid) if dv else ()
    if pairs is None:
        raise ValueError("lost disjointness")
    node = State(
        tuple(remain), types, env, tuple(sorted(pair for pair in pairs if pair[1] >= 0)), tuple(trace)
    )
    rank = ranking(remain, p.roots)
    return Action(
        used, edge=Move(idx, node, node.key(), rank, len(q.premises), len(pending) - len(remain))
    )


class Working(Problem):
    """Augment a standard legal turn. Charge its full cost before processing the next state."""

    def __init__(self, owner, q, mask):
        self.owner = owner
        local = owner.prior_mask
        regular = local if owner.mode != "ordinary" else local | (mask << owner.n)
        super().__init__(owner.controller.solver, q, regular, owner.budget)
        self.candidate_mask = (local if owner.common else 0) | (mask << owner.n)
        self.positions = None
        self.spent = 0
        self.available = owner.additional
        self.visible_facts = None

    def expand(self, state, cap, visited=None):
        turn = super().expand(state, cap, visited)
        o = self.owner
        if (
            not self.candidate_mask
            or o.mode == "ordinary"
            or turn.finish
            or turn.tested >= cap
            or len(turn.address) >= self.budget.height
            or self.spent >= self.available
        ):
            return turn
        residual = o.mode == "reduce"
        if not turn.address and (not residual or not o.root):
            return turn
        index = o.index
        if self.positions is None:
            self.positions = eligible(index, self.rigid, self.candidate_mask, residual)
        direct, one, positions = self.positions
        mask = index.heads.mask(turn.term, state.types, self.query.sorts)
        if o.sharing and mask & direct:
            if self.visible_facts is None:
                self.visible_facts = o.share.visible(self.rigid)
            exact = o.share.allow(turn.term, self.visible_facts, mask & direct)
            if residual and not o.exact_only:
                one |= direct & ~exact
            direct = exact
        start = turn.tested
        trials = 0
        signatures = {m.sig for m in turn.moves}
        for group in (direct, one):
            for j in bits(group & mask):
                left = min(o.each, cap - turn.tested, self.available - self.spent, o.per_turn - trials)
                if left <= 0:
                    break
                # A candidate supplying one residual remains available to
                # the agenda. It does not receive an automatic extra search.
                result = advance(index, j, self.solver.n, turn, self, positions, left, residual)
                trials += result.steps
                turn.tested += result.steps
                self.spent += result.steps
                if result.final:
                    turn.finish = result.final
                    break
                move = result.edge
                if (
                    move is not None
                    and move.sig not in signatures
                    and (visited is None or move.sig not in visited)
                ):
                    signatures.add(move.sig)
                    turn.moves.append(move)
                    o.stats["new_moves"] += 1
            if turn.finish:
                break
        if turn.tested > cap or self.spent > self.available or turn.tested - start != trials:
            raise ValueError("exceeded unification budget")
        return turn


class Live:
    def __init__(self, g, net, prior, optional, cfg):
        self.g = g
        self.n = len(prior)
        self.prior = prior
        self.entries = optional
        self.library = [*prior, *optional]
        self.db = rules(g, self.library)
        self.offset = len(g.blueprints) + self.n
        self.controller = Controller(Space(g), net, self.library)
        self.controller.pointwise = True
        self.controller.solver.access = Access(cfg.get("access", "smaller"))
        self.index = Index(g, self.library)
        self.share = Shared(self.library)
        self.prior_mask = (1 << self.n) - 1
        self.full = (1 << len(optional)) - 1
        self.decisions = Decisions(**cfg["decisions"])
        self.stats = Counter()
        self.settings(cfg)

    def settings(self, cfg):
        self.budget = Budget(**cfg["budget"])
        self.guide = cfg["guide"]
        self.mode = cfg["mode"]
        if self.mode not in ("ordinary", "finish", "reduce"):
            raise ValueError("unknown policy")
        self.common = cfg.get("common", False)
        self.sharing = cfg.get("sharing", False)
        self.exact_only = cfg.get("exact_only", False)
        self.additional = cfg.get("additional", self.budget.tests)
        self.each = cfg.get("cap", 10)
        self.per_turn = cfg.get("per_turn", 20)
        self.root = cfg.get("root", True)
        if min(self.each, self.per_turn, self.additional) < 0:
            raise ValueError("negative limits")
        self.controller.solver.access = Access(cfg.get("access", "smaller"))
        self.decisions = Decisions(**cfg["decisions"])

    def solve(self, q, mask):
        if mask < 0 or mask & ~self.full:
            raise ValueError("foreign library")
        s = process_time()
        p = Working(self, q, mask)
        guide = (
            None if self.guide == "none" else Guidance(self.controller, q, self.decisions, self.guide)
        )
        ans = run_queue(p, guide)
        self.stats.update(
            solved=int(bool(ans.path)),
            count=1,
            expanded=ans.expanded,
            tested=ans.tested,
            extra=p.spent,
            cpu=process_time() - s,
        )
        if ans.tested > self.budget.tests or ans.expanded > self.budget.expansions:
            raise ValueError("unauthorized budget")
        if any(i >= self.offset and not mask & (1 << (i - self.offset)) for i in ans.path):
            raise ValueError("crossed library mask")
        return ans

    def checked(self, q, path):
        return audit_path(self.g, self.db, self.library, q, path)
