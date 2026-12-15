"""Complete a binary form with an unknown last coefficient.

Input: monic x^d + c_1 x^(d-1)y + ... + c_(d-1) x y, with the y^d
term missing. Ask for a product P*Q extending the input such that each
factor is at least y^k on x,y >= 0. The lower bounds must be certified
coefficientwise on each of the two cones x>=y and y>=x.
"""

from functools import lru_cache
from itertools import product
from math import comb

import numpy as np

LIMIT = 8
MAX_FACTOR = 4
MAX_OTHER = 6
TOTAL = MAX_FACTOR + MAX_OTHER
SIZES = ((2, 3), (2, 4), (2, 5), (3, 3), (3, 4), (3, 5), (4, 4), (4, 5))


@lru_cache(None)
def cones(k):
    return (
        np.array(
            [[comb(k - i, t) for t in range(k + 1)] for i in range(k + 1)],
            dtype=np.int64,
        ),
        np.array(
            [[comb(i, t) for t in range(k + 1)] for i in range(k + 1)], dtype=np.int64
        ),
    )


def good(f):
    k = f.shape[-1] - 1
    a = f.copy()
    a[..., -1] -= 1
    high, low = cones(k)
    return ((a @ high) >= 0).all(-1) & ((a @ low) >= 0).all(-1)


def legal(f):
    if (
        not 1 < len(f) <= 1 + MAX_OTHER
        or f[0] != 1
        or any(type(t) is not int or abs(t) > LIMIT for t in f)
    ):
        return False
    return bool(good(np.array(f, dtype=np.int64)))


