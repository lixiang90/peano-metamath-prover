"""Problem hashes reserved for measuring novelty. This file is never read by a sampler."""

import argparse
from pathlib import Path
from v3.generic.study import save
from v3.generic.transfer import read
from v3.pipeline.freeze import history
from v3.reuse.assets import records

PREVIOUS = (
    "v3-extract-dec12",
    "v3-extract-confirm",
    "v3-bridges-discovery",
    "v3-bridges-index",
    "v3-bridges-confirm",
    "v3-bridges-repeat-checked",
)


def collect(root, dest):
    prior = history({"exclude_pilot": True})
    for f in (
        "v3/rounds/results/ledger.jsonl",
        "v3/pipeline/pilot/review.jsonl",
        "v3/rounds/results/train.jsonl",
        "v3/rounds/results/warmup.jsonl",
        "v3/bridges/questions.jsonl",
    ):
        for r in records(Path(f)):
            prior.add(r["id"] if "id" in r else r["metadata"]["id"])
    sizes = {"previous_and_diagnostics": len(prior)}
    for name in PREVIOUS:
        folder = root / name
        plan = read(folder / "plan.json")
        if "families" in plan:
            files = [
                folder / n / a / str(s) / "metrics.jsonl"
                for n in plan["families"]
                for a in plan["arms"]
                for s in plan["seeds"]
            ]
        else:
            files = [
                folder / "metrics" / f"{n}-{a}-{s}.jsonl"
                for n, arms in plan["arms"].items()
                for a in arms
                for s in plan["seeds"]
            ]
        for f in files:
            prior.update(x["problem"] for x in records(f))
        sizes[name] = len(prior)
    save(dest, {"cumulative": sizes, "problems": sorted(prior)})
    print(sizes)


def collect_panel(root):
    plan = read(root / "plan.json")
    return {
        r["problem"]
        for name in plan["families"]
        for arm in plan["arms"]
        for s in plan["seeds"]
        for r in records(root / name / arm / str(s) / "metrics.jsonl")
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    collect(args.root, args.dest)
