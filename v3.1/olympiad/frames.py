"""Score possible symmetries in coordinates intrinsic to each candidate.

An elliptic M = [[a,b],[c,d]] preserves c*x^2+(d-a)*x*y-b*y^2.
Sample the leading form on that ellipse. The same network scores all
candidates, including new integer matrices. The centre, if uniquely
determined by the two leading degrees, is recovered by exact arithmetic.
"""

from functools import lru_cache
import numpy as np
from .lattice import CATALOGUE, SLOTS, POS, linear, matches


D = np.array([i + j for i, j in SLOTS])
ANGLES = np.arange(16) * np.pi / 16


@lru_cache(None)
def rays():
    circle = np.stack([np.cos(ANGLES), np.sin(ANGLES)])
    rows = []
    for a, b, c, d in CATALOGUE:
        q = np.array([[c, (d - a) / 2], [(d - a) / 2, -b]])
        x, y = np.linalg.cholesky(np.linalg.inv(q)) @ circle
        rows.append([x**i * y**j for i, j in SLOTS])
    return np.stack(rows).transpose(1, 0, 2).copy()


def projections(data):
    """B x matrix x 16. Use float64 before normalization for large shears."""
    x = np.asarray(data, dtype=np.float64)
    degree = ((x != 0) * D).max(axis=1)
    feature = x * (D == degree[:, None])
    u = feature @ rays().reshape(len(SLOTS), -1)
    samples = u.reshape(len(x), len(CATALOGUE), -1)
    power = (samples * samples).sum(-1, keepdims=True)
    return samples / np.sqrt(np.maximum(power, 1e-30))


def isotropy(data):
    """Strong symbolic priority: the second angular moment must vanish.

    Squaring a real form makes the direction period pi. 16 directions
    integrate the moment exactly over degrees <=6 in exact arithmetic.
    This is a necessary condition only. All proposals still get the
    full polynomial invariance check, including lower degree terms.
    """
    f = projections(data)
    z = (f * f) @ np.stack([np.cos(2 * ANGLES), np.sin(2 * ANGLES)], axis=1)
    return -np.linalg.norm(z, axis=-1)


@lru_cache(None)
def blocks(m, degree):
    post = linear(m)
    head = np.flatnonzero(D == degree)
    next_ = np.flatnonzero(D == degree - 1)
    op = post[np.ix_(next_, next_)].astype(object)
    dx = np.zeros((len(head), len(next_)), dtype=object)
    dy = dx.copy()
    for k, r in enumerate(head):
        i, j = SLOTS[r]
        if i:
            dx[k, POS[i - 1, j] - int(next_[0])] = i
        if j:
            dy[k, POS[i, j - 1] - int(next_[0])] = j
    a, b, c, d = m
    return (
        head,
        next_,
        ((1 - a) * dx - c * dy) @ op,
        (-b * dx + (1 - d) * dy) @ op,
        np.eye(len(next_), dtype=np.int64).astype(object) - op,
    )


def recover(row, m):
    """Solve for centre z in F(MX + (I-M)z) = F(X) at degree d−1."""
    r = np.array(tuple(map(int, row)), dtype=object)
    if len(r) != len(SLOTS) or m not in CATALOGUE:
        raise ValueError("unsupported shape")
    d = int(((r != 0) * D).max())
    if d < 2:
        return None
    u, v, p, q, e = blocks(m, d)
    left = r[u] @ p
    right = r[u] @ q
    target = r[v] @ e
    i = next((i for i in range(d) if left[i] or right[i]), None)
    if i is None:
        return None
    for j in range(i + 1, d):
        det = left[i] * right[j] - left[j] * right[i]
        if det:
            a, ra = divmod(int(target[i] * right[j] - target[j] * right[i]), int(det))
            b, rb = divmod(int(left[i] * target[j] - left[j] * target[i]), int(det))
            if ra or rb or not np.array_equal(a * left + b * right, target):
                return None
            return (a, b)
    return None


def search(row, order, limit=27):
    feasible = 0
    if limit < 1:
        raise ValueError("positive limit required")
    count = 0
    for index in order[:limit]:
        count += 1
        m = CATALOGUE[int(index)]
        s = recover(row, m)
        if not s or max(map(abs, s)) > 8:
            continue
        feasible += 1
        if matches(row, m, *s):
            return dict(choice=(m, *s), tested=count, full=feasible)
    return dict(choice=None, tested=count, full=feasible)
