"""Inventory completed local GPU fits by checked checkpoint, not by filename count.

Times are durations reported by individual fits. They can overlap on one
GPU. Fitting the frequency table, packaging an ensemble, evaluation, aborted
runs and CPU smoke tests are intentionally excluded.
"""

import argparse
from collections import Counter
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum


def checked(file):
    status = read(file)
    if "NVIDIA" not in status.get("device", ""):
        return
    trace = status.get("trace")
    steps = status.get("steps", status.get("updates"))
    if not steps or status["seconds"] <= 0:
        raise ValueError(f"incomplete fit {file}")
    if trace:
        tail = trace[-1]
        if tail.get("step", tail.get("steps")) != steps:
            raise ValueError("partial training log")
    elif not status.get("arm") or not status.get("train"):
        raise ValueError("missing final metrics")
    weights = status["weights"]
    if isinstance(weights, str):
        weights = {"last": weights}
    if not weights.get("last") or any(
        checksum(file.parent / (k + ".pt")) != v for k, v in weights.items()
    ):
        raise ValueError(f"changed weights {file}")
    fields = (
        "seed",
        "device",
        "torch",
        "params",
        "batch",
        "lr",
        "seconds",
        "initial",
        "peak_allocated_mib",
        "data",
        "arm",
    )
    row = {k: status[k] for k in fields if k in status}
    row.update(updates=steps, weights=weights, results=checksum(file))
    return row


def inventory(root):
    output = {}
    hashes = set()
    for key, folder in (("scale", root), ("rewrites", root / "ring")):
        runs = {}
        for f in sorted((folder / "models").glob("*/results.json")):
            row = checked(f)
            if row is None:
                continue
            if row["weights"]["last"] in hashes:
                raise ValueError("duplicate trained snapshot")
            hashes.add(row["weights"]["last"])
            runs[f.parent.name] = row
        output[key] = dict(
            fits=len(runs),
            updates=sum(r["updates"] for r in runs.values()),
            devices=Counter(r["device"] for r in runs.values()),
            runs=runs,
        )
    return dict(
        fits=sum(r["fits"] for r in output.values()),
        updates=sum(r["updates"] for r in output.values()),
        tasks=output,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    a = parser.parse_args()
    report = inventory(a.root)
    for name, t in report["tasks"].items():
        print(name, t["fits"], t["updates"], dict(t["devices"]))
    print("total", report["fits"], report["updates"])
    save(a.out, report)
