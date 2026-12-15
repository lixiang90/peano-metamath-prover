"""Local lookahead teachers. Compiled only for large synthetic datasets."""

import numpy as np
from numba import njit

from . import sectors

move = njit(inline="always")(sectors.substitute)
mode = njit(inline="always")(sectors.choice)
span = njit(inline="always")(sectors.extent)


@njit
def value(s, depth):
    k = mode(s)
    if k < -1:
        return 1.0
    if not depth:
        if k >= 0:
            return 2.0 + min(40, span(s, k))
        return 4.0 + 12.0 * (np.log2(1 + span(s, 0)) + np.log2(1 + span(s, 1)))
    best = 1.0e8
    for i in range(3):
        if k >= 0 and i != k:
            continue
        cost = 1.0
        for j in range(2 * i, 2 * i + 2 + (i == 2)):
            cost += value(move(s, j), depth - 1)
            if cost > best:
                break
        best = min(best, cost)
    return best


@njit
def label(row, depth):
    costs = np.ones(3)
    for i in range(3):
        for j in range(2 * i, 2 * i + 2 + (i == 2)):
            costs[i] += value(move(row, j), depth - 1)
    return costs


@njit
def rows(data, depth):
    out = np.zeros((len(data), 3))
    for i in range(len(data)):
        s = data[i]
        row = (s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7], s[8], s[9], s[10], s[11])
        out[i] = label(row, depth)
    return out
