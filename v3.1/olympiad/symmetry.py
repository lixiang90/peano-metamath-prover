"""Self-supervision for discovering a polynomial symmetry x -> T-x.

Variables of stored polynomials are x, u, v, w. Only x is distinguished.
Observed expressions are expanded, normalized and shuffled. No binomial
factorization, teacher path, or contest constants are model inputs.
"""

from collections import defaultdict
from itertools import product
import random

import numpy as np


BASIS = tuple(
    sorted(
        [e for e in product(range(3), repeat=3) if sum(e) <= 2],
        key=lambda p: (sum(p), p),
    )
)
MAX = 5
CROSS = tuple(i for i, t in enumerate(BASIS) if sum(t) == 2 and max(t) == 1)
POWERS = tuple(i for i, t in enumerate(BASIS) if sum(t) == 2 and max(t) == 2)
FULL = tuple(range(len(BASIS)))


def times(p, q):
    result = defaultdict(int)
    for (i, a, b, c), r in p.items():
        for (j, d, e, f), s in q.items():
            result[i + j, a + d, b + e, c + f] += r * s
    return {m: c for m, c in result.items() if c}


def symmetry(table, center):
    """Check the exact polynomial identity by substituting T-x in every term."""
    if len(center) != len(BASIS) or any(
        type(k) is not int or not 0 <= k <= MAX for k in center
    ):
        raise ValueError("unsupported guess")
    poly = defaultdict(int)
    for value, i, a, b, c in table:
        if not all(isinstance(k, (int, np.integer)) for k in (value, i, a, b, c)):
            raise ValueError("integer data required")
        if not 0 <= i <= 10 or min(a, b, c) < 0:
            raise ValueError("degree bound")
        if value:
            poly[int(i), int(a), int(b), int(c)] += int(value)
    expected = {m: c for m, c in poly.items() if c}
    if not any(m[0] for m in expected):
        return False
    u = {(0, *e): k for e, k in zip(BASIS, center) if k}
    u[1, 0, 0, 0] = -1
    powers = [{(0, 0, 0, 0): 1}]
    got = defaultdict(int)
    for (i, a, b, c), r in expected.items():
        while i >= len(powers):
            powers.append(times(powers[-1], u))
        for (j, d, e, f), s in powers[i].items():
            got[j, a + d, b + e, c + f] += r * s
    return {m: c for m, c in got.items() if c} == expected


def exact(table):
    """Read the two leading x coefficients, solve d*A*T=-2*B.

    Here the leading coefficient A is a single monomial as constructed.
    Check the full invariance afterwards to reject false positives.
    """
    rows = [tuple(map(int, t)) for t in table if t[0]]
    d = max((r[1] for r in rows), default=0)
    top = [row for row in rows if row[1] == d]
    if not d or d % 2 or len(top) != 1:
        return None
    a, _, i, j, k = top[0]
    out = [0] * len(BASIS)
    for value, deg, lx, ly, lz in rows:
        if deg == d - 1:
            e = (lx - i, ly - j, lz - k)
            v, rem = divmod(-2 * value, d * a)
            if rem or e not in BASIS:
                return None
            out[BASIS.index(e)] += v
    if any(not 0 <= v <= MAX for v in out):
        return None
    return tuple(out) if symmetry(rows, out) else None


def compose(rng, degree, length, mode):
    """Build arbitrary invariants sum H_i (x^2 - Tx)^i in Z[x,u,v,w]."""
    center = [0] * len(BASIS)
    indices = rng.sample(FULL, length)
    for pos in indices:
        center[pos] = rng.choice([1, 1, 1, 2, 2, 3, 4, 5])
    core = {(1, *a): -k for a, k in zip(BASIS, center) if k}
    core[(2, 0, 0, 0)] = 1
    poly = defaultdict(int)
    base = {(0, 0, 0, 0): 1}
    for i in range(degree + 1):
        if i:
            base = times(base, core)
        count = (
            rng.randint(3, 6) if i == 0 else (1 if i == degree else rng.randint(1, 2))
        )
        if mode == "short":
            count = 2 if not i else 1
        for _ in range(count):
            if i == degree and (mode == "short" or rng.random() < 0.35):
                a, b, c = 0, 0, 0
                scale = 1
            else:
                a, b, c = rng.choice(BASIS)
                scale = rng.choice((-4, -3, -2, -1, 1, 2, 3, 4))
            for (j, x, y, z), value in base.items():
                poly[j, a + x, b + y, c + z] += value * scale
    rows = tuple(sorted((v, *m) for m, v in poly.items() if v))
    return rows, tuple(center)


def generate(seed, count, degree, length, limit, seen, mode="train"):
    rng = random.Random(seed)
    x = np.zeros((count, limit, 5), dtype=np.int16)
    y = np.zeros((count, len(BASIS)), dtype=np.int16)
    n = 0
    trials = 0
    while n < count:
        trials += 1
        if trials > count * 100 + 500:
            raise ValueError("cannot draw enough distinct invariant problems")
        rows, center = compose(rng, degree, length, mode)
        if len(rows) > limit or (
            len(rows) < 6 if mode != "short" else len(rows) != length + 3
        ):
            continue
        # In all quadratic panels do not include any version of the public
        # symmetry problems (one free monomial is a square with coefficient 1).
        if degree == 1 and any(
            r[1] == 0 and abs(r[0]) == 1 and tuple(r[2:]) in [BASIS[k] for k in POWERS]
            for r in rows
        ):
            continue
        if any(abs(r[0]) > 30000 or max(r[1:]) > 12 for r in rows):
            continue
        # Identification is exact for permutations of expanded terms.
        import hashlib

        key = hashlib.blake2b(
            np.asarray(rows, dtype=np.int16).tobytes(), digest_size=16
        ).digest()
        if key in seen:
            continue
        seen.add(key)
        if n < 64 or n % 250 == 0:
            if not symmetry(rows, center) or exact(rows) != center:
                raise ValueError("bad generator")
        x[n, : len(rows)] = rng.sample(rows, len(rows))
        y[n] = center
        n += 1
    return x, y


TRAIN = (
    (1, 1, 8),
    (1, 2, 10),
    (1, 3, 12),
    (2, 1, 16),
    (2, 2, 20),
    (2, 3, 24),
    (3, 1, 24),
    (3, 2, 32),
)
DEV = {
    "base": ((1, 2, 10), (2, 3, 24), (3, 1, 24)),
    "short": ((1, 1, 4), (1, 2, 5)),
    "degree": ((4, 1, 32), (4, 2, 48)),
    "terms": ((1, 4, 14), (2, 4, 32)),
}


def datasets(seed, count, nprobe=512):
    seen = set()
    held = {}
    offset = 0
    for key, shapes in DEV.items():
        group = []
        for shape in shapes:
            group.append(generate(318900 + offset, nprobe, *shape, seen, mode=key))
            offset += 1
        held[key] = group
    train = [generate(seed + i, count, *shape, seen) for i, shape in enumerate(TRAIN)]
    return train, held
