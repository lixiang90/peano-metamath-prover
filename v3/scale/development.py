"""Regenerate the development comparisons from checked, label-free solver runs."""

import argparse
from collections import Counter
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .certify import approved
from .data import load


def summarize(root, folder, questions):
    plan = read(folder / "plan.json")
    split = plan["split"]
    if split not in (
        "validation",
        "shuffled",
        "composedDev",
        "stressDev",
        "frontierDev",
        "instanceDev",
    ) or plan["public"] != checksum(root / "data" / (split + ".public.jsonl")):
        raise ValueError("wrong panel")
    if split in ("composedDev", "stressDev", "frontierDev", "instanceDev"):
        questions = load(root / "data", split)
    rows = {
        q["id"]: q["results"]
        for family in ("pa", "k2")
        for q in approved(folder / family)
    }
    if set(rows) != {q["id"] for q in questions}:
        raise ValueError("unpaired questions")
    out = {
        "split": split,
        "public": plan["public"],
        "caps": plan["caps"],
        "weights": plan.get("weights"),
        "seconds": plan.get("seconds"),
        "verification": {
            f: read(folder / f / "verified.json")["verification"] for f in ("pa", "k2")
        },
        "methods": {},
    }
    for k in plan["caps"]:
        answer = [(q, rows[q["id"]][k]) for q in questions]
        wins = [(q, v) for q, v in answer if v["won"]]
        out["methods"][k] = {
            "wins": len(wins),
            "by_panel": Counter(q["panel"] for q, v in wins),
            "by_library": Counter(q["family"] for q, v in wins),
            "multiple": sum(len(q["observation"]["premises"]) >= 2 for q, v in wins),
            "verified_depth": Counter(v.get("depth", "legacy") for q, v in wins),
            "shallower": sum(v.get("depth", q["depth"]) < q["depth"] for q, v in wins),
            "with_intermediates": sum(bool(v.get("middle")) for _, v in wins),
            "different_program": (
                sum(v["program"] != q["steps"] for q, v in wins)
                if split != "shuffled" and wins and "program" in wins[0][1]
                else None
            ),
            "expansions": sum(v["expanded"] for q, v in answer),
            "work": sum(v["work"] for q, v in answer),
        }
    return out


def report(root, output, runs, models):
    questions = load(root / "data", "validation")
    snapshots = {}
    for tag in models:
        model = read(root / "models" / tag / "results.json")
        snapshots[tag] = {k: v for k, v in model.items() if k != "trace"}
        snapshots[tag]["at_best"] = model["trace"][model["best"] - 1]
        snapshots[tag]["last"] = model["trace"][-1]
    results = {
        "original": read(root / "data" / "validation.json"),
        "shuffle": read(root / "data" / "shuffled.json"),
        "ordered": sum(
            [int(t[1:]) for t in q["steps"] if t.startswith("@")]
            == list(range(len(q["observation"]["premises"])))
            for q in questions
        ),
        "models": snapshots,
        "runs": {tag: summarize(root, root / "runs" / tag, questions) for tag in runs},
    }
    results["panels"] = {
        split: read(root / "data" / f"{split}.json")
        for split in sorted({run["split"] for run in results["runs"].values()})
    }
    save(output, results)
    for name, run in results["runs"].items():
        for k, v in run["methods"].items():
            print(name, k, v["wins"], dict(v["by_panel"]), v["multiple"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--models", nargs="+", required=True)
    a = p.parse_args()
    report(a.root, a.output, a.runs, a.models)
