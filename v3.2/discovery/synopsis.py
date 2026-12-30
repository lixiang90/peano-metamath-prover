"""Build the compact, reproducible tables referenced by the research note."""

import argparse
from pathlib import Path

from .records import checksum, guard, read, write


def figures(row):
    keys = (
        "n",
        "reference",
        "won",
        "gain",
        "loss",
        "net",
        "delta",
        "better",
        "tied",
        "worse",
        "ci",
        "sign_flip",
        "over_initial",
        "below_initial",
        "new_use",
    )
    if (
        row["won"] - row["reference"] != row["gain"] - row["loss"]
        or row["net"] != row["gain"] - row["loss"]
    ):
        raise ValueError("inconsistent matched counts")
    return {k: row[k] for k in keys if k in row}


def artifact(root, study):
    scores = root / (study + "Scores")
    analysis = read(scores / "analysis.json")
    detail = read(root / (study + "Detail.json"))
    hist = read(root / (study + "Audit.json"))
    if (
        analysis["sources"] != checksum(scores / "complete.json")
        or detail["source"] != analysis["sources"]
        or detail["audit"] != checksum(root / (study + "Audit.json"))
    ):
        raise ValueError("changed receipt")
    (stage,) = analysis["comparisons"].values()
    balances = {
        k: {arm: figures(v) for arm, v in series.items()}
        for k, series in stage.items()
        if "+" not in k or k == "all+direct"
    }
    arms = hist["totals"]
    diagnostics = {}
    for arm, q in arms.items():
        diagnostics[arm] = {
            k: q[k]
            for k in (
                "draws",
                "committed",
                "search",
                "screen",
                "finished",
                "structural",
                "added",
                "fresh_proofs",
                "direct_reuse",
                "outside_fit_pool",
                "outside_fit_labels",
                "cpu_without_checks",
                "verify_seconds",
            )
        }
        diagnostics[arm].update(
            families=hist["diversity"][arm]["families"]["unique"],
            cpu_test=detail["evaluation_cost"][arm]["solve_cpu"],
        )
    if study == "main":
        for arm, v in diagnostics.items():
            multiplier = 1.5 if arm == "wide" else 1
            if (
                v["draws"] != 640000
                or v["committed"] != 2304 * multiplier
                or v["search"] > 12000 * 64 * multiplier
                or v["screen"] > 600 * 64 * multiplier
            ):
                raise ValueError("outside agreed exploration budget")
    result = dict(
        panel=analysis["panel"],
        analysis=checksum(scores / "analysis.json"),
        seeds=hist["seeds"],
        cost=diagnostics,
        observed=balances,
        scope=detail["scope"],
        contrasts={
            k: {mechanism: figures(z) for mechanism, z in rows.items()}
            for k, rows in detail["contrasts"].items()
        },
        usage={k: detail["usage"][k] for k in ("short", "value")},
        exclusive=detail["exclusive"],
    )
    if study in ("main", "switch"):
        path = root / ("cuts" if study == "main" else "switchCuts")
        data = read(path / "analysis.json")
        if read(path / "plan.json")["source"] != checksum(scores / "plan.json"):
            raise ValueError("different truncation schedule")
        result["cuts"] = {
            m: dict(costs=v["costs"], results={k: figures(y) for k, y in v["comparisons"].items()})
            for m, v in data.items()
        }
        end = root / ("time" + study.title())
        row = read(end / "analysis.json")
        if (
            row["source"] != checksum(scores / "complete.json")
            or row["earlier"] != checksum(path / "complete.json")
            or row["proofs"] != checksum(end / "complete.json")
        ):
            raise ValueError("unlinked duration control")
        result["cuts"]["elapsed"] = dict(
            costs=row["costs"], results={k: figures(y) for k, y in row["comparisons"].items()}
        )
    return result


