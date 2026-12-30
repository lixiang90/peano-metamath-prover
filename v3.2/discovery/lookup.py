"""Identity-only smoothed empirical rates for the memorization control."""

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np

from .core import Claim
from .records import checksum, guard, read, write
from .surface import undirected


def column(labels, families, fit):
    if labels.ndim != 1 or not labels.shape == families.shape == fit.shape or fit.dtype != np.bool_:
        raise ValueError("unaligned training identities")
    rows = np.flatnonzero(fit & (labels >= 0))
    if not len(rows) or not np.all(np.isfinite(labels[fit])) or np.any(labels[rows] > 1):
        raise ValueError("need observed finite training targets")
    average = float(labels[rows].mean(dtype=np.float64))
    totals = defaultdict(list)
    for i in rows:
        totals[str(families[i])].append(float(labels[i]))
    rates = {k: (sum(vals) + average) / (1 + len(vals)) for k, vals in sorted(totals.items())}
    return dict(mean=average, rates=rates, count=len(rows))


def prepare(data, dest):
    guard(data, dest)
    meta = read(data / "manifest.json")
    f = data / "data.npz"
    targets = ["structural", "cited", "usage"]
    if checksum(f) != meta["data"] or meta["targets"][:3] != targets:
        raise ValueError("unexpected training table")
    with np.load(f, allow_pickle=False) as z:
        fit = ~z["held"]
        ids = z["family"]
        labels = z["y"]
        if any(s < 3500000 or s >= 3600000 or (s // 100) % 5 == 4 for s in z["seed"][fit]):
            raise ValueError("inadmissible training record")
    stats = [column(labels[:, j], ids, fit) for j in range(len(targets))]
    dest.mkdir(parents=True, exist_ok=False)
    file = dest / "averages.json"
    write(file, dict(source=meta["data"], targets=targets, stats=stats))
    write(dest / "model.json", dict(kind="empirical", training=meta["data"], sha=checksum(file)))
    print([(t["count"], len(t["rates"]), t["mean"]) for t in stats])


class Table:
    def __init__(self, path):
        manifest = read(path / "model.json")
        file = path / "averages.json"
        if manifest.get("kind") != "empirical" or checksum(file) != manifest["sha"]:
            raise ValueError("changed empirical lookup")
        data = read(file)
        if data["source"] != manifest["training"] or data["targets"] != [
            "structural",
            "cited",
            "usage",
        ]:
            raise ValueError("wrong empirical rates")
        self.identity = manifest["sha"]
        self.stats = data["stats"]

    def score(self, agenda, seen):
        output = {}
        for r in seen:
            k = undirected(Claim.read(r["q"]))
            output[r["id"]] = [s["rates"].get(k, s["mean"]) for s in self.stats] + [None] * 7
        return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    prepare(a.data, a.dest)
