"""Try proving a smaller equation with a repeated subterm as a fresh variable.

Every move is lifted back to its concrete position. The auxiliary symbol never
appears in the returned sequence or the theorem.
"""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations

from .algebra import combine, expanded, factor, target
from .normalize import Exhausted, Plan, flatten
from .regroup import transform
from .terms import SYMBOLS, advance, ends, inverse, parts


@dataclass(frozen=True)
class Fold:
    term: str
    steps: tuple = ()


@dataclass(frozen=True)
class Bridge:
    name: str
    atom: str
    left: Fold
    right: Fold

    def put(self, t):
        return t.replace(self.name, self.atom)

    def run(self, start, end, budget, limit):
        # Prefix on the left and a reversed prefix on the right.
        first = segment(budget, start, self.left.steps)
        last = segment(budget, end, self.right.steps)
        a, b = self.left.term, self.right.term
        middle = segment(budget, a, (b,))
        current = self.put(a)
        if (
            current != (self.left.steps or [start])[-1]
            or self.put(b) != (self.right.steps or [end])[-1]
        ):
            raise ValueError("broken abstraction")
        path = []
        for code in middle:
            i, law = divmod(code, 10)
            lifted = 10 * len(self.put(a[:i])) + law
            a = advance(a, code, limit)
            next_term = self.put(a)
            if len(next_term) > limit:
                raise Exhausted
            if next_term == current:
                continue
            current = advance(current, lifted, limit)
            if current != next_term:
                raise ValueError("action lifting changed the formula")
            path.append(lifted)
        if current != self.put(b):
            raise ValueError("unclosed abstract goal")
        return [*first, *path, *map(inverse, reversed(last))]


def segment(plan, t, destinations):
    n = len(plan.actions)
    for u in destinations:
        if len(u) > plan.limit:
            raise Exhausted
        transform(plan, t, u)
        t = u
    return plan.actions[n:]


def reduction(t, atom, name):
    if t == atom:
        return Fold(name)
    poly = Counter(expanded(t))
    base = Counter(expanded(atom))
    if not base <= poly:
        return None
    rest = poly - base
    if not rest:
        return Fold(name, (atom,))
    if len(expanded(t)) > 14 or sum(rest.values()) > 5 or atom in t:
        return None
    residual = factor(tuple(sorted(rest.elements())))
    return Fold("+" + name + residual, ("+" + atom + residual,))


def compress(t, atom, name, mode):
    if t == atom:
        return Fold(name)
    if mode == "literal":
        return Fold(t.replace(atom, name))
    if len(t) == 1:
        return Fold(t)
    if mode == "reduce":
        answer = reduction(t, atom, name)
        if answer:
            return answer
    op = t[0]
    x, y = parts(t)
    left = compress(x, atom, name, mode)
    right = compress(y, atom, name, mode)
    simple = Fold(
        op + left.term + right.term,
        tuple(op + a + y for a in left.steps)
        + tuple(op + left.term.replace(name, atom) + a for a in right.steps),
    )
    if name in simple.term:
        return simple
    if mode == "block":
        answer = reduction(t, atom, name)
        if answer:
            return answer
    if mode in ("block", "pairs", "reduce"):
        factors = flatten(t, op)
        if 3 <= len(factors) <= 10:
            for count in range(2, min(4, len(factors))):
                for idx in combinations(range(len(factors)), count):
                    block = combine(op, [factors[i] for i in idx])
                    sub = reduction(block, atom, name)
                    if not sub:
                        continue
                    tail = combine(
                        op, [s for i, s in enumerate(factors) if i not in idx]
                    )
                    steps = (op + block + tail, *(op + s + tail for s in sub.steps))
                    return Fold(op + sub.term + tail, steps)
    return simple


def bridges(a, b):
    name = next((k for k in reversed(SYMBOLS) if k not in a + b), None)
    if not name:
        return []
    candidates = Counter(
        t[i:j] for t in (a, b) for i, j in enumerate(ends(t)) if i and j - i > 1
    )
    plans = {}
    for atom in sorted(candidates, key=lambda s: (-candidates[s], -len(s), s)):
        if candidates[atom] < 2:
            continue
        for mode in ("literal", "pairs", "reduce", "block"):
            left, right = (compress(t, atom, name, mode) for t in (a, b))
            key = left.term, right.term
            if name not in left.term or name not in right.term or key in plans:
                continue
            if expanded(left.term) != expanded(right.term):
                continue
            volume = sum(map(len, expanded(left.term)))
            score = volume + len(left.steps) + len(right.steps)
            plans[key] = (score, Bridge(name, atom, left, right))
    return [b for _, b in sorted(plans.values(), key=lambda v: v[0])]


def solve(q, budget, limit):
    end = target(q)
    p = Plan(budget, limit)
    attempts = 0
    proposals = bridges(q.start, end)
    for idea in [*proposals, None]:
        if p.used >= budget:
            break
        attempts += 1
        try:
            if idea:
                path = idea.run(q.start, end, p, limit)
            else:
                path = segment(p, q.start, (end,))
            t = q.start
            for i, code in enumerate(path, 1):
                try:
                    t = advance(t, code, limit)
                except ValueError:
                    if code % 10 not in (6, 8):
                        raise
                    advance(t, code, 2 * limit + 1)
                    raise Exhausted from None
                if q.done(t):
                    return dict(
                        path=path[:i],
                        expanded=p.used,
                        edges=p.used,
                        attempts=attempts,
                        atom=idea.atom if idea else None,
                    )
            raise ValueError("incorrect lift")
        except Exhausted:
            continue
    return dict(path=None, expanded=p.used, edges=p.used, attempts=attempts, atom=None)
