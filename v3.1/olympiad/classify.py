"""Exhaustive positive-pair search via polynomial remainders on unbounded cells.

No upper bound on an unknown is a hypothesis. Splitting a coordinate at
its lower endpoint leaves the entire unbounded tail in the search. Every
tail must be proved impossible, or the search reports no complete answer.
"""

from dataclasses import dataclass
from functools import lru_cache
from collections import Counter
from .positive import difference, sign
from .lifts import candidates, Lift, multiply
from .ideal import plus
from .bounds import expand

M, N = "x0", "x1"
SYMBOLS = (M, N)
GAPS = ("r", "s")
DEN = {(M, N): 1, (): -1}


def generate_rows(exponent, constant):
    if (
        type(exponent) is not int
        or not 1 <= exponent <= 6
        or type(constant) is not int
        or constant < 1
    ):
        raise ValueError("invalid power or constant")
    f = {(N,) * exponent: 1, (): constant}
    raw = Lift({(): 1}, {}, f)
    rows = [raw]
    for z in candidates(DEN, f, exponent):
        # Multiples by m*n only duplicate smaller congruences.
        if (
            min(z.r.values()) > 0
            and min(z.b.values()) > 0
            and not any(set(w) == set(SYMBOLS) for w in z.a)
        ):
            rows.append(z)
    return rows


@dataclass(frozen=True)
class Region:
    reverse: bool
    start: tuple = (0, 0)
    fixed: tuple = (False, False)

    def assignment(self):
        def shift(i):
            p = {(): self.start[i]} if self.start[i] else {}
            if not self.fixed[i]:
                p[GAPS[i],] = 1
            return p

        x = plus({(): 1}, shift(0))
        y = plus(plus(x, shift(1)), {(): 1} if self.reverse else {})
        return {M: y, N: x} if self.reverse else {M: x, N: y}

    def split(self, axis):
        if axis not in (0, 1) or self.fixed[axis]:
            raise ValueError("invalid split")
        low, fix = list(self.start), list(self.fixed)
        low[axis] += 1
        fix[axis] = True
        return (
            Region(self.reverse, self.start, tuple(fix)),
            Region(self.reverse, tuple(low), self.fixed),
        )

    def record(self):
        return [self.reverse, self.start, self.fixed]


@dataclass
class Plan:
    cell: Region
    op: str
    args: tuple
    leaves: int = 1

    def record(self):
        if self.op == "cut":
            i, u, v = self.args
            return [self.op, i, u.record(), v.record()]
        return [self.op, *self.args]

    def terminals(self):
        if self.op == "cut":
            for p in self.args[1:]:
                yield from p.terminals()
        else:
            yield self


def remainder(n, d, k):
    q = {(): k} if k else {}
    r = difference(n, multiply(d, q))
    more = difference(d, r)
    return (r, more) if sign(r) and sign(more) else None


def close(cell, rows, kmax):
    params = cell.assignment()
    d = expand(DEN, params)
    if all(cell.fixed):
        pair = tuple(params[m][()] for m in SYMBOLS)
        if not d:
            return Plan(cell, "zero", pair)
        f = expand(rows[0].r, params)
        k, r = divmod(f[()], d[()])
        if r == 0:
            return Plan(cell, "point", (*pair, k))
        return Plan(cell, "reject", (0, k))
    for i, row in enumerate(rows):
        f = expand(row.r, params)
        for k in range(kmax + 1):
            if remainder(f, d, k):
                return Plan(cell, "reject", (i, k))
    return None


def search(exponent=3, constant=1, cap=6, kmax=2):
    if not 0 <= cap <= 16 or not 0 <= kmax <= 32:
        raise ValueError("invalid search budget")
    rows = generate_rows(exponent, constant)

    @lru_cache(None)
    def visit(cell):
        leaf = close(cell, rows, kmax)
        if leaf:
            return leaf
        options = []
        for axis in (0, 1):
            if cell.fixed[axis] or cell.start[axis] >= cap:
                continue
            u, v = map(visit, cell.split(axis))
            if u is not None and v is not None:
                options.append(Plan(cell, "cut", (axis, u, v), u.leaves + v.leaves))
        return min(options, key=lambda p: p.leaves, default=None)

    branches = [visit(Region(k)) for k in (False, True)]
    if None in branches:
        raise ValueError("unresolved unbounded region in budget")
    leaves = [p for branch in branches for p in branch.terminals()]
    candidates = sorted([p.args for p in leaves if p.op == "point"])
    if not candidates:
        raise ValueError("empty answer requires another output grammar")
    info = dict(
        exponent=exponent,
        constant=constant,
        cap=cap,
        kmax=kmax,
        rows=[r.record() for r in rows],
        examined=visit.cache_info().currsize,
        leaves=dict(Counter(p.op for p in leaves)),
        solutions=candidates,
        strategy=[p.record() for p in branches],
    )
    return rows, branches, info
