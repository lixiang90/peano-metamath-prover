"""Improve the policy from measured full subtree sizes rather than matching
a fixed-depth teacher. Incomplete subtrees are censored at a common budget.
"""

import numpy as np
from numba import njit

from .sectorlabels import move, mode, label


@njit
def cost(row, root, horizon, budget):
    stack = np.empty((budget + 3, 12), dtype=np.int64)
    stack[0] = row
    tail = 1
    work = 0
    while tail > 0:
        work += 1
        if work >= budget:
            return budget
        tail -= 1
        r = stack[tail]
        s = (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11])
        action = mode(s)
        if action < -1:
            continue
        if action == -1:
            action = root if work == 1 else label(s, horizon).argmin()
        count = 2 + (action == 2)
        if tail + count + work >= budget:
            return budget
        for j in range(2 * action, 2 * action + count):
            stack[tail] = move(s, j)
            tail += 1
    return work


@njit(nogil=True)
def roll(data, horizon, budget=256):
    out = np.empty((len(data), 3))
    for i in range(len(data)):
        for j in range(3):
            out[i, j] = cost(data[i], j, horizon, budget)
    return out


def parallel(data, horizon, workers=6):
    from concurrent.futures import ThreadPoolExecutor

    if not 1 <= horizon <= 6:
        raise ValueError("bad horizon")
    roll(data[:1], horizon)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        batches = np.array_split(data, workers * 8)
        return np.concatenate(list(pool.map(lambda a: roll(a, horizon), batches)))
