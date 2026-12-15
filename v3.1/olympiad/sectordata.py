"""Quadratic instances, independent of the generators for earlier tasks."""

from math import gcd
import random
import numpy as np

from .sectors import choice, substitute, start


def canonical(f):
    d = gcd(*f) or 1
    c, x, y, a, b, e = [v // d for v in f]
    t = (c, x, y, a, b, e)
    flip = (c, y, x, e, b, a)
    return min(t, flip, tuple(-i for i in t), tuple(-i for i in flip))


def boxes(rng, n, seen, kind):
    """Disjoint at original equation level, even under swap and scaling."""
    out = []
    wide = kind in ("wide", "large_conic")
    homogeneous = kind in ("homogeneous", "large_conic")
    while len(out) < n:
        limit = 96 if kind == "larger" else 18
        a, b, d = [rng.randint(-limit, limit) for _ in range(3)]
        if not a and not b and not d:
            continue
        x, y = [rng.randint(-2 * limit, 2 * limit) for _ in range(2)]
        if homogeneous:
            if kind == "large_conic" and abs(a) == abs(b) == abs(d):
                continue
            x = y = 0
        elif not x and not y:
            continue
        u = 1 if homogeneous else rng.randrange(4)
        v = 1 if homogeneous else rng.randrange(4)
        maxsize = 4096 if wide else 96
        top = tuple(rng.randint(maxsize // 4, maxsize) for _ in range(2))
        c = (
            rng.randint(-8 * limit, 8 * limit)
            if not homogeneous
            else rng.randint(-6, 6)
        )
        if homogeneous and abs(c) < 2:
            continue
        if not homogeneous and rng.random() < 0.35:
            p = rng.randint(u, min(16, top[0]))
            q = rng.randint(v, min(16, top[1]))
            c = -p * (x + a * p + b * q) - q * (y + d * q)
        f = (c, x, y, a, b, d)
        key = canonical(f)
        if key in seen or choice(start(f, (u, v), top)) != -1:
            continue
        seen.add(key)
        out.append((f, (u, v), top))
    return out


def panels(per=512, seed=501130):
    rng = random.Random(seed)
    seen = set()
    return {
        k: boxes(rng, per, seen, k) for k in ("base", "larger", "wide", "homogeneous")
    }, seen


def data(seed, count, depth, per=512, mix=False):
    from .sectorlabels import rows

    tests, seen = panels(per)

    def label(values):
        a = np.array(values, dtype=np.int64)
        return a, rows(a, depth).astype(np.float32)

    dev = {k: [label([start(*case) for case in items])] for k, items in tests.items()}
    rng = random.Random(seed)
    fresh = []
    groups = ("base", "wide", "base", "large_conic") if mix else ("base",)
    i = 0
    while len(fresh) < count:
        kind = groups[i % len(groups)]
        i += 1
        for case in boxes(rng, 4096, seen, kind):
            s = start(*case)
            for _ in range(rng.randint(1, 6)):
                fresh.append(s)
                # Explore all non-degenerate actions including both orderings.
                children = [substitute(s, i) for i in [1, 3, 5, 6]]
                keep = [row for row in children if choice(row) == -1]
                if not keep:
                    break
                s = rng.choice(keep)
    return [label(fresh[:count])], dev
