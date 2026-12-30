"""Compact policy-by-seed observations for inspecting the main comparison.

Keep exact gains, losses, dependency indices and references per solved goal.
Layer-specific scores are summaries of the same registered run, not predictions.
"""

import argparse
from collections import Counter
import json
from pathlib import Path

from .balance import evaluate
from .records import checksum, read
from .value_story import display, short


def paired_row(result):
    return [result[k] for k in ("n", "reference", "won", "gain", "loss")]


def compact_scores(metrics, seeds):
    rows = {}
    for mechanism in ("behavior", "outside", "mixed", "graph", "all"):
        arms = {}
        for name, item in metrics[mechanism].items():
            if name == "initial":
                continue
            xs = [
                paired_row(item["by_seed"][str(s)]) if str(s) in item["by_seed"] else [0] * 5
                for s in seeds
            ]
            if [sum(t) for t in zip(*xs, strict=True)] != paired_row(item):
                raise ValueError("seed totals changed")
            arms[name] = [paired_row(item), *xs, [round(100 * x, 2) for x in item["ci"]]]
        rows[mechanism] = arms
    return rows


def rules(discovered, rows, post):
    names = {r["name"]: j for j, r in enumerate(discovered)}
    counts = {k: Counter() for k in names}
    for r in rows:
        for n in set(r["steps"]) & names.keys():
            counts[n][r["mechanism"]] += 1
    result = []
    for j, r in enumerate(discovered):
        n = r["name"]
        ancestors = [names[p] for p in r["parents"]]
        if any(k >= j for k in ancestors):
            raise ValueError("future parent")
        result.append(
            [
                r["generation"],
                short(n),
                display(r["statement"]),
                ancestors,
                r["citations"],
                post.get(n),
                *[counts[n][k] for k in ("behavior", "mixed", "graph")],
            ]
        )
    return result


def run(root, out):
    history = read(root / "mainAudit.json")
    post = read(root / "postAudit.json")
    path = root / "mainScores"
    results = read(path / "analysis.json")
    plan, values, _ = evaluate(path)
    if (
        post["audit"] != checksum(root / "mainAudit.json")
        or results["panel"] != plan["panel"]
        or results["sources"] != checksum(path / "complete.json")
    ):
        raise ValueError("mixed studies")
    seeds = history["seeds"]
    scores = compact_scores(results["comparisons"]["g4"], seeds)
    details = {}
    for j, s in enumerate(seeds):
        by_arm = {m: t for (seed, g, m), t in values.items() if seed == s and g == 4}
        direct = {i for batch in by_arm.values() for i, r in batch.items() if r["direct"]}
        local = {}
        for arm, batch in by_arm.items():
            h = history["worlds"][arm][str(s)]
            later = post["worlds"].get(arm, {}).get(str(s), {}).get("records", [])
            critical = {r["name"]: r["critical"] for r in later}
            good = [r for i, r in batch.items() if i not in direct and r["steps"]]
            if scores["all"][arm][j + 1][2] != len(good):
                raise ValueError("not the scored denominator")
            local[arm] = rules(h["discoveries"], good, critical)
        details[s] = local
    data = dict(seeds=seeds, scores=scores, rules=details)
    out.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace(
            "<", "\\u003c"
        ),
        encoding="utf8",
        newline="\n",
    )
    print("paired observations", len(seeds), out.stat().st_size, "bytes")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    run(a.root, a.out)
