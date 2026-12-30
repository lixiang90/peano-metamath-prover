"""Matched comparisons. The resampling and sign unit is an entire random seed."""

from collections import Counter

import numpy as np


def signs(differences):
    scores = Counter({0: 1})
    total = 0
    for x in differences:
        diff = int(x)
        if diff != x:
            raise ValueError("need integer differences")
        total += diff
        prior = scores
        scores = Counter()
        for k, v in prior.items():
            scores[k + diff] += v
            scores[k - diff] += v
    return sum(count for k, count in scores.items() if abs(k) >= abs(total)) / (2 ** len(differences))


def paired(exposure, wins, reference, *, integer=True, n=10000, seed=490321):
    a = np.asarray(exposure)
    x = np.asarray(wins)
    y = np.asarray(reference)
    if len(a) != len(x) or len(a) != len(y) or a.ndim != 1 or x.ndim != 1 or y.ndim != 1:
        raise ValueError("need vectors of matched seed counts")
    ok = a > 0
    if np.any((~ok) & ((x != 0) | (y != 0))) or np.any(a < 0):
        raise ValueError("invalid group with no exposure")
    a, x, y = a[ok], x[ok], y[ok]
    if not len(a):
        return dict(n=0, seeds=0)
    d = x - y
    effect = float(d.sum() / a.sum())
    if len(a) >= 3 and n:
        rng = np.random.default_rng(seed)
        take = rng.integers(len(a), size=(n, len(a)), dtype=np.int32)
        interval = np.quantile(d[take].sum(1) / a[take].sum(1), [0.025, 0.975]).tolist()
    else:
        interval = None
    cast = int if integer else float
    return dict(
        n=int(a.sum()),
        seeds=len(a),
        won=cast(x.sum()),
        reference=cast(y.sum()),
        net=cast(d.sum()),
        delta=effect,
        ci=interval,
        flip=signs(d) if integer else None,
        better=int(np.sum(d > 0)),
        worse=int(np.sum(d < 0)),
        tied=int(np.sum(d == 0)),
    )


def auc(y, score):
    y = np.asarray(y, dtype=bool).reshape(-1)
    score = np.asarray(score).reshape(-1)
    if y.shape != score.shape:
        raise ValueError("shape mismatch")
    a = int(y.sum())
    b = len(y) - a
    if min(a, b) == 0:
        return None
    _, inverse, count = np.unique(score, return_inverse=True, return_counts=True)
    mid = np.cumsum(count) - 0.5 * (count - 1)
    return float((mid[inverse[y]].sum() - a * (a + 1) / 2) / (a * b))
