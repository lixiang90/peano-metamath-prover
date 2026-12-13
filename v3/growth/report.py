"""Score each arm under the same attempt limit and under common matching-work prefixes."""

import argparse
from collections import Counter, defaultdict
from math import exp, log
from pathlib import Path
from random import Random
from statistics import mean

from v3.bridges.cases import cohort
from v3.bridges.report import audit, controls
from v3.extraction.report import rare, unique, paired
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from .history import collect_panel

DIVERSITY = ("goal", "topology", "kernel", "axiom_set")


def effective(counts):
    mass = sum(counts)
    return round(exp(-sum((v / mass) * log(v / mass) for v in counts if v)), 2) if mass else 0


def independent(rows):
    """Maximum bipartite matching of distinct goals to distinct proof topologies.

    Only used for small, screened pools. Each edge carries a certified sample.
    """
    candidates = defaultdict(list)
    freq = Counter(r["root"] for r in rows)
    for r in sorted(rows, key=lambda r: (not r.get("robust", False), freq[r["root"]], r["problem"])):
        candidates[r["goal"]].append(r)
    chosen = {}

    def augment(goal, seen):
        for row in candidates[goal]:
            tree = row["topology"]
            if tree in seen:
                continue
            seen.add(tree)
            if tree not in chosen or augment(chosen[tree]["goal"], seen):
                chosen[tree] = row
                return True
        return False

    for goal in sorted(candidates, key=lambda g: (len(candidates[g]), g)):
        augment(goal, set())
    return list(chosen.values())


def diversity(rows):
    roots = Counter(r["root"] for r in rows)
    n = len(rows)
    p = [v / n for v in roots.values()]
    return {
        "problems": n,
        **{k: len({r[k] for r in rows}) for k in DIVERSITY},
        "roots": len(roots),
        "top": dict(roots.most_common(4)),
        "effective_roots": effective(roots.values()),
        "effective": {k: effective(Counter(r[k] for r in rows).values()) for k in DIVERSITY},
        "largest_share": round(max(p, default=0), 4),
        "full_joins": sum(r["filled"] for r in rows),
        "forks": sum(r["fork"] for r in rows),
        "mean_premises": round(mean(r["hypotheses"] for r in rows), 3) if n else None,
    }


def high_value(cases, table, automatic):
    return [q for q in cases if table[q["key"]]["strict"] and not automatic[q["key"]]["solved"]]


def budgets(all_runs, seeds):
    return {s: min(runs[s]["stats"]["match_states"] for runs in all_runs.values()) for s in seeds}


def screening_cost(trial, automatic):
    # Count all work needed to classify the task. Double-budget and alternate
    # library diagnostics are independent, and not required to label a sample.
    runs = [
        trial["direct"],
        trial.get("reference"),
        *trial["controls"],
        *automatic.get(trial["key"], {}).get("controls", []),
    ]
    return sum(run["work"] for run in runs if run)


def replay(queue, limit, draws=256):
    """Truncate a random order at the first overrun, without looking ahead."""
    rng = Random(20261213)
    total = Counter()
    for _ in range(draws):
        work = 0
        for cost, high, fresh in rng.sample(queue, len(queue)):
            if work + cost > limit:
                break
            work += cost
            total["cases"] += 1
            total["high"] += high
            total["fresh"] += fresh
        total["work"] += work
    return {
        "limit": limit,
        "draws": draws,
        **{k: round(total[k] / draws, 2) for k in ("work", "cases", "high", "fresh")},
    }


def metrics(rows, cases, expanded, automatic, original, history):
    data = unique(rows)
    high = high_value(cases, expanded, automatic)
    new = [q for q in high if q["problem"] not in history]

    def costlier(q):
        return expanded[q["key"]]["robust"]

    block = {
        "data": diversity(data),
        "candidates": len(cases),
        "direct": sum(expanded[q["key"]]["direct"]["won"] for q in cases),
        "rescues": sum(expanded[q["key"]]["rescue"] for q in cases),
        "non_copy": sum(expanded[q["key"]]["strict"] for q in cases),
        "high": diversity(high),
        "fresh": diversity(new),
        "double": sum(map(costlier, high)),
        "fresh_double": sum(map(costlier, new)),
        "fresh_typed": sum(q["problem"] not in history for q in data),
        "without_automatic_options": sum(not automatic[q["key"]]["available"] for q in high),
    }
    for field, pool in (("high", high), ("fresh", new)):
        block[field]["independent"] = len(independent(pool))
        block[field]["formulas"] = len({q["hint"] for q in pool})
        block[field]["solver_paths"] = len({tuple(expanded[q["key"]]["reference"]["path"]) for q in pool})
    if original:
        block.update(
            original_direct_fail=sum(not original[q["key"]]["direct"]["won"] for q in high),
            original_non_copy=sum(original[q["key"]]["strict"] for q in high),
            original_direct_fail_fresh=sum(not original[q["key"]]["direct"]["won"] for q in new),
        )
    return block, high, new


def compact(rows, cases, expanded, automatic, history):
    high = high_value(cases, expanded, automatic)
    return {
        "data": len(rows),
        **{k: len({q[k] for q in rows}) for k in DIVERSITY},
        "high": len(high),
        "fresh": sum(q["problem"] not in history for q in high),
    }


