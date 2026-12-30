"""Budgeted search with scoring only AFTER legal unification.

All operator and sort IDs come from the imported rule interface. The public
entry accepts no proof path. The internal transition system also exposes
states to a separate, training-only collector of real decisions.
"""

from dataclasses import dataclass
from heapq import heappop, heappush

from .match import Heads, bits
from .search import Answer, Budget, Solver, ranking, signature
from .terms import distinct, kind, leaves, size, subst, unify


class RigidHeads(Heads):
    """Use a stronger necessary condition before instantiating any rule.

    A rigid parameter of a target is a single local variable. A fixed
    constructor in the same position of a rule can never unify with it.
    Flexible, as yet unsolved parameters retain every possible constructor.
    """

    def __init__(self, outputs, depth=3):
        super().__init__(outputs, depth)

    def refine(self, possible, t, path, depth):
        if isinstance(t, int):
            return possible if t >= 0 else possible & ~self.known.get(path, 0)
        possible &= ~self.known.get(path, 0) | self.feature.get((path, t[0]), 0)
        if possible and depth:
            for k, u in enumerate(t[1:]):
                possible = self.refine(possible, u, (*path, k), depth - 1)
                if not possible:
                    break
        return possible

    def mask(self, t, sorts, public=()):
        group = self.types.get(kind(t, sorts, self.outputs, public), 0)
        return self.refine(group, t, (), self.depth)


@dataclass(slots=True)
class State:
    pending: tuple
    types: tuple
    env: dict
    dv: tuple
    steps: tuple

    def key(self):
        return signature(self.pending, self.types, self.dv)


@dataclass(slots=True)
class Move:
    idx: int
    node: State
    sig: tuple
    rank: float
    generated: int
    satisfied: int


@dataclass(slots=True)
class Turn:
    state: State
    address: tuple
    term: object
    moves: list
    tested: int
    finish: tuple
    eligible: int


class Problem:
    def __init__(self, solver, q, mask, budget):
        self.solver = solver
        self.query = q
        self.rigid = q.as_goal()
        self.start = State((((), self.rigid.goal),), (), {}, (), ())
        self.facts = {t: -1 - i for i, t in enumerate(self.rigid.premises)}
        self.roots = {t[0] for t in self.facts if isinstance(t, tuple)}
        self.allowed = solver.all if mask is None else solver.axioms | ((mask << solver.n) & solver.all)
        self.valid = set(self.rigid.dv)
        self.budget = budget
        self.cache = {}
        self.touched = None
        self.access = getattr(solver, "access", None)

    def candidates(self, t, types):
        kind_id = types[t] if isinstance(t, int) and t >= 0 else -1
        item = t, kind_id
        if item not in self.cache:
            raw = self.solver.heads.mask(t, types, self.query.sorts)
            if self.touched is not None:
                self.touched[0] |= raw >> self.solver.n
            self.cache[item] = raw & self.allowed
        return self.cache[item]

    def expand(self, state, cap, visited=None):
        """Enumerate legal moves without reading a model or any reference proof."""
        choices = state.pending
        types = state.types
        allowed = None
        selected = 0
        group = 0
        for j, (_, t) in enumerate(choices):
            options = self.candidates(t, types)
            if self.access is not None:
                options &= self.solver.axioms
            key = (options.bit_count(), isinstance(t, int) and t >= 0, -size(t), j)
            if allowed is None or key < allowed:
                selected, group, allowed = j, options, key
        address, current = choices[selected]
        rest = choices[:selected] + choices[selected + 1 :]
        turn = Turn(state, address, current, [], 0, (), group.bit_count())
        if len(address) >= self.budget.height:
            return turn
        if self.access is not None:
            extra = self.candidates(current, types) & ~self.solver.axioms
            if extra:
                group |= self.access.candidates(current, extra)
        offset = len(types)
        solver = self.solver
        outputs = solver.g.outputs
        rules = solver.table.clauses
        table = self.facts
        q = self.rigid
        links = range(-1, -len(table) - 1, -1) if any(x >= 0 for x in leaves(current)) else ()
        for idx in (*links, *bits(group)):
            if turn.tested >= cap:
                break
            turn.tested += 1
            if idx < 0:
                root = q.premises[-idx - 1]
                more = ()
                out = types
                dv = state.dv
            else:
                if len(rest) + len(rules[idx].premises) > self.budget.max_pending:
                    continue
                rule = solver.shifted(idx, offset)
                root = rule.goal
                more = rule.premises
                out = types + rule.sorts
                dv = state.dv + rule.dv
            env = state.env.copy()
            if not unify(current, root, env, out, outputs, q.sorts):
                continue
            if dv:
                pairs = distinct(dv, env, self.valid)
                if pairs is None:
                    continue
                dv = tuple(sorted(p for p in pairs if p[1] >= 0))
            todo = (*(((*address, k), u) for k, u in enumerate(more)), *rest)
            trace = (*state.steps, (address, idx))
            pending = []
            for p, t in todo:
                target = subst(t, env)
                ref = table.get(target)
                if ref is None:
                    pending.append((p, target))
                else:
                    trace = (*trace, (p, ref))
            if not pending:
                turn.finish = tuple(x for _, x in sorted(trace))
                break
            if self.access is not None and idx >= solver.n and not self.access.admit(turn, pending):
                continue
            node = State(tuple(pending), out, env, dv, trace)
            sig = node.key()
            if visited is not None and sig in visited:
                continue
            rank = ranking(pending, self.roots) - (0.45 if idx < 0 else 0.0)
            turn.moves.append(Move(idx, node, sig, rank, len(more), len(todo) - len(pending)))
        return turn


