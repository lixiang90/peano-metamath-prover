"""Estimate rule and connection utilities exclusively from a previous, verified cohort."""

import argparse
from collections import Counter, defaultdict
from math import log2
from pathlib import Path

from v3.bridges.cases import cohort
from v3.bridges.report import audit, controls
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import records, checksum

DIAGNOSTIC = Path(__file__).parents[1] / "bridges/questions.jsonl"


def features(r, by_name, trace):
    # Generated names are local to one graph. Translate them to source rules.
    head = r["root"]
    yield "final", head
    for op in sorted({by_name[p]["root"] if p in by_name else p for p in r["parents"]}):
        yield "parent", op
        yield "join", head + "/" + op
    # Visit each earlier application type once, including those inside generated lemmas.
    for op in sorted({child for _, child in trace["edges"]}):
        yield "earlier", op


def posterior(total, wins):
    """Empirical Bayes smoothing with one expected success at the mean rate."""
    prior = sum(wins) / len(wins) if wins else 0
    if not prior:
        return {}
    result = defaultdict(dict)
    for (kind, name), (seen, positive) in sorted(total.items()):
        lift = (positive + 1) / (prior * seen + 1)
        result[kind][name] = [round(seen, 5), round(positive, 5), round(log2(lift), 5)]
    return dict(result)


def estimate(folder, plan, exclude, measure_yield=False):
    checks, scores = audit(folder, "expanded", plan)
    controls_meta, alternatives = controls(folder, plan, scores)
    problems = defaultdict(list)
    attempts = Counter()
    viable = Counter()
    inputs = []
    source = read(folder / "manifest.json")
    public = set(source["source"]) | set(source["rules"])
    for arm in plan["arms"]:
        rows, cases = cohort(folder, arm, plan)
        chosen = {q["problem"]: q for q in cases}
        for r in rows:
            chosen.setdefault(r["problem"], r)
        graphs = {}
        for seed in plan["seeds"]:
            d = folder / arm / str(seed)
            if checksum(d / "audit.jsonl") != read(d / "run.json")["audit"]:
                raise ValueError("changed proof traces")
            graphs[seed] = (
                {r["id"]: r for r in records(d / "metrics.jsonl")},
                {r["id"]: r for r in records(d / "audit.jsonl")},
            )
            if measure_yield:
                usage = read(d / "summary.json")["rule_attempts"]
                if (
                    sum(usage.values()) != plan["steps"]
                    or checksum(d / "theorems.jsonl") != read(d / "run.json")["theorems"]
                ):
                    raise ValueError("invalid exposure counts")
                inputs.append(checksum(d / "summary.json"))
                attempts.update({k: v for k, v in usage.items() if k in public})
                for example in records(d / "theorems.jsonl"):
                    k = example["rule"]
                    r = graphs[seed][0][example["label"]]
                    if k in public:
                        if r["problem"] in exclude:
                            attempts[k] -= 1
                        elif r["typed"]:
                            viable[k] += 1
        for uid, r in chosen.items():
            if uid in exclude:
                continue
            full, details = graphs[r["seed"]]
            if uid != details[r["id"]]["problem"]:
                raise ValueError("trace alignment")
            reward = 0
            if "key" in r:
                trial = scores[r["key"]]
                if trial["problem"] != uid:
                    raise ValueError("mismatched problem")
                reward = int(trial["strict"] and not alternatives[r["key"]]["solved"])
            problems[uid].append((reward, list(features(r, full, details[r["id"]]))))
    totals = defaultdict(lambda: [0.0, 0.0])
    wins = []
    for group in problems.values():
        # Give equal total weight to a public question even if several arms rediscover it.
        wins.append(sum(y for y, _ in group) / len(group))
        for y, fs in group:
            for f in fs:
                totals[f][0] += 1 / len(group)
                totals[f][1] += y / len(group)
    if any(not 0 <= viable[k] <= n for k, n in attempts.items()):
        raise ValueError("impossible rule success count")
    result = {
        "library": source["sha256"],
        "problems": len(problems),
        "positive_questions": sum(w > 0 for w in wins),
        "weighted_positives": round(sum(wins), 4),
        "verified_inputs": [checks["trials"], controls_meta["trials"]],
        "tables": posterior(totals, wins),
    }
    if measure_yield:
        result.update(
            exposure_hashes=inputs, exposure={k: [attempts[k], viable[k]] for k in sorted(attempts)}
        )
    return result


def fit(root, dest, measure_yield=False):
    plan = read(root / "plan.json")
    exclude = {r["id"] for r in records(DIAGNOSTIC)}
    data = {
        "seeds": plan["seeds"],
        "plan": checksum(root / "plan.json"),
        "excluded": len(exclude),
        "diagnostic": checksum(DIAGNOSTIC),
        "libraries": {n: estimate(root / n, plan, exclude, measure_yield) for n in plan["families"]},
    }
    save(dest, data)
    for n, r in data["libraries"].items():
        print(
            n,
            r["problems"],
            r["positive_questions"],
            sorted(r["tables"]["final"].items(), key=lambda a: -a[1][2])[:5],
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--exposure", action="store_true")
    args = p.parse_args()
    fit(args.root, args.dest, args.exposure)
