"""Inference controls on synthetic development goals. Never change a weight."""

import argparse
from pathlib import Path
from random import Random

import numpy as np

from .evaluate import Model, study
from .features import Codec
from .records import checksum, guard


class Counts:
    """Two static orderings from the already used training targets."""

    def __init__(self, lib, table, rate):
        self.codec = Codec(lib)
        with np.load(table, allow_pickle=False) as data:
            mask = data["valid"]
            if not np.array_equal(self.codec.schema, data["schema"]):
                raise ValueError("unknown schema order")
            keys = data["a"][mask]
            n = len(self.codec.schema)
            wins = np.bincount(keys, weights=data["pi"][mask], minlength=n)
            trials = np.bincount(keys, minlength=n)
        self.lookup = (np.log((wins + 0.5) / (trials + 1)) if rate else np.log1p(wins)).tolist()

    def scores(self, batch, *args):
        return [[self.lookup[label] for label, _ in item[1]] for item, _ in batch]


class Scramble:
    """Keep every legal option and budget, break the alignment of one channel."""

    def __init__(self, net, mode, seed):
        self.net = net
        self.codec = net.codec
        self.mode = mode
        self.rng = Random(seed)

    def scores(self, batch, benefit, prior):
        alt = []
        for i, ((seq, rows, over), options) in enumerate(batch):
            shift = self.rng.randrange(1, len(rows))
            other = rows[shift:] + rows[:shift]
            if self.mode in ("state", "static"):
                seq = batch[(i + 1) % len(batch)][0][0]
            if self.mode in ("local", "static"):
                rows = [(a, g) for (a, _), (_, g) in zip(rows, other, strict=True)]
            if self.mode == "rule":
                rows = [(b, f) for (_, f), (b, _) in zip(rows, other, strict=True)]
            alt.append(((seq, rows, over), options))
        return self.net.scores(alt, benefit, prior)


def main(a):
    guard(a.table, a.model, a.base, a.queries, a.out)
    a.models = [a.model]
    a.methods = ["heuristic", "short", "support"]
    a.extra = None
    a.count = 0
    a.benefit = a.prior = 0

    def controls(lib):
        yield "frequency", Counts(lib, a.table, False)
        yield "conditional", Counts(lib, a.table, True)
        net = Model(lib, a.model, a.device)
        for kind in ("state", "local", "rule", "static"):
            yield kind, Scramble(net, kind, a.seed)

    study(a, (dict(seed=a.seed, table=checksum(a.table)), controls), inputs=(a.table,))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "queries", "out", "model", "table"):
        p.add_argument(k, type=Path)
    p.add_argument("--seed", type=int, default=3337001)
    p.add_argument("--limit", type=int, default=24)
    p.add_argument("--work", type=int, default=16000)
    p.add_argument("--batch", type=int, default=128)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--device", default="cuda")
    main(p.parse_args())