def representatives(turn, preferred=None):
    """Keep one edge per distinct successor, without giving a repeated action more votes."""
    selected = {}
    for move in turn.moves:
        old = selected.get(move.sig)
        if (
            old is None
            or move.idx == preferred
            or (old.idx != preferred and (move.rank, move.idx) < (old.rank, old.idx))
        ):
            selected[move.sig] = move
    return list(selected.values())


class Board(Solver):
    def __init__(self, g, extras=(), *, rigid=True):
        super().__init__(g, extras)
        if rigid:
            self.heads = RigidHeads(g.outputs)
            for i, q in enumerate(self.table.clauses):
                self.heads.add(i, q.goal, q.sorts)
        else:
            self.heads = self.table.index

    def solve(self, query, budget=Budget(), mask=None, *, guide=None, touched=None):
        problem = Problem(self, query, mask, budget)
        problem.touched = touched
        exact = problem.facts.get(problem.rigid.goal)
        if exact is not None:
            return Answer((exact,), 0, 0, "assumption")
        heap = [(0.0, 0, 0.0, problem.start)]
        seen = {problem.start.key()}
        seq = used = expanded = 0
        while heap and expanded < budget.expansions and used < budget.tests:
            _, _, debt, current = heappop(heap)
            expanded += 1
            turn = problem.expand(current, budget.tests - used, seen)
            used += turn.tested
            if turn.finish:
                return Answer(turn.finish, expanded, used, "solved")
            if not turn.moves or expanded == budget.expansions or used == budget.tests:
                continue
            moves = representatives(turn)
            if guide is not None and len(moves) > 1:
                adjustments = guide(problem, turn, moves)
            else:
                adjustments = {}
            ordered = sorted(
                ((m.rank - adjustments.get(m.idx, 0.0), m.idx, m) for m in moves),
                key=lambda x: (x[0], x[1]),
            )
            for position, (h, idx, m) in enumerate(ordered[: budget.width]):
                seen.add(m.sig)
                seq += 1
                extra = 0 if not position else 0.85 + 0.2 * position + 0.35 * min(6, h - ordered[0][0])
                effort = debt + extra + 0.11
                heappush(heap, (effort + 0.26 * max(h, 0.0), seq, effort, m.node))
        return Answer((), expanded, used, "limit" if heap or used >= budget.tests else "exhausted")
