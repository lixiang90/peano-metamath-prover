"""Paired generation experiment with frozen, probe-only proof search feedback."""

import argparse
from collections import Counter
from hashlib import sha256
from math import tanh
from pathlib import Path
from statistics import median

from metamath_generator.generic import GenericConfig
from metamath_generator.token_mm import TokenDatabase
from v3.generic.joins import JoinGenerator
from v3.generic.study import check, inspect, save
from v3.generic.transfer import read
from .assets import SOURCE, checksum
from .credit import forecast


SEEDS = (659, 733, 877, 941, 1009)
MODES = ("ordinary", "guided")


class Guided(JoinGenerator):
    def __init__(self, db, cfg, weights):
        super().__init__(db, cfg)
        self.weights = weights
        nonzero = [abs(v) for v in weights.values() if v]
        self.scale = max(.001, median(nonzero)) if nonzero else 1.

    def feedback_bonus(self, features):
        return .8*tanh(forecast(features, self.weights)/self.scale)

    def _producers(self, rule, index, n, prefer_closed=False):
        items = super()._producers(rule, index, n, prefer_closed)
        # Preserve the sampled set and the original order in half the calls.
        if not self.weights or len(items) < 2 or self.stats["parent_attempts"] % 2 == 0:
            return items
        root = self.roots[rule.label]
        def priority(pair):
            i, item = pair
            score = self.weights.get("edge/"+root+"/"+self.roots[item.label], 0.)
            return i - n*.7*tanh(score/self.scale)
        return [p for _, p in sorted(enumerate(items), key=priority)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    args = parser.parse_args()
    report = read(args.probe/"fit.json")
    if (report["verification"]["status"] != "passed"
            or report["verification"]["sha256"] != checksum(args.probe/"proofs.mm")):
        raise ValueError("unverified calibration")
    args.out.mkdir(parents=True, exist_ok=False)
    db = TokenDatabase.from_file(SOURCE)
    if sha256(" ".join(db.source_tokens).encode()).hexdigest() != report["source_hash"]:
        raise ValueError("source differs from the calibrated database")
    for seed in SEEDS:
        for mode in MODES:
            dest = args.out/mode/str(seed)
            dest.mkdir(parents=True)
            weights = report["weights"] if mode == "guided" else {}
            g = Guided(db, GenericConfig(seed=seed), weights)
            g.generate(500)
            rows, fragments = inspect(g, "|-", dest)
            verified = check(dest, g, "|-", fragments, args.metamath)
            stats = {"seed": seed, "mode": mode, "source_hash": report["source_hash"], "attempts": 500,
                     "probe_hash": checksum(args.probe/"fit.json"), "scale": g.scale,
                     "judgments": len(rows), "cuts": len(fragments), **verified,
                     "roots": dict(Counter(r["root"] for r in rows if r["direct"] == "excluded"))}
            save(dest/"run.json", stats)
            print(seed, mode, len(rows), len(fragments), flush=True)


if __name__ == "__main__":
    main()