def feedback(root, study):
    forecast = read(root / (study + "Utility.json"))
    if forecast["source"] != checksum(root / (study + "Forecast.json")) or forecast[
        "replay"
    ] != checksum(root / (study + "Replay") / "complete.json"):
        raise ValueError("different held-out credits")
    out = {}
    for arm, v in forecast["metrics"].items():
        estimates = {
            portion: {
                k: z for k, z in g.items() if k in ("all_needed", "outside_needed", "all_cited")
            }
            for portion, g in v.items()
        }
        out[arm] = dict(events=forecast["totals"][arm], ranking=estimates)
    return out


def novelty(root):
    prune = read(root / "prunedNovelty.json")
    if prune["source"] != checksum(root / "novelty.json"):
        raise ValueError("different novelty table")
    raw = read(root / "novelty.json")
    priorities = {}
    for study, v in raw["studies"].items():
        if v["audit"] != checksum(root / (study + "Audit.json")):
            raise ValueError("changed audit")
        totals = {}
        for arm, r in v["arms"].items():
            score = r["summary"]
            summary = prune["results"][study][arm]["summary"]
            if sum(x["admitted"] for x in summary.values()) != score.get("new", {}).get(
                "admitted", 0
            ):
                raise ValueError("missing contraction case")
            totals[arm] = dict(identified=score, remaining=summary)
        priorities[study] = dict(has_returns=bool(v["credit"]), arms=totals)
    return priorities


def synopsis(root):
    panel = {k: artifact(root, k) for k in ("main", "orig", "switch", "shuffle")}
    memory = read(root / "memoryScores" / "analysis.json")
    if memory["primary"] != checksum(root / "mainScores" / "complete.json") or memory[
        "supplement"
    ] != checksum(root / "memoryScores" / "complete.json"):
        raise ValueError("different historical-rate control")
    table = {
        name: {mode: figures(v) for mode, v in rows.items()}
        for name, rows in memory["contrasts"].items()
    }
    extra_memory = {}
    for study in ("switch", "shuffle"):
        directory = root / (study + "MemoryScores")
        more = read(directory / "analysis.json")
        if (
            more["primary"] != checksum(root / (study + "Scores") / "complete.json")
            or more["supplement"] != checksum(directory / "complete.json")
            or more["rates"] != memory["rates"]
            or more["panel"] != panel[study]["panel"]
        ):
            raise ValueError("unlinked cross-generator historical control")
        extra_memory[study] = dict(
            dropped=more["dropped"],
            comparisons={
                name: {mode: figures(v) for mode, v in rows.items()}
                for name, rows in more["contrasts"].items()
            },
        )
    original = read(root / "postAudit.json")
    if original["audit"] != checksum(root / "mainAudit.json"):
        raise ValueError("changed on-policy replays")
    observed = read(root / "erased.json")
    fresh = {}
    for name, r in observed.items():
        if r["analysis"] != panel[name]["analysis"]:
            raise ValueError("different erasure filter")
        fresh[name] = {mode: figures(v) for mode, v in r["comparisons"].items()}
    graph = read(root / "graphTrace.json")
    if graph["source"] != memory["primary"]:
        raise ValueError("different graph base")
    replays = {k: feedback(root, k) for k in ("main", "switch", "shuffle")}
    exposure = {
        k: {m: g["groups"] for m, g in read(root / (k + "Exposure.json")).items()}
        for k in ("tail", "switch", "shuffle")
    }
    return dict(
        studies=panel,
        memory=dict(dropped=memory["dropped"], comparisons=table),
        extra_memory=extra_memory,
        withdrawals=original["totals"],
        first_round=original["first_round"],
        exposure=exposure,
        novelty=novelty(root),
        sort_blind=fresh,
        attribution=replays,
        graphs=graph["summary"],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    guard(a.root, a.output)
    data = synopsis(a.root)
    if a.check:
        if read(a.output) != data:
            raise ValueError("published summary changed")
    else:
        write(a.output, data)
    for k, t in data["studies"].items():
        print(
            k,
            {
                g: (v["value"]["reference"], v["value"]["won"], v["value"]["n"])
                for g, v in t["observed"].items()
            },
        )
