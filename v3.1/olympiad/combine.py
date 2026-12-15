"""Produce elimination subproblems by random changes of a polynomial basis.

A question is a matrix, one column per distinct monomial (constant included).
The last row is the goal. The unknown integer weights must be inferred from
the rows, not from the sequence of changes used by the generator.
"""

from dataclasses import dataclass
import hashlib

import numpy as np

LIMIT = 12
MODES = ("base", "dense", "more", "pair")


@dataclass(frozen=True)
class Shape:
    premises: int
    terms: int
    steps: int
    dense: bool = False
    max_scale: int = 3


# All training targets have >= 3 monomial slots. In particular no two affine
# polynomials with target 1 occur. The "pair" probes stay out of selection.
TRAIN = (
    Shape(2, 4, 3),
    Shape(3, 4, 5),
    Shape(3, 5, 7),
    Shape(4, 5, 8),
    Shape(5, 6, 9),
    Shape(6, 6, 12),
    Shape(4, 5, 8, True),
    Shape(6, 7, 12, True),
)
HARD = (
    Shape(3, 4, 6),
    Shape(4, 5, 10, True, 5),
    Shape(4, 6, 11, True),
    Shape(5, 6, 10),
    Shape(5, 7, 16, True, 4),
    Shape(6, 7, 12, True),
    Shape(6, 8, 15, True, 4),
    Shape(7, 9, 16),
    Shape(8, 9, 19, True, 4),
)
PROBE = {
    "base": (Shape(3, 4, 5), Shape(5, 6, 9)),
    "dense": (Shape(4, 6, 12, True, 4), Shape(6, 7, 15, True, 5)),
    "more": (Shape(7, 8, 17), Shape(8, 9, 20, True)),
    "pair": (Shape(2, 2, 4),),
}


def check(rows, weights):
    """Return a Boolean mask for exact signed identities, no floating point."""
    rows = np.asarray(rows)
    w = np.asarray(weights)
    if (
        rows.ndim != 3
        or w.shape != rows[:, :-1].shape[:2]
        or not np.issubdtype(rows.dtype, np.integer)
        or not np.issubdtype(w.dtype, np.integer)
    ):
        raise ValueError("expected integer coefficient tables and integer weights")
    if (
        rows.shape[1] > 65
        or (rows > 10**7).any()
        or (rows < -(10**7)).any()
        or (w > 10**7).any()
        or (w < -(10**7)).any()
    ):
        raise ValueError("outside exact integer checker range")
    return np.all(
        (rows[:, :-1].astype("int64") * w.astype("int64")[:, :, None]).sum(1)
        == rows[:, -1],
        axis=1,
    )


def sample(rng, shape, count):
    """Use row shears. A <- E A, w <- w E^-1 keeps g = w A constant."""
    n, d = shape.premises, shape.terms
    if not (2 <= n <= d <= 12 and 1 <= shape.steps <= 40):
        raise ValueError("unsupported dimensions")
    t = np.arange(count)
    # Upper triangular left block is nonsingular. Random sparse columns
    # change the polynomial basis, avoiding reliance on a unit matrix.
    rows = rng.integers(0, 7, (count, n, d), dtype=np.int64)
    rows[rng.random(rows.shape) < (0.17 if shape.dense else 0.68)] = 0
    i, j = np.tril_indices(n)
    rows[:, i, j] = 0
    rows[:, np.arange(n), np.arange(n)] = rng.integers(1, 4, (count, n))
    w = rng.integers(0, 3, (count, n), dtype=np.int64)
    w[rng.random(w.shape) < 0.8] = 0
    w[t, rng.integers(n, size=count)] = 1
    if d == 2:
        rows[:] = np.eye(2, dtype=np.int64)
        w[:] = (1, 0)
    g = np.einsum("bij,bi->bj", rows, w)
    for _ in range(shape.steps):
        i = rng.integers(n, size=count)
        j = (i + rng.integers(1, n, size=count)) % n
        c = rng.integers(1, shape.max_scale + 1, size=count)
        wi = w[t, j] - c * w[t, i]
        ri = rows[t, i] + c[:, None] * rows[t, j]
        ok = (np.abs(wi) <= LIMIT) & (ri.max(1) <= 1023)
        w[t[ok], j[ok]] = wi[ok]
        rows[t[ok], i[ok]] = ri[ok]

    good = np.count_nonzero(w, 1) >= 2
    if d > 2:
        good &= np.count_nonzero(rows.max(1), axis=1) >= 3
    elif d == 2:
        # Keep the affine transfer panel separate from the public problem.
        good &= rows.max((1, 2)) < 20
    rows, w, g = rows[good], w[good], g[good]
    r = np.arange(len(w))[:, None]
    perm = rng.random(w.shape).argsort(1)
    w = w[r, perm]
    rows = np.concatenate([rows[r, perm], g[:, None]], 1)
    rows = np.take_along_axis(rows, rng.random(g.shape).argsort(1)[:, None], axis=2)
    if not check(rows, w).all():
        raise ArithmeticError("invalid generator output")
    return rows.astype(np.int16), w.astype(np.int16)


