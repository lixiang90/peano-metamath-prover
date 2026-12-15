"""Low-degree certificates for products in polynomial ideals over Z.

Gaussian elimination is only a candidate generator. All accepted integer
multipliers are multiplied out exactly, then reconstructed in Metamath by
the caller. Non-integral solutions are skipped, not a proof of absence.
"""

from fractions import Fraction
from itertools import combinations_with_replacement, combinations

from .positive import difference, shifted
from .lifts import degree, multiply


def plus(x, y):
    return difference(x, {m: -v for m, v in y.items()})


def add_scaled(p, scale, q):
    for w, c in q.items():
        v = p.get(w, 0) + scale * c
        if v:
            p[w] = v
        else:
            p.pop(w, None)


def combination(rows, weights):
    s = {}
    for p, u in zip(rows, weights, strict=True):
        add_scaled(s, 1, multiply(p, u))
    return s


def prod(polys):
    p = {(): 1}
    for q in polys:
        p = multiply(p, q)
    return p


def letters(rows):
    return sorted({v for p in rows for w in p for v in w})


def leading(w):
    return len(w), w


class Span:
    def __init__(self, rows, bound):
        self.rows = rows
        self.basis = {}
        self.vars = letters(rows)
        homogeneous = all(all(len(w) == degree(p) for w in p) for p in rows)
        for i, p in enumerate(rows):
            n = bound - degree(p)
            if not p or n < 0:
                continue
            for d in [n] if homogeneous else range(n + 1):
                for m in combinations_with_replacement(self.vars, d):
                    r, a = self._reduce(shifted(p, m), {(i, m): -1})
                    if r:
                        v = max(r, key=leading)
                        inv = Fraction(1, r[v])
                        self.basis[v] = (
                            {w: c * inv for w, c in r.items()},
                            {w: -c * inv for w, c in a.items()},
                        )

    def _reduce(self, goal, sol):
        for top in sorted(self.basis, key=leading, reverse=True):
            scale = goal.get(top, 0)
            if scale:
                p, a = self.basis[top]
                add_scaled(goal, -scale, p)
                add_scaled(sol, scale, a)
        return goal, sol

    def solve(self, target):
        r, a = self._reduce(dict(target), {})
        if r or any(int(k) != k for k in a.values()):
            return None
        result = [{} for p in self.rows]
        for (i, w), k in a.items():
            result[i][w] = int(k)
        if combination(self.rows, result) != target:
            raise ArithmeticError("invalid integer span solution")
        return result


def propose_factors(rows, ordered):
    """Linear forms, and restrictions of a row to two or more coordinates."""
    seen = set()

    def accept(p):
        key = tuple(sorted(p.items()))
        if key in seen:
            return False
        seen.add(key)
        return True

    for x in ordered:
        yield {(x,): 1}
    for x, y in combinations(ordered, 2):
        for s in (-1, 1):
            yield {(x,): 1, (y,): s}
    for n in range(2, len(ordered)):
        for subset in combinations(ordered, n):
            for p in rows:
                q = {w: c for w, c in p.items() if set(w).issubset(subset)}
                if len(q) < 2 or q == p:
                    continue
                if q[min(q)] < 0:
                    q = {w: -c for w, c in q.items()}
                if accept(q):
                    yield q


def factor_groups(rows, ordered, bound=4):
    factors = list(propose_factors(rows, ordered))
    for total in range(2, bound + 1):
        matrix = Span(rows, total)
        for n in range(2, total + 1):
            for indices in combinations_with_replacement(range(len(factors)), n):
                parts = [factors[i] for i in indices]
                if sum(degree(x) for x in parts) != total:
                    continue
                yield parts, matrix
