"""Test value beyond the learned horizon in completely held-out trajectories."""

import argparse
from pathlib import Path
from collections import Counter
import numpy as np

from .compass import Compass, inference
from .delayed import load_events
from .forecast_report import diagnostics
from .records import checksum, guard, read, write


def run(a):
    guard(a.data, a.model, a.late, a.output)
    manifest = read(a.data / "manifest.json")
    fit = read(a.model / "model.json")
    if not fit["training"] == checksum(a.data / "data.npz") == manifest["data"]:
        raise ValueError("wrong model table")
    with np.load(a.data / "data.npz", allow_pickle=False) as f:
        data = {k: np.array(f[k]) for k in f.files}
    model = Compass(a.model)
    pred = np.concatenate(
        [
            inference(
                model.state,
                data["x"][j : j + 512],
                data["z"][j : j + 512],
                data["mask"][j : j + 512],
            )
            for j in range(0, len(data["x"]), 512)
        ]
    )
    index = {
        (int(s), int(g), n): i
        for i, (s, g, n) in enumerate(
            zip(data["seed"], data["generation"], data["identity"], strict=True)
        )
    }
    data["counts"][:] = -1
    observed = set()
    totals = Counter()
    for p in sorted(a.late.glob("*/report.json")):
        rs = load_events(p.parent)
        s = rs[0]["seed"]
        if s in observed:
            raise ValueError("duplicate observation")
        observed.add(s)
        for g in rs:
            j = g["generation"]
            for row in g["records"]:
                i = index[s, j, row["id"]]
                if not data["held"][i]:
                    raise ValueError("in-sample late evaluation")
                if not row["mature"]:
                    continue
                if len(row["returns"]) != 4:
                    raise ValueError("expected four generations")
                late = row["returns"][2:]
                if not all(t.get("opportunities", 0) for t in late):
                    continue
                counts = Counter()
                for slot in late:
                    counts.update(slot)
                totals.update(counts)
                data["counts"][i, :5] = [
                    counts["cited"],
                    counts["needed"],
                    late[-1].get("needed", 0),
                    counts["kept"],
                    counts["opportunities"],
                ]
    if observed != set(data["seed"][data["held"]]):
        raise ValueError("missing held-out trajectories")
    stats = diagnostics(data, pred)
    write(
        a.output,
        dict(
            windows=[3, 4],
            model=model.identity,
            totals=totals,
            check=checksum(a.late / "summary.json"),
            validation=stats,
        ),
    )
    print(totals)
    for k in ("needed", "cited"):
        table = stats["all"][k]
        print(
            k, table["n"], table["positive"], table["methods"]["short"], table["methods"]["delayed"]
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for x in ("data", "model", "late", "output"):
        p.add_argument(x, type=Path)
    run(p.parse_args())
