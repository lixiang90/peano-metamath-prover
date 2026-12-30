"""Supplementary comparison with a formula-history table on a common subset."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from .balance import evaluate, paired
from .contest import load_panel
from .core import Claim
from .panels import exposure, folders
from .records import checksum, read, write
from .surface import undirected


def method(study):
    return "memory" if study == "main" else study + "Memory"


def analyze(root, study="main"):
    name = method(study)
    main = root / (study + "Scores")
    lookup = root / (name + "Scores")
    panel, tasks = load_panel(root / ("testPanel" if study == "main" else study + "Panel"))
    prior, _ = exposure(folders([root / name]))
    excluded = {r["id"] for r in tasks if undirected(Claim.read(r["q"])) in prior}
    primary, values, jobs = evaluate(main)
    supplement, additional, extra = evaluate(lookup)
    if (
        not primary["panel"] == supplement["panel"] == panel["panel"]
        or not primary["paired"]
        or not supplement["paired"]
    ):
        raise ValueError("paired cohorts differ")
    seeds = sorted({s for s, j, arm in jobs if arm == "short"})
    if sorted(additional) != [(s, 4, "memory") for s in seeds]:
        raise ValueError("changed or incomplete exposure set")
    base = read(root / (study + "Audit.json"))
    memo = read(root / (name + "Audit.json"))
    identity = checksum(root / "models" / "memory" / "averages.json")
    if memo["models"]["memory"] != identity:
        raise ValueError("wrong rates")
    dropped = Counter()
    stats = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    for s in seeds:
        group = {m: v for (seed, j, m), v in values.items() if seed == s and j == 4}
        group["memory"] = additional[s, 4, "memory"]
        if (
            base["worlds"]["short"][str(s)]["first_pool"]
            != memo["worlds"]["memory"][str(s)]["first_pool"]
        ):
            raise ValueError("changed common candidate pool")
        if extra[s, 4, "memory"]["groups"] != jobs[s, 4, "value"]["groups"] or any(
            set(v) != set(group["memory"]) for v in group.values()
        ):
            raise ValueError("different assignment")
        for k, r in group["memory"].items():
            if any(t[k]["direct"] for name, t in group.items() if name != "memory"):
                dropped["already_direct"] += 1
                continue
            if k in excluded:
                dropped["table_exposed"] += 1
                continue
            if r["direct"]:
                dropped["table_direct"] += 1
                continue
            keys = ["all", r["mechanism"]]
            if r["mechanism"] in {"mixed", "graph"}:
                keys.append("outside")
            for a, b in (("value", "memory"), ("memory", "short"), ("value", "short")):
                ok = bool(group[a][k]["steps"])
                ref = bool(group[b][k]["steps"])
                for t in keys:
                    stats[f"{a}_vs_{b}"][t][s].update(
                        n=1,
                        won=int(ok),
                        reference=int(ref),
                        gain=int(ok and not ref),
                        loss=int(ref and not ok),
                    )
    contrasts = {k: {m: paired(seeds) for m, seeds in v.items()} for k, v in stats.items()}
    if contrasts["value_vs_memory"]["all"]["n"] + sum(dropped.values()) != len(tasks):
        raise ValueError("missing comparison")
    return dict(
        primary=checksum(main / "complete.json"),
        supplement=checksum(lookup / "complete.json"),
        panel=panel["panel"],
        rates=identity,
        prior=len(prior),
        dropped=dropped,
        contrasts=contrasts,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--study", choices=("main", "switch", "shuffle"), default="main")
    a = p.parse_args()
    report = analyze(a.root, a.study)
    write(a.root / (method(a.study) + "Scores") / "analysis.json", report)
    print("dropped", report["dropped"])
    for name, rows in report["contrasts"].items():
        print(
            name,
            {
                group: (z["n"], z["won"], z["reference"], z["gain"], z["loss"])
                for group, z in rows.items()
            },
        )
