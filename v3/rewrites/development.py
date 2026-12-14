"""Build development-only reports from sealed predictions and verifier records."""

import argparse
from collections import Counter
from pathlib import Path
from statistics import mean

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .audit import approved
from .generate import load


def summarize(items, answers, k):
    rows = [r["results"][k] for r in answers]
    success = [j for j, r in enumerate(rows) if "proof" in r]
    if any((r["path"] is not None) != ("proof" in r) for r in rows):
        raise ValueError("unverified claimed solution")
    paths = [len(rows[j]["path"]) for j in success]
    return {
        "wins": len(success),
        "n": len(rows),
        "cells": Counter(items[j]["kind"] + "/" + items[j]["panel"] for j in success),
        "expanded": sum(r["expanded"] for r in rows),
        "edges": sum(r["edges"] for r in rows),
        "mean_length": round(mean(paths), 3) if paths else None,
        "longest": max(paths, default=0),
        "shorter": sum(len(rows[j]["path"]) < len(items[j]["path"]) for j in success),
        "different": sum(rows[j]["path"] != items[j]["path"] for j in success),
    }


def report(root, out, runs, models, split="dev"):
    items = load(root / "data", split)
    manifest = read(root / "data" / (split + ".json"))
    if manifest["split"] != "dev":
        raise ValueError("expected a development panel")
    runs_info = {}
    weights = {}
    for name in runs:
        base = root / "runs" / name
        plan = read(base / "plan.json")
        if (
            plan["split"] != split
            or plan["public"] != manifest["public"]
            or plan["predictions"] != checksum(base / "predictions.jsonl")
        ):
            raise ValueError("unexpected input")
        rows = approved(base)
        if [x["id"] for x in items] != [x["id"] for x in rows]:
            raise ValueError("different questions")
        results = {k: summarize(items, rows, k) for k in plan["methods"]}
        runs_info[name] = {
            "plan": plan,
            "verification": read(base / "verified.json"),
            "results": results,
        }
        print(name, {k: v["wins"] for k, v in results.items()})
    for name in models:
        base = root / "models" / name
        info = read(base / "results.json")
        if checksum(base / "best.pt") != info["weights"]["best"]:
            raise ValueError("wrong weights")
        info["best_validation"] = next(
            t for t in info["trace"] if t["step"] == info["best"]
        )
        info["last"] = info.pop("trace")[-1]
        weights[name] = info
    save(out, {"panel": manifest, "models": weights, "runs": runs_info})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--runs", nargs="+", required=True)
    p.add_argument("--models", nargs="*", default=[])
    p.add_argument("--split", default="dev", choices=["dev", "flatDev", "distantDev"])
    a = p.parse_args()
    report(a.root, a.out, a.runs, a.models, a.split)
