"""Generate independent polynomial systems and exact, multi-label modular tasks.

Question: can the equations f_i(x)=g_i(y_i) hold simultaneously? The y_i
are independent variables. A successful modulus excludes all residues of x.
Other moduli are failures of this tactic, never proof of satisfiability.
"""

from functools import lru_cache
import hashlib

import numpy as np

# Prime powers suffice for finding a contradiction by one finite modulus.
# The checker works on composite moduli too.
MODS = (2, 3, 4, 5, 7, 8, 9, 11, 13, 16, 17, 19, 23, 25, 27, 29, 31, 32)
MAX_DEG = 4
FAMILIES = ("mixed", "sparse", "shifted")


@lru_cache(None)
def powers(m):
    a = np.power(
        np.arange(m, dtype=np.int32)[None],
        np.arange(MAX_DEG + 1, dtype=np.int32)[:, None],
    )
    return (a % m).astype(np.int32)


def inspect(x):
    x = np.asarray(x)
    if (
        x.ndim != 4
        or x.shape[-2:] != (2, MAX_DEG + 1)
        or x.shape[1] < 1
        or not np.issubdtype(x.dtype, np.integer)
        or (x < 0).any()
        or (x > 1023).any()
    ):
        raise ValueError("expected nonnegative coefficient lists")
    return x.astype(np.int32, copy=False)


def valid_rows(x, m):
    if type(m) is not int or not 2 <= m <= 32:
        raise ValueError("modulus outside 2..32")
    a = inspect(x)
    residues = (a @ powers(m)) % m
    bit = np.left_shift(np.uint32(1), residues.astype(np.uint32))
    image = np.bitwise_or.reduce(bit[:, :, 1], axis=-1)
    return (image[:, :, None] & bit[:, :, 0]) != 0


def labels(x, moduli=MODS):
    a = inspect(x)
    return np.stack([~valid_rows(a, m).all(axis=1).any(axis=1) for m in moduli], axis=1)


def evaluate_poly(p, r, m):
    n = 0
    for c in reversed(p):
        n = (n * r + int(c)) % m
    return n


def certificate(system, m):
    """Return one failing equation per residue, verified independently of NumPy."""
    if type(m) is not int or m < 2 or m > 1024:
        raise ValueError("bad modulus")
    a = inspect(np.asarray(system)[None])[0].tolist()
    possible = [{evaluate_poly(g, s, m) for s in range(m)} for f, g in a]
    cuts = []
    for r in range(m):
        fail = next(
            (
                i
                for i, (f, g) in enumerate(a)
                if evaluate_poly(f, r, m) not in possible[i]
            ),
            None,
        )
        if fail is None:
            return None
        cuts.append(fail)
    return cuts


def solve(system, order=MODS):
    attempts = []
    for m in order:
        cuts = certificate(system, int(m))
        attempts.append(int(m))
        if cuts is not None:
            return {"modulus": int(m), "cuts": cuts, "tried": attempts}
    return {"modulus": None, "cuts": [], "tried": attempts}


def group_id(x):
    # Remove equation order and common offsets on both sides.
    a = inspect(x).copy()
    a[:, :, :, 0] -= a[:, :, :, 0].min(2, keepdims=True)
    # Primitive pairs are invariant under common scaling.
    a = a.reshape(*a.shape[:2], -1)
    a //= np.gcd.reduce(a, axis=-1, keepdims=True).clip(1)
    w = np.power(np.uint64(257), np.arange(a.shape[2], dtype=np.uint64))
    h = np.sort(a.astype(np.uint64) @ w, axis=1)
    return h @ np.power(np.uint64(65537), np.arange(a.shape[1], dtype=np.uint64))


def random_systems(rng, n, k, family="mixed"):
    if family not in FAMILIES:
        raise ValueError("unknown family")
    a = rng.integers(0, 20, (n, k, 2, MAX_DEG + 1), dtype=np.int32)
    a[..., 1:] *= rng.random((n, k, 2, MAX_DEG)) < (0.35 if family == "mixed" else 0.12)
    leading = rng.integers(1, MAX_DEG + 1, (n, k, 2))
    # Every side contains at least one nonconstant term.
    i = np.arange(n)[:, None, None]
    j = np.arange(k)[None, :, None]
    z = np.arange(2)[None, None, :]
    a[i, j, z, leading] = rng.choice(
        [1, 1, 1, 2, 3, 4, 5, 7, 8, 9, 11, 13, 16], size=(n, k, 2)
    )
    if family == "sparse":
        a[:, :, :, 0] *= rng.random((n, k, 2)) < 0.7
    if family == "shifted":
        # Translation of x and private y coordinates: a structural stress test.
        # Use degrees <=3 and x -> x+1 to keep all coefficients small.
        a[..., 3] += a[..., 4]
        a[..., 4] = 0
        a[..., 0] += a[..., 1] + a[..., 2] + a[..., 3]
        a[..., 1] += 2 * a[..., 2] + 3 * a[..., 3]
        a[..., 2] += 3 * a[..., 3]
    # Keep simultaneous affine-vs-pure-square systems for public transfer.
    affine = (a[:, :, 0, 2:] == 0).all(2)
    square = (a[:, :, 1, 2] > 0) & (a[:, :, 1, 1] == 0) & (a[:, :, 1, 3:] == 0).all(2)
    same = (a[:, :, 0] == a[:, :, 1]).all(2)
    return a[~((affine & square).all(1) | same.any(1))].astype(np.int16)


def sample(rng, count, k, family, seen, obstructions_only=False, attempts=150):
    want = count
    examples = []
    masks = []
    seen = seen.setdefault(k, set())
    for _ in range(attempts):
        x = random_systems(rng, min(8192, max(512, 2 * want)), k, family)
        y = labels(x)
        good = y.any(1) if obstructions_only else np.ones(len(y), dtype=bool)
        keys = group_id(x).tolist()
        take = []
        for i in np.flatnonzero(good):
            if keys[i] not in seen:
                seen.add(keys[i])
                take.append(i)
                if len(take) == want:
                    break
        examples.append(x[take])
        masks.append(y[take])
        want -= len(take)
        if want == 0:
            return np.concatenate(examples), np.concatenate(masks)
    raise RuntimeError("insufficient systems")


def datasets(seed, count, probes=1024):
    seen = {}
    devrng = np.random.default_rng(150372)
    held = {}
    for split, family, sizes in (
        ("base", "mixed", (2, 3)),
        ("shifted", "shifted", (2, 3)),
        ("more", "sparse", (5, 6)),
    ):
        held[split] = [sample(devrng, probes, k, family, seen, True) for k in sizes]
    rng = np.random.default_rng(seed)
    train = [
        sample(rng, count, k, family, seen, True)
        for family in ("mixed", "sparse")
        for k in (1, 2, 3, 4)
    ]
    return train, held


def fingerprint(batches):
    h = hashlib.sha256()
    for x, y in batches:
        h.update(repr(x.shape).encode())
        h.update(x.tobytes())
        h.update(y.tobytes())
    return h.hexdigest()


def square_obstruction(coeffs):
    return np.array(
        [[[0, n, 0, 0, 0], [1, 0, 1, 0, 0]] for n in coeffs], dtype=np.int16
    )
