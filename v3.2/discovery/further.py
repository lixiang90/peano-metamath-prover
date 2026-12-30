"""Auxiliary label-duration ablation with the same inputs and optimizer.

The first two observed generations stay supervised for every eligible action.
For fully observed four-generation windows give equal weight to the two pairs.
The fitted encoder never sees inputs or outcomes from a held world.
"""

import argparse
from pathlib import Path

import numpy as np

from .delayed import load_events
from .records import checksum, guard, read, write
from .time_data import returns


def run(a):
    guard(a.data, a.future, a.out)
    source = a.data / "data.npz"
    meta = read(a.data / "manifest.json")
    if checksum(source) != meta["data"]:
        raise ValueError("unknown training features")
    with np.load(source, allow_pickle=False) as f:
        data = {k: np.array(f[k]) for k in f.files}
    index = {
        (int(s), int(g), n): i
        for i, (s, g, n) in enumerate(
            zip(data["seed"], data["generation"], data["identity"], strict=True)
        )
    }
    held = data["held"]
    fit = set(data["seed"][~held])
    seen = set()
    count = 0
    late = 0
    for p in sorted(a.future.glob("*/report.json")):
        rounds = load_events(p.parent)
        s = rounds[0]["seed"]
        if s not in fit or s in seen:
            raise ValueError("unexpected future replay")
        seen.add(s)
        for g in rounds:
            for r in g["records"]:
                i = index.get((s, g["generation"], r["id"]))
                if i is None or not r["mature"]:
                    continue
                if held[i] or len(r["returns"]) != 4:
                    raise ValueError("invalid label extension")
                before, _ = returns(dict(r, returns=r["returns"][:2]), None)
                after, counts = returns(dict(r, returns=r["returns"][2:]), None)
                if not np.allclose(data["y"][i, 1:7], before[1:7]):
                    raise ValueError("old observations changed")
                if min(before[1:7]) < 0 or min(after[1:7]) < 0:
                    continue
                data["y"][i, 1:7] = (data["y"][i, 1:7] + np.array(after[1:7])) / 2
                count += 1
                late += int(counts[1] > 0)
    if seen != fit or not count:
        raise ValueError("missing fit worlds")
    a.out.mkdir(exist_ok=False, parents=True)
    dest = a.out / "data.npz"
    np.savez_compressed(dest, **data)
    meta.update(
        parent=meta["data"],
        data=checksum(dest),
        future=checksum(a.future / "summary.json"),
        extended=count,
        positive_late=late,
    )
    meta["stats"]["fit"]["positives"] = (data["y"][~held] > 0).sum(0).tolist()
    write(a.out / "manifest.json", meta)
    print("extended", count, "late positive", late)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("data", "future", "out"):
        p.add_argument(k, type=Path)
    run(p.parse_args())
