"""Optimal branching labels for a sum of finite single-variable functions.

At a node, subtract the minimum of each row from both sides. All entries
are now nonnegative. If t is outside [0,sum(max(row))] close immediately.
Otherwise pay one node for each child of a split, including closed children.
A subset DP computes the smallest complete tree in this action space.
"""

import numpy as np
from numba import njit

WIDTH = 10


@njit
def best(tab, n, widths, upper, mask, t, cache, marks, stamp):
    if not mask or t < 0 or t > upper[mask]:
        return 1
    if marks[mask, t] == stamp:
        return cache[mask, t]
    small = 2**52
    for i in range(n):
        if mask & (1 << i):
            rest = mask ^ (1 << i)
            work = 1
            if rest == 0:
                work += widths[i]
            else:
                for j in range(1, widths[i] + 1):
                    work += best(
                        tab, n, widths, upper, rest, t - tab[i, j], cache, marks, stamp
                    )
                    if work >= small:
                        break
            small = min(small, work)
    cache[mask, t] = small
    marks[mask, t] = stamp
    return small


@njit(nogil=True)
def _targets(tables, limit):
    n = tables.shape[1]
    target = np.empty((len(tables), n), dtype=np.int64)
    cache = np.empty((1 << n, limit + 1), dtype=np.int64)
    marks = np.zeros((1 << n, limit + 1), dtype=np.int32)
    upper = np.zeros(1 << n, dtype=np.int64)
    widths = np.zeros(n, dtype=np.int64)
    for q in range(len(tables)):
        tab = tables[q]
        t = tab[0, 0]
        for i in range(n):
            widths[i] = 0
            for j in range(1, tab.shape[1]):
                if tab[i, j] >= 0:
                    widths[i] += 1
            for mask in range(1 << i):
                upper[mask + (1 << i)] = upper[mask] + tab[i, widths[i]]
        full = (1 << n) - 1
        for i in range(n):
            total = 1
            for j in range(1, widths[i] + 1):
                total += best(
                    tab,
                    n,
                    widths,
                    upper,
                    full ^ (1 << i),
                    t - tab[i, j],
                    cache,
                    marks,
                    q + 1,
                )
            target[q, i] = total
    return target


def targets(tables):
    if (
        tables.ndim != 3
        or not 1 <= tables.shape[1] <= 8
        or tables.shape[2] != WIDTH + 1
        or not len(tables)
    ):
        raise ValueError("expected small nonempty tables")
    if tables.dtype not in (np.int64, np.int32):
        raise ValueError("integer tables expected")
    a = tables[:, :, 1:]
    upper = a.max(-1).sum(-1)
    t = tables[:, 0, 0]
    if (
        np.any(t < 0)
        or np.any(t > upper)
        or upper.max() > 50000
        or np.any(a[:, :, 0] != 0)
        or np.any((a[:, :, 1:] < a[:, :, :-1]) & (a[:, :, 1:] >= 0))
        or np.any((a[:, :, :-1] < 0) & (a[:, :, 1:] >= 0))
        or np.any(tables[:, :, 0] != t[:, None])
    ):
        raise ValueError(
            "require sorted normalized padded rows and a reachable interval"
        )
    return _targets(np.asarray(tables, dtype=np.int64), int(upper.max()))


def encode(rows, t):
    if not rows or any(not 1 <= len(row) <= WIDTH for row in rows):
        raise ValueError("invalid row count")
    return np.array(
        [[t, *sorted(row), *([-1] * (WIDTH - len(row)))] for row in rows],
        dtype=np.int64,
    )


def canonical(x):
    # Sort rows independently of their original variable names.
    y = x[np.arange(len(x))[:, None], np.lexsort(x.transpose(2, 0, 1)[::-1])]
    return (
        y.astype("<i4")
        .reshape(len(x), -1)
        .copy()
        .view(np.dtype((np.void, x.shape[1] * x.shape[2] * 4)))
        .ravel()
    )


def draw(rng, n, count, low, high, mode, seen):
    batches = []
    num = 0
    while num < count:
        m = min(max(count - num + 128, 256), 16384)
        width = rng.integers(low, high + 1, size=(m, n))
        u = np.arange(WIDTH)[None, None, :]
        coeff = rng.integers(-12, 13, (m, n, 1))
        linear = rng.integers(-120, 121, (m, n, 1))
        values = u * (u * coeff + linear)
        if mode == "random":
            values = rng.integers(-200, 201, (m, n, WIDTH))
        if mode == "shift":
            values = values * (rng.integers(1, 4, (m, n, 1)))
        active = u < width[:, :, None]
        values -= np.where(active, values, 10**6).min(2, keepdims=True)
        values = np.where(active, values, 10**6)
        values.sort(axis=2)
        values[~active] = -1
        total = values.max(2).sum(1)
        t = rng.integers(0, total + 1)
        planted = rng.integers(0, width)
        pick = values[np.arange(m)[:, None], np.arange(n)[None, :], planted].sum(1)
        t = np.where(rng.random(m) < 0.5, pick, t)
        x = np.concatenate([np.broadcast_to(t[:, None, None], (m, n, 1)), values], 2)
        ids = []
        for i, h in enumerate(canonical(x)):
            key = bytes(h)
            if key not in seen:
                seen.add(key)
                ids.append(i)
                if num + len(ids) == count:
                    break
        batches.append(x[ids])
        num += len(ids)
    x = np.concatenate(batches).astype(np.int32)
    return x, targets(x).astype(np.int32)


def datasets(seed, count, per=512):
    rng = np.random.default_rng(775410)
    seen = set()
    dev = {}
    for k, ns, lo, hi, mode in [
        ("base", (2, 3, 4, 5), 2, 6, "normal"),
        ("wide", (3, 4), 7, 10, "normal"),
        ("arity", (6,), 2, 5, "normal"),
        ("random", (3, 4, 5), 2, 6, "random"),
    ]:
        dev[k] = [draw(rng, n, per, lo, hi, mode, seen) for n in ns]
    rng = np.random.default_rng(seed)
    train = [draw(rng, n, count, 2, 6, "normal", seen) for n in (2, 3, 4, 5)]
    return train, dev