def panel(folder, plan, history):
    base_info, expanded = audit(folder, "expanded", plan)
    ctrl_info, auto = controls(folder, plan, expanded)
    checks = {"expanded": base_info, "automatic": ctrl_info}
    original = None
    if (folder / "search" / "original").exists():
        checks["original"], original = audit(folder, "original", plan)
        if checks["original"]["questions"] != base_info["questions"]:
            raise ValueError("unpaired original library")
    seeds = plan["seeds"]
    arms = list(plan["arms"])
    runs = {a: {s: read(folder / a / str(s) / "run.json") for s in seeds} for a in arms}
    limits = budgets(runs, seeds)
    tables = {}
    ledger = []
    seen = set()
    pools = {}
    queues = {}
    for arm in arms:
        rows, cases = cohort(folder, arm, plan)
        for q in cases:
            if q["problem"] != expanded[q["key"]]["problem"]:
                raise ValueError("wrong search target")
            seen.add(q["key"])
        for q in rows:
            if not (
                0 <= q["work"] <= runs[arm][q["seed"]]["stats"]["match_states"]
                and 0 < q["attempt"] <= plan["steps"]
            ):
                raise ValueError("incorrect work counters")
        block, high, new = metrics(rows, cases, expanded, auto, original, history)
        data = unique(rows)
        pools[arm] = {"data": data, "high": high, "fresh": new}

        def within(values):
            return [q for q in values if q["work"] <= limits[q["seed"]]]

        # Truncate every seed at the smallest achieved matching budget across arms.
        # The preselected example for a question is never replaced post-search.
        block["matched_work"] = metrics(within(rows), within(cases), expanded, auto, original, history)[0]
        costs = {q["key"]: screening_cost(expanded[q["key"]], auto) for q in cases}
        block["screening_work"] = sum(costs.values())
        hits = {q["key"] for q in high}
        queues[arm] = [
            (costs[q["key"]], q["key"] in hits, q["key"] in hits and q["problem"] not in history)
            for q in within(cases)
        ]
        block["per_seed"] = [
            compact(
                [q for q in data if q["seed"] == s],
                [q for q in cases if q["seed"] == s],
                expanded,
                auto,
                history,
            )
            for s in seeds
        ]
        block["proofs"] = [r["sha256"] for r in runs[arm].values()]
        block["raw"] = sum(r["judgments"] for r in runs[arm].values())
        work = block["match_states"] = sum(r["stats"]["match_states"] for r in runs[arm].values())
        block["high_per_million"] = round(1e6 * len(high) / work, 3) if work else None
        block["generation_seconds"] = round(sum(r["elapsed"] for r in runs[arm].values()), 3)
        block["reordered"] = sum(r["stats"].get("changed_first_parent", 0) for r in runs[arm].values())
        block["automatic_trials"] = sum(len(auto[q["key"]]["controls"]) for q in cases if q["key"] in auto)
        tables[arm] = block
        for q in high:
            k = q["key"]
            ledger.append(
                {
                    "family": folder.name,
                    "arm": arm,
                    **{
                        field: q[field]
                        for field in (
                            "seed",
                            "id",
                            "attempt",
                            "work",
                            "problem",
                            "goal",
                            "key",
                            "observation",
                            "hint",
                            "parents",
                            "root",
                            "topology",
                            "kernel",
                            "axiom_set",
                            "fork",
                            "filled",
                        )
                    },
                    "fresh": q["problem"] not in history,
                    "automatic_options": auto[k]["available"],
                    "proof": expanded[k]["reference"],
                    "robust": expanded[k]["robust"],
                    "original_direct": original[k]["direct"]["won"] if original else None,
                    "original_non_copy": original[k]["strict"] if original else None,
                }
            )
    if seen != expanded.keys():
        raise ValueError("unexpected trial universe")
    limit = min(sum(t[0] for t in queue) for queue in queues.values())
    for arm, block in tables.items():
        block["matched_screening"] = replay(queues[arm], limit)
        for field, cap in (("data", 500), ("high", 50), ("fresh", 50)):
            n = min(cap, *(len(v[field]) for v in pools.values()))
            block[field]["draw"] = n
            block[field]["equal_size"] = {k: rare(pools[arm][field], k, n) for k in DIVERSITY}
        for cmp in ("balanced", "efficient"):
            if cmp in tables and cmp != arm:
                block["vs_" + cmp] = paired(block["per_seed"], tables[cmp]["per_seed"])
    return {"work_limits": limits, "checks": checks, "arms": tables}, ledger


def report(root, history):
    settings = read(root / "plan.json")
    credit = read(root / "credit.json")
    if settings["credit"] != checksum(root / "credit.json") or set(settings["seeds"]) & set(credit["seeds"]):
        raise ValueError("invalid frozen feedback model or overlapping seeds")
    result = {
        "plan": settings,
        "excluded_count": len(history),
        "attempts": settings["steps"] * len(settings["seeds"]),
        "libraries": {},
    }
    ledger = []
    for name in settings["families"]:
        if credit["libraries"][name]["library"] != checksum(root / name / "rules.mm"):
            raise ValueError("different library")
        result["libraries"][name], rows = panel(root / name, settings, history)
        ledger.extend(rows)
    return result, ledger


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("history", "pilot", "holdout", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--repeat", type=Path)
    a = p.parse_args()
    folders = {"pilot": a.pilot, "holdout": a.holdout}
    if a.repeat:
        folders["repeat"] = a.repeat
    prior = set(read(a.history)["problems"])
    stats = {}
    events = []
    used = set()
    for phase, folder in folders.items():
        seeds = read(folder / "plan.json")["seeds"]
        if used.intersection(seeds):
            raise ValueError("overlapping evaluation seeds")
        used.update(seeds)
        stats[phase], rows = report(folder, prior)
        events.extend(dict(r, phase=phase) for r in rows)
        prior.update(collect_panel(folder))
    a.out.mkdir(exist_ok=True, parents=True)
    save(a.out / "results.json", stats)
    write(a.out / "evidence.jsonl", events)
    print(len(events), "high-value memberships")


if __name__ == "__main__":
    main()
