"""Search trees over separable, signed, integer-valued polynomials.

Rows are (lower endpoint, coefficients in increasing order, upper endpoint).
The solver sees contribution tables only. Equal entries from different
arguments retain their multiplicity because all assignments are required.
"""

from dataclasses import dataclass
from functools import lru_cache

from .sectors import Exhausted


def values(row):
    lo, c, hi = row
    if (
        type(lo) is not int
        or type(hi) is not int
        or not 0 <= lo <= hi < lo + 10
        or not 1 <= len(c) <= 6
        or any(type(v) is not int or abs(v) > 100000 for v in c)
    ):
        raise ValueError("small finite integral polynomial domain expected")
    return tuple(sum(k * x**j for j, k in enumerate(c)) for x in range(lo, hi + 1))


def normalize(rows, target):
    a = [values(row) for row in rows]
    return tuple(tuple(k - min(l) for k in l) for l in a), target - sum(map(min, a))


def greedy(rows, t, kind):
    spans = list(map(max, rows))
    total = sum(spans)

    def key(i):
        row = rows[i]
        width = len(row)
        span = spans[i]
        k = sum(t - (total - span) <= v <= t for v in row)
        if kind == "first":
            return i
        if kind == "short":
            return (width, -span)
        if kind == "range":
            return (-span, width)
        if kind == "density":
            return (-span / width, -span)
        if kind == "prune":
            return (k / width, k, -span)
        if kind == "two":
            if len(rows) <= 2:
                return (
                    width
                    + k
                    * min((len(z) for j, z in enumerate(rows) if j != i), default=0),
                    width,
                )
            cost = 0
            for z in row:
                nxt = t - z
                if 0 <= nxt <= total - span:
                    cost += min(
                        sum(nxt - (total - span - spans[j]) <= v <= nxt for v in b)
                        / len(b)
                        for j, b in enumerate(rows)
                        if j != i
                    )
            return (cost / width, k / width, k)
        raise ValueError("unknown search policy")

    return min(range(len(rows)), key=key)


def network(model):
    import torch
    from .sumdata import encode

    @lru_cache(maxsize=65536)
    @torch.inference_mode()
    def choose(rows, t):
        return int(model(torch.tensor(encode(rows, t))[None]).argmax(1))

    return choose


def exact(rows, t):
    from .sumdata import encode, targets

    return int(targets(encode(rows, t)[None])[0].argmin())


@dataclass
class Cell:
    active: tuple
    remaining: int
    split: int | str
    children: tuple = ()

    def record(self):
        if self.children:
            return [self.split, *[n.record() for n in self.children]]
        return self.split


def search(tables, t, policy="prune", budget=10000):
    spans = tuple(map(max, tables))
    if (
        type(t) is not int
        or not 1 <= len(tables) <= 10
        or any(
            not row or min(row) != 0 or any(type(v) is not int for v in row)
            for row in tables
        )
    ):
        raise ValueError("normalized tables expected")
    data = {"nodes": 0, "decisions": 0, "cuts": {}}
    solutions = []
    picked = [None] * len(tables)

    def go(active, r):
        if data["nodes"] >= budget:
            raise Exhausted(data["nodes"])
        data["nodes"] += 1
        if r < 0:
            return Cell(active, r, "low")
        if r > sum(spans[i] for i in active):
            return Cell(active, r, "high")
        if not active:
            solutions.append(tuple(picked))
            return Cell((), 0, "ok")
        local = tuple(tables[i] for i in active)
        if len(active) == 1:
            action = 0
        else:
            data["decisions"] += 1
            action = (
                greedy(local, r, policy)
                if isinstance(policy, str)
                else policy(local, r)
            )
            if type(action) is not int or not 0 <= action < len(active):
                raise ValueError("invalid coordinate")
        i = active[action]
        data["cuts"][i] = data["cuts"].get(i, 0) + 1
        rest = active[:action] + active[action + 1 :]
        children = []
        for j, v in enumerate(tables[i]):
            picked[i] = j
            children.append(go(rest, r - v))
        picked[i] = None
        return Cell(active, r, i, tuple(children))

    root = go(tuple(range(len(tables))), t)
    return root, dict(**data, indices=sorted(solutions), plan=root.record())


def solve(rows, target, policy, budget):
    root, data = search(*normalize(rows, target), policy, budget)
    solutions = [
        tuple(row[0] + j for row, j in zip(rows, p, strict=True))
        for p in data["indices"]
    ]
    return root, solutions, data
