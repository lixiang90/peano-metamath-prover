"""Summarize named examples with all failed attempts; no independent score."""

import argparse
from pathlib import Path
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .audit import approved
from .examples import exercises
from .generate import load, public


def report(root, dest, runs):
    info = read(root / "data" / "named.json")
    rows = load(root / "data", "named", visible=True)
    names = info["labels"]
    declared = exercises()
    if rows != [public(declared[k]) for k in names]:
        raise ValueError("different exercises")
    output = {"cases": info, "runs": {}}
    for run in runs:
        folder = root / "runs" / run
        plan = read(folder / "plan.json")
        if (
            plan["split"] != "named"
            or plan["public"] != info["public"]
            or plan["predictions"] != checksum(folder / "predictions.jsonl")
        ):
            raise ValueError("changed task or outcome")
        found = approved(folder)
        summary = {}
        for label, result in zip(names, found, strict=True):
            q = declared[label]
            if q.key() != result["id"]:
                raise ValueError("shifted questions")
            methods = {}
            for k, r in result["results"].items():
                if r.get("proof"):
                    q.replay(r["path"])
                    methods[k] = len(r["path"])
                elif r["path"] is not None:
                    raise ValueError("unverified solution")
            summary[label] = methods
        print(
            run,
            sum(bool(ms) for ms in summary.values()),
            "solved in at least one configuration",
        )
        output["runs"][run] = {
            "plan": plan,
            "verified": read(folder / "verified.json"),
            "lengths": summary,
        }
    save(dest, output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("report", type=Path)
    p.add_argument("runs", nargs="+")
    a = p.parse_args()
    report(a.root, a.report, a.runs)
