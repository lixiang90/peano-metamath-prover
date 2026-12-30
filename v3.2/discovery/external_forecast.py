"""Do scores computed before admission rank utility on independently drawn goals?

For the short arm predictions never affect sampling, proof or admission. The
observed support here still consists exclusively of admitted statements.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from .chronicle import agenda_for
from .compass import Compass, inference, utility
from .context_audit import concordance
from .core import Arena, Claim
from .forecast_report import auc
from .horizon import read_world
from .lookup import Table
from .outside_credit import recipe, validated
from .records import check_time, checksum, guard, load, read, write
from .surface import Surface, undirected
from .time_data import anchor_claim


def reconstruct(root, base, initial, study):
    histories = read(root / (study + "Audit.json"))
    model = Compass(root / "models" / "value")
    table = Table(root / "models" / "memory")
    if histories["models"]["value"] != model.identity or histories["origin"] != checksum(initial):
        raise ValueError("changed model or library")
    original = agenda_for(Arena(base, initial))
    labels = {link[0] for rows in original.anchor.values() for link in rows}
    initial_rules = [original.tools.lib.rules_as_claims[n] for n in sorted(labels)]
    folders = {"main": ("main0", "main1"), "switch": ("switcher",), "shuffle": ("shuffled",)}[study]
    errors = []
    results = []
    for arm in ("short", "value"):
        for seed, h in histories["worlds"][arm].items():
            check_time()
            (p,) = [
                root / f / h["name"]
                for f in folders
                if (root / f / h["name"] / "world.json").exists()
            ]
            info = read_world(p)
            if checksum(p / "world.json") != h["trajectory"]:
                raise ValueError("unknown exposure")
            active = list(initial_rules)
            by_name = {e["name"]: e for e in h["discoveries"]}
            for g in info["rounds"]:
                j = g["generation"]
                pool = list(load(p / f"p{j}.jsonl.gz"))
                if not pool:
                    if g["kept"]:
                        raise ValueError("unseen admissions")
                    continue
                # Give the model only the historical public statement fields.
                public = [dict(q=r["q"], id=r["id"]) for r in pool]
                features = Surface(active, public)
                predictions = inference(model.state, *features.matrix())
                features.reach.cache_clear()
                features.existing.cache_clear()
                stats = table.score(None, public)
                order = {r["id"]: i for i, r in enumerate(public)}
                for i, r in enumerate(pool):
                    if arm == "value":
                        errors.append(
                            float(np.max(np.abs(predictions[i] - np.array(r["prediction"]))))
                        )
                    elif "prediction" in r:
                        raise ValueError("short policy had access to scores")
                for name in g["kept"]:
                    record = by_name[name]
                    claim = Claim.read(record["statement"])
                    identity = claim.identity()
                    i = order[identity]
                    if (
                        claim != Claim.read(pool[i]["q"])
                        or name != "closed." + identity
                        or record["generation"] != j
                    ):
                        raise ValueError("misaligned history")
                    y = predictions[i].tolist()
                    if record["new_formula"] and any(
                        undirected(claim) in t["rates"] for t in table.stats
                    ):
                        raise ValueError("unseen claim with a fitted rate")
                    results.append(
                        dict(
                            arm=arm,
                            seed=int(seed),
                            generation=j,
                            name=name,
                            family=undirected(claim),
                            unseen=record["new_formula"],
                            unlabeled=record["new_label"],
                            words=claim.words(),
                            variables=len(claim.types),
                            steps=record["steps"],
                            scores=dict(
                                value=utility(y, "cited"),
                                immediate=utility(y, "immediate"),
                                withdrawal=utility(y, "needed"),
                                memory=utility(stats[identity], "cited"),
                            ),
                        )
                    )
                    if anchor_claim(claim, original.relations):
                        active.append(claim)
    if not errors or max(errors) > 1e-5:
        raise ValueError(f"historical prediction changed: {max(errors, default=None)}")
    return dict(
        origin=checksum(initial),
        audit=checksum(root / (study + "Audit.json")),
        policy=model.identity,
        memory=table.identity,
        n_checked=len(errors),
        max_abs=max(errors),
        rows=results,
    )


def scoring(rows, key):
    n = len(rows)
    if not n:
        return dict(n=0)
    short = sorted({(r["words"], -r["variables"], r["steps"], r["name"]) for r in rows})
    order = {k: -i for i, k in enumerate(short)}
    values = {m: np.asarray([r["scores"][m] for r in rows]) for m in rows[0]["scores"]}
    values["short"] = np.array(
        [order[r["words"], -r["variables"], r["steps"], r["name"]] for r in rows]
    )
    reward = np.array([r["counts"].get(key, 0) for r in rows])
    seeds = np.asarray([r["seed"] for r in rows])
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        # A paired choice must come from the very same policy and generation.
        groups[r["arm"], r["seed"], r["generation"]].append(i)
    pairs = concordance(values, reward, groups, seeds)
    return dict(
        n=n,
        positive=int((reward > 0).sum()),
        total=int(reward.sum()),
        families=len({r["family"] for r in rows}),
        pairs=pairs,
        auc={m: auc(x, reward > 0) for m, x in values.items()},
    )


def aggregate(pred, jobs, folder, report):
    by_id = {(r["seed"], r["arm"], r["name"]): r for r in pred["rows"]}
    if len(by_id) != len(pred["rows"]):
        raise ValueError("repeated admission")
    totals = defaultdict(lambda: defaultdict(Counter))
    for r in by_id.values():
        r["counts"] = Counter()
    if set(report["reports"]) != {j["name"] for j, _ in jobs}:
        raise ValueError("missing paired replays")
    for job, cases in jobs:
        seed = job["seed"]
        arm = job["arm"]
        p = folder / job["name"]
        if report["reports"][job["name"]] != checksum(p / "summary.json"):
            raise ValueError("changed replay")
        rows = validated(p, job, cases)
        distinct = defaultdict(set)
        for r in rows:
            d = by_id[seed, arm, r["hidden"]]
            failure = not r["steps"]
            scales = [r["mode"], "all"]
            if r["mode"] in ("mixed", "graph"):
                scales.append("outside")
            for k in scales:
                d["counts"][k + "_cited"] += 1
                d["counts"][k + "_needed"] += int(failure)
                totals[arm][k].update(
                    calls=1,
                    failed=int(failure),
                    unseen_calls=int(d["unseen"]),
                    unseen_failed=int(d["unseen"] and failure),
                )
                events = ["citing"]
                if r["exclusive"]:
                    events.append("exclusive")
                if failure:
                    events.append("blocked")
                    if r["exclusive"]:
                        events.append("exclusive_blocked")
                    if d["unseen"]:
                        events.append("unseen_blocked")
                for event in events:
                    distinct[k, event].add(r["target"])
        for (k, event), ids in distinct.items():
            totals[arm][k][event] += len(ids)
    metrics = {}
    for arm in ("short", "value"):
        group = [d for d in by_id.values() if d["arm"] == arm]
        metrics[arm] = {}
        for label, subset in (
            ("all", group),
            ("unseen", [x for x in group if x["unseen"]]),
            ("unlabeled", [x for x in group if x["unlabeled"]]),
        ):
            measures = {}
            for dimension in ("all", "outside", "behavior", "mixed", "graph"):
                for outcome in ("cited", "needed"):
                    name = dimension + "_" + outcome
                    measures[name] = scoring(subset, name)
            metrics[arm][label] = measures
    return dict(totals=totals, metrics=metrics, observations=pred["rows"])


def run(a):
    root = a.root
    name = a.study
    pred = root / (name + "Forecast.json")
    if a.mode == "predict":
        guard(root, a.base, a.initial)
        report = reconstruct(root, a.base, a.initial, name)
        write(pred, report)
        print(name, report["n_checked"], report["max_abs"], len(report["rows"]))
    else:
        guard(root)
        cohort = read(pred)
        ledger = root / (name + "Replay")
        summary = read(ledger / "complete.json")
        if cohort["audit"] != checksum(root / (name + "Audit.json")) or summary[
            "source"
        ] != checksum(root / (name + "Detail.json")):
            raise ValueError("different experiments")
        result = aggregate(cohort, recipe(root, name), ledger, summary)
        result.update(source=checksum(pred), replay=checksum(ledger / "complete.json"))
        write(root / (name + "Utility.json"), result)
        for arm in ("short", "value"):
            print(name, arm, result["totals"][arm]["all"])
            print(result["metrics"][arm]["all"]["all_needed"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="mode", required=True)
    predict = s.add_parser("predict")
    for q in (predict, s.add_parser("compare")):
        q.add_argument("root", type=Path)
        q.add_argument("study", choices=("main", "switch", "shuffle"))
    predict.add_argument("base", type=Path)
    predict.add_argument("initial", type=Path)
    run(p.parse_args())