def convolve(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, v in enumerate(p):
        for j, w in enumerate(q):
            r[i + j] += v * w
    return tuple(r)


def complete(observed, factor):
    """One proposed left factor determines all coefficients of the other."""
    left_degree = len(factor) - 1
    r = len(observed) - left_degree
    if (
        not 1 <= left_degree <= MAX_FACTOR
        or not 1 <= r <= MAX_OTHER
        or not legal(factor)
        or observed[0] != 1
    ):
        return None
    q = [1]
    for j in range(1, r + 1):
        value = int(observed[j]) - sum(
            factor[i] * q[j - i] for i in range(1, min(left_degree, j) + 1)
        )
        if abs(value) > LIMIT:
            return None
        q.append(value)
    other = tuple(q)
    if not legal(other):
        return None
    got = convolve(factor, other)
    if got[:-1] != tuple(observed):
        return None
    return dict(left=tuple(factor), right=other, coefficient=got[-1])


@lru_cache(None)
def factors(d):
    if not 1 <= d <= MAX_FACTOR:
        raise ValueError("factor degree outside grammar")
    raw = np.array(
        [
            (1, *k, c)
            for k in product(range(-LIMIT, LIMIT + 1), repeat=d - 1)
            for c in range(1, LIMIT + 1)
        ],
        dtype=np.int64,
    )
    raw = raw[good(raw)]
    order = np.lexsort((raw[:, 1], (raw < 0).sum(1), np.abs(raw).sum(1)))
    return raw[order].astype(np.int16)


def draw(rng, n, d, mode):
    if d <= 4 and mode == "base":
        available = factors(d)
        return available[rng.integers(len(available), size=n)]
    items = []
    left = n
    while left:
        k = 3 * left + 20
        raw = rng.integers(-LIMIT, LIMIT + 1, size=(k, d + 1), dtype=np.int16)
        raw[:, 0] = 1
        raw[:, -1] = rng.integers(1, LIMIT + 1, size=k, dtype=np.int16)
        if mode == "sparse":
            raw[:, 1:-1] *= rng.random((k, d - 1)) > 0.52
        taken = raw[good(raw)][:left]
        items.append(taken)
        left -= len(taken)
    return np.concatenate(items)


def features(p, d):
    if not (1 <= d <= MAX_FACTOR and 1 <= len(p) - d <= MAX_OTHER):
        raise ValueError("bad dimensions")
    return (d, len(p) - d, *p, *([0] * (TOTAL - len(p))))


def sample(rng, size, d, e, seen, mode="base"):
    data = np.zeros((size, TOTAL + 2), dtype=np.int16)
    labels = np.zeros((size, MAX_FACTOR), dtype=np.int16)
    count = 0
    for _ in range(180):
        n = max(512, min(8192, 2 * (size - count)))
        p = draw(rng, n, d, mode)
        q = draw(rng, n, e, mode)
        if d == e:
            before = (p != q).argmax(1)
            rows = np.arange(len(p))
            flip = p[rows, before] > q[rows, before]
            p[flip], q[flip] = q[flip].copy(), p[flip].copy()
        obs = np.zeros((n, d + e + 1), dtype=np.int16)
        for i in range(d + 1):
            obs[:, i : i + e + 1] += p[:, i : i + 1] * q
        good_ids = np.flatnonzero(np.count_nonzero(obs[:, 1:-1], axis=1) >= 1)
        for i in good_ids:
            # Ignore the hidden coefficient and the degree split when deduplicating.
            key = obs[i, :-1].tobytes()
            if key in seen:
                continue
            seen.add(key)
            data[count, : d + e + 2] = (d, e, *obs[i, :-1])
            labels[count, :d] = p[i, 1:]
            if count < 8 or count % 1000 == 0:
                if not complete(tuple(obs[i, :-1].tolist()), tuple(p[i].tolist())):
                    raise ArithmeticError("invalid completion label")
            count += 1
            if count == size:
                return data, labels
    raise ValueError("not enough distinct forms")


def datasets(seed, count, probe=512, augment=False):
    seen = set()
    rng = np.random.default_rng(515817)
    dev = {}
    for name, mode, sizes in [
        ("base", "base", ((2, 3), (3, 4), (4, 5), (4, 4))),
        ("sparse", "sparse", ((2, 4), (3, 4), (4, 4), (4, 5))),
        ("larger", "base", ((3, 6), (4, 6))),
        ("quartic", "base", ((2, 2),)),
    ]:
        dev[name] = [sample(rng, probe, d, e, seen, mode) for d, e in sizes]
    rng = np.random.default_rng(seed)
    train = [sample(rng, count, d, e, seen) for d, e in SIZES]
    if augment:
        train.extend(
            sample(rng, count, d, e, seen, "sparse") for d, e in SIZES if d + e >= 7
        )
    return train, dev


def priority(scores, d):
    rows = factors(d)
    values = sum(scores[i, rows[:, i + 1] + LIMIT] for i in range(d))
    return (-values).argsort(kind="stable")


def evaluation_filter(observed, d, points=(1, -1, 2, -2)):
    """Candidate left factor must divide each specialization.

    Last coefficient must be P(0,1)*Q(0,1). Try all legal last digits
    of Q, but never use a known completion. No factorization oracle.
    """
    pool = factors(d).astype(np.int64)
    active = np.arange(len(pool))
    choices = np.ones((len(pool), LIMIT), dtype=bool)
    extra = pool[:, -1, None] * np.arange(1, LIMIT + 1)
    for t in points:
        m = pool[active] @ np.array([t**i for i in range(d, -1, -1)], dtype=np.int64)
        value = sum(int(a) * t ** (len(observed) - i) for i, a in enumerate(observed))
        q = extra[active] + value
        matches = np.where(
            m[:, None] == 0, q == 0, q % np.maximum(1, np.abs(m[:, None])) == 0
        )
        choices[active] &= matches
        active = active[choices[active].any(1)]
        if not len(active):
            break
    return active


def search(observed, d, mode="size", model=None, limit=256):
    """The model reorders the same bank of possible left factors."""
    from time import perf_counter

    if type(limit) is not int or limit < 1:
        raise ValueError("positive proposal budget required")
    if (
        any(type(v) is not int or abs(v) > 10000 for v in observed)
        or not observed
        or observed[0] != 1
    ):
        raise ValueError("integer prefix required")
    x = features(observed, d)
    start = perf_counter()
    bank = factors(d)
    if mode == "size":
        order = np.arange(len(bank))
    elif mode == "points":
        order = evaluation_filter(observed, d)
    elif mode == "wide":
        order = evaluation_filter(observed, d, points=(17, -17))
    elif mode in ("neural", "joint"):
        import torch

        with torch.inference_mode():
            data = torch.tensor([x], device=next(model.parameters()).device)
            scores = model(data)[0].float().cpu().numpy()
        order = priority(scores, d)
        if mode == "joint":
            mask = np.zeros(len(bank), dtype=bool)
            mask[evaluation_filter(observed, d)] = True
            order = order[mask[order]]
    else:
        raise ValueError("unknown priority")
    first = None
    result = None
    count = 0
    for j in order[:limit]:
        count += 1
        factor = tuple(bank[j].tolist())
        if first is None:
            first = factor
        result = complete(observed, factor)
        if result:
            break
    return dict(
        pool=len(bank),
        available=len(order),
        first=first,
        tested=count,
        result=result,
        seconds=perf_counter() - start,
    )
