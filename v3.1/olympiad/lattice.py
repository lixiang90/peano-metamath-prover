"""Random invariant bivariate polynomials, with a hidden integral rotation.

The training generator averages an arbitrary polynomial over a finite
subgroup, translates it by a random lattice point, removes its constant,
and makes its coefficients primitive. Only the resulting coefficients
are observed. Matrix and centre labels are checked by integer arithmetic.
"""

from functools import lru_cache
from itertools import product
from math import comb
import hashlib

import numpy as np

DEG = 6
SLOTS = tuple((d - j, j) for d in range(DEG + 1) for j in range(d + 1))
POS = {k: i for i, k in enumerate(SLOTS)}
IDENTITY = (1, 0, 0, 1)
LIMIT = 8
TRAIN_LIMIT = 5


def times(m, n):
    a, b, c, d = m
    e, f, g, h = n
    return (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)


def rotations(bound):
    # M and its inverse describe the same orbit. Choose b<0.
    out = []
    for a, b, c in product(
        range(-bound, bound + 1), range(-bound, 0), range(1, bound + 1)
    ):
        for tr in (-1, 0):
            d = tr - a
            if abs(d) <= bound and a * d - b * c == 1:
                out.append((a, b, c, d))
    return tuple(sorted(out, key=lambda p: (sum(map(abs, p)), max(map(abs, p)), p)))


CATALOGUE = rotations(LIMIT)
KNOWN = rotations(TRAIN_LIMIT)
NEW = tuple(m for m in CATALOGUE if m not in KNOWN)


def group(m):
    if m not in CATALOGUE:
        raise ValueError("unsupported matrix")
    values = [IDENTITY]
    while True:
        s = times(m, values[-1])
        if s == IDENTITY:
            return values
        if s in values or len(values) >= 4:
            raise ValueError("not order three or four")
        values.append(s)


def affine(m, u, v):
    a, b, c, d = m
    return (a, b, u - a * u - b * v, c, d, v - c * u - d * v)


@lru_cache(2048)
def linear(m):
    """Rows expand (a*x+b*y)^i(c*x+d*y)^j in the canonical basis."""
    a, b, c, d = m
    out = np.zeros((len(SLOTS), len(SLOTS)), dtype=np.int64)
    for row, (i, j) in enumerate(SLOTS):
        for s in range(i + 1):
            for t in range(j + 1):
                out[row, POS[s + t, i + j - s - t]] += (
                    comb(i, s) * comb(j, t) * a**s * b ** (i - s) * c**t * d ** (j - t)
                )
    return out


@lru_cache(512)
def translation(u, v):
    r = np.zeros((len(SLOTS), len(SLOTS)), dtype=np.int64)
    for k, (i, j) in enumerate(SLOTS):
        for m in range(i + 1):
            for n in range(j + 1):
                r[k, POS[m, n]] = comb(i, m) * comb(j, n) * u ** (i - m) * v ** (j - n)
    return r


def matches(row, m, u, v):
    """Exact equality test, using unbounded Python integers for the products."""
    if (
        not all(type(z) is int and abs(z) <= LIMIT for z in (*m, u, v))
        or m not in CATALOGUE
    ):
        return False
    if len(row) != len(SLOTS) or not all(isinstance(n, (int, np.integer)) for n in row):
        raise ValueError("integer coefficient vector required")
    x = np.array(list(map(int, row)), dtype=object) @ translation(u, v)
    return bool(np.array_equal(x @ linear(m), x))


def table(poly):
    z = [0] * len(SLOTS)
    for k, v in poly.items():
        z[POS[k]] = v
    return tuple(z)


def normalize(x):
    a = x.copy()
    a[:, 0] = 0
    g = np.gcd.reduce(np.abs(a), axis=1)
    a //= np.maximum(1, g[:, None])
    # Fix the global sign by the leading nonzero coefficient.
    last = a.shape[1] - 1 - (a[:, ::-1] != 0).argmax(1)
    a *= np.sign(a[np.arange(len(a)), last])[:, None]
    return a


def digest(row):
    return hashlib.blake2b(row.tobytes(), digest_size=16).digest()


def generate(rng, n, kind, seen):
    choices = NEW if kind == "matrix" else KNOWN
    if kind == "cubic":
        choices = [m for m in choices if m[0] + m[3] == -1]
    out = np.empty((n, len(SLOTS)), dtype=np.int64)
    label = np.empty((n, 6), dtype=np.int16)
    filled = 0
    degree = np.array([i + j for i, j in SLOTS], dtype=np.int8)
    operators = [sum(linear(g) for g in group(m)) for m in choices]
    for _ in range(200):
        size = min(8192, max(512, 2 * (n - filled)))
        index = rng.integers(len(choices), size=size)
        m = np.array(choices, dtype=np.int64)[index]
        if kind == "cubic":
            degrees = np.full(size, 3)
        elif kind == "lower":
            degrees = np.full(size, 2)
        else:
            degrees = rng.choice([4, 6, 6], size)
        a = rng.integers(-9, 10, (size, len(SLOTS)), dtype=np.int64)
        a *= degree <= degrees[:, None]
        a *= rng.random(a.shape) > 0.22
        b = np.empty_like(a)
        for j, op in enumerate(operators):
            mask = index == j
            b[mask] = a[mask] @ op
        ok = ((b != 0) & (degree == degrees[:, None])).any(1)
        if kind == "cubic":
            # No pure, translated, scaled or renamed copy of a public cubic
            # with a missing monomial, even in the diagnostic sample.
            ok &= (b[:, degree == 3] != 0).all(1)
        if kind == "shift":
            s = rng.integers(-8, 9, (size, 2), dtype=np.int64)
            ok &= (np.abs(s) > 4).any(1)
        else:
            s = rng.integers(-4, 5, (size, 2), dtype=np.int64)
            s[rng.random(size) < 0.2] = 0
        raw = np.empty_like(a)
        codes = (s[:, 0] + LIMIT) * 17 + (s[:, 1] + LIMIT)
        for code in np.unique(codes):
            mask = codes == code
            u, v = map(int, s[mask][0])
            raw[mask] = b[mask] @ translation(-u, -v)
        raw = normalize(raw)
        ok &= (raw != 0).sum(1) >= 3
        for j in np.flatnonzero(ok):
            key = digest(raw[j])
            if key in seen:
                continue
            seen.add(key)
            out[filled] = raw[j]
            label[filled] = (*m[j], *s[j])
            if filled < 25 or filled % 1000 == 0:
                if not matches(raw[j], tuple(map(int, m[j])), *map(int, s[j])):
                    raise ArithmeticError("failed invariance check")
            filled += 1
            if filled == n:
                return out, label
    raise ValueError("insufficient unique training instances")


def datasets(seed, n, probe=2048):
    seen = set()
    rng = np.random.default_rng(410091)
    dev = {
        k: [generate(rng, probe, k, seen)] for k in ("base", "cubic", "shift", "matrix")
    }
    train = [generate(np.random.default_rng(seed), n, "train", seen)]
    return train, dev
