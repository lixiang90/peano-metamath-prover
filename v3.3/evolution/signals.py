"""Convert real powerset trials into value, interaction and retrieval targets."""

from itertools import combinations
from math import comb

import numpy as np

# Columns [0..2] and [3..5] concern background and extension respectively.
# Each triple reports solo utility, average over all contexts and last-in.
NITEM = 6
NPAIR = 4
COST = 0.06


def transforms(k):
    """Linear contrasts in bitmask order. Edges follow itertools.combinations."""
    count = 1 << k
    if k < 2:
        raise ValueError("need at least two rules")
    items = np.zeros((k, 3, count))
    for i in range(k):
        bit = 1 << i
        items[i, 0, bit] = 1
        items[i, 0, 0] = -1
        items[i, 2, -1] = 1
        items[i, 2, -1 - bit] = -1
        for s in range(count):
            if not s & bit:
                weight = 1 / (k * comb(k - 1, s.bit_count()))
                items[i, 1, s | bit] += weight
                items[i, 1, s] -= weight
    edges = np.zeros((comb(k, 2), 2, count))
    for row, (i, j) in enumerate(combinations(range(k), 2)):
        a, b = 1 << i, 1 << j
        for s in range(count):
            if not s & (a | b):
                w = 1 / ((k - 1) * comb(k - 2, s.bit_count()))
                for offset, sign in ((0, 1), (a, -1), (b, -1), (a | b, 1)):
                    edges[row, 1, s | offset] += sign * w
                    if s == 0:
                        edges[row, 0, s | offset] += sign
    return items, edges


def responses(rows, cfg, offset):
    data = np.array([x["responses"] for x in rows], dtype=np.float64)
    if data.shape != (len(rows), 1 << cfg.size, 3):
        raise ValueError("incomplete futures")
    solved = data[:, :, 0] >= 0
    work = 0.5 * (data[:, :, 1] / cfg.expansions + data[:, :, 2] / cfg.tests)
    utility = solved * (1 - COST * work)
    if not (np.all(work >= 0) and np.all(work <= 1)):
        raise ValueError("cost above cap")
    effects = np.zeros((len(rows), cfg.size, 3), dtype=np.float32)
    for i in range(cfg.size):
        bit = 1 << i
        g = np.arange(1 << cfg.size)
        base = g[(g & bit) == 0]
        diff = solved[:, base | bit].astype(np.int8) - solved[:, base]
        effects[:, i, 0] = np.mean(diff > 0, axis=1)
        effects[:, i, 1] = np.mean(diff < 0, axis=1)
        effects[:, i, 2] = [int(any(offset + i in path for path in x["paths"])) for x in rows]
    return utility, solved, effects


def labels(utility, solved, source, matrices):
    """Keep the two distributions separate. A missing population is masked."""
    v, p = matrices
    totals = np.zeros((2, v.shape[-1]))
    wins = np.zeros_like(totals)
    weights = np.zeros(2)
    for j in range(2):
        idx = source == j
        if idx.any():
            totals[j] = utility[idx].mean(0)
            wins[j] = solved[idx].mean(0)
            weights[j] = 1
    y = np.einsum("ijm,sm->isj", v, totals).reshape(len(v), NITEM)
    z = np.einsum("ijm,sm->isj", p, totals).reshape(len(p), NPAIR)
    if not np.allclose(y[:, 1::3].sum(axis=0), totals[:, -1] - totals[:, 0]):
        raise ArithmeticError()
    return y, z, totals, wins, weights


class History:
    """Empirical mean by exact alpha-normalized public formula, plus one global observation."""

    def __init__(self, avg, entries):
        self.avg = np.asarray(avg, dtype=np.float32)
        self.entries = entries

    @classmethod
    def fit(cls, tag, y, valid):
        rows = tag.reshape(-1)
        credits = y.reshape(-1, NITEM).astype(np.float64)
        active = np.repeat(np.repeat(valid[:, None, :], tag.shape[1], axis=1), 3, axis=-1).reshape(
            -1, NITEM
        )
        if not len(rows) or not (active.sum(0) > 0).all():
            raise ValueError("missing population")
        avg = (credits * active).sum(0) / active.sum(0)
        catalog = {}
        for raw, x, ok in zip(rows, credits, active):
            name = raw.decode("ascii")
            if name not in catalog:
                catalog[name] = [np.zeros(NITEM), np.zeros(NITEM)]
            catalog[name][0] += x * ok
            catalog[name][1] += ok
        entries = {
            name: ((value + avg) / (count + 1)).tolist() + [int(count[0]), int(count[3])]
            for name, (value, count) in catalog.items()
        }
        return cls(avg, entries)

    def public(self):
        return dict(avg=self.avg.tolist(), entries=self.entries)

    def lookup(self, tags):
        default = self.avg.tolist() + [0, 0]
        values = np.asarray(
            [
                self.entries.get(t.decode("ascii") if hasattr(t, "decode") else t, default)
                for t in tags.reshape(-1)
            ],
            dtype=np.float32,
        )
        return values.reshape((*tags.shape, NITEM + 2))


def crossfit(a, folds=8):
    first = a["seed"]
    n = len(set(first.tolist()))
    folds = min(folds, n)
    if folds < 2:
        raise ValueError("insufficient histories")
    part = {s: i % folds for i, s in enumerate(sorted(set(first.tolist())))}
    assignment = np.asarray([part[s] for s in first.tolist()])
    out = np.empty((*a["tag"].shape, NITEM + 2), dtype=np.float32)
    for j in range(folds):
        seen = assignment != j
        model = History.fit(a["tag"][seen], a["y"][seen], a["valid"][seen])
        out[~seen] = model.lookup(a["tag"][~seen])
    full = History.fit(a["tag"], a["y"], a["valid"])
    return full, out, assignment