def keys(rows):
    """Permutation-invariant exclusion filter; collisions exclude extra items."""
    # Sort cells in each row, hash each row then sort premise row hashes.
    # Intentionally err on the side of excluding column-shuffled analogues.
    folded = np.sort(rows, axis=-1).astype(np.uint64)
    p = np.power(np.uint64(1031), np.arange(rows.shape[-1], dtype=np.uint64))
    h = folded @ p
    h[:, :-1].sort(axis=-1)
    q = np.power(np.uint64(65537), np.arange(h.shape[-1], dtype=np.uint64))
    return h @ q


def make(rng, shape, count, seen):
    x, y, need = [], [], count
    for attempt in range(55):
        rows, w = sample(rng, shape, min(16384, max(256, need * 2)))
        local = seen.setdefault((shape.premises, shape.terms), set())
        take = []
        for i, key in enumerate(keys(rows).tolist()):
            if key in local:
                continue
            local.add(key)
            take.append(i)
            if len(take) == need:
                break
        x.append(rows[take])
        y.append(w[take])
        need -= len(take)
        if not need:
            break
    if need:
        raise RuntimeError(
            f"insufficient unique examples {shape}: {count - need}/{count}"
        )
    return np.concatenate(x), np.concatenate(y)


def datasets(seed, per_shape, probes=512, hard=False):
    """Draw probes first so their membership stays fixed across scales."""
    held, train = {}, []
    prng = np.random.default_rng(311502)
    seen = {}
    for split, shapes in PROBE.items():
        held[split] = [
            make(prng, s, 12 if split == "pair" else probes, seen) for s in shapes
        ]
    rng = np.random.default_rng(seed)
    for s in TRAIN:
        train.append(make(rng, s, per_shape, seen))
    if hard:
        for s in HARD:
            train.append(make(rng, s, per_shape, seen))
    return train, held


def digest(batches):
    h = hashlib.sha256()
    for x, y in batches:
        h.update(repr(x.shape).encode())
        h.update(x.tobytes())
        h.update(y.tobytes())
    return h.hexdigest()


def ranked(logits, count):
    """Exact k-best joint proposal enumeration under the factorized policy."""
    import heapq

    a = np.asarray(logits, dtype=np.float64)
    if a.ndim != 2 or a.shape[1] != 2 * LIMIT + 1 or not np.isfinite(a).all():
        raise ValueError("bad scores")
    order = (-a).argsort(axis=1, kind="stable")
    scores = np.take_along_axis(a, order, 1)
    start = (0,) * len(a)
    todo = [(0.0, start)]
    seen = {start}
    for _ in range(count):
        if not todo:
            return
        cost, state = heapq.heappop(todo)
        yield tuple(int(order[i, v]) - LIMIT for i, v in enumerate(state))
        for i, v in enumerate(state):
            if v + 1 < a.shape[1]:
                nxt = state[:i] + (v + 1,) + state[i + 1 :]
                if nxt not in seen:
                    seen.add(nxt)
                    heapq.heappush(todo, (cost + scores[i, v] - scores[i, v + 1], nxt))
