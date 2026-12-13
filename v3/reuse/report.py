"""Paired results on fixed common tasks, including costs and losses from added lemmas."""

import argparse
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
from statistics import mean, median

from v3.generic.study import MODES, save
from v3.generic.transfer import bank, read
from .assets import HOLD, NAME, OLD, ROOT, SEEDS, checksum, records, write


def work(row):
    return row["checks"]+row["instances"]


def paired(a, b):
    """Positive differences favor b. A common win is measured on exactly the same problems."""
    if set(a) != set(b):
        raise ValueError("different test problems")
    gains = [q for q in b if b[q]["won"] and not a[q]["won"]]
    losses = [q for q in b if a[q]["won"] and not b[q]["won"]]
    common = [q for q in b if a[q]["won"] and b[q]["won"]]
    direct = [q for q in gains if b[q]["steps"] == 1 and b[q]["used"]]
    below = [q for q in gains if any(x.startswith("rl-") for x in b[q]["path"][1:])]
    n = len(gains)+len(losses)
    prob = min(1., 2*sum(comb(n, j) for j in range(1+min(len(gains), len(losses))))/(2**n))
    def costs(data):
        if not common:
            return {}
        return {"mean_expanded": round(mean(data[q]["expanded"] for q in common), 2),
                "mean_work": round(mean(work(data[q]) for q in common), 1),
                "mean_ms": round(mean(data[q]["us"] for q in common)/1000, 3),
                "median_ms": round(median(data[q]["us"] for q in common)/1000, 3),
                "mean_proof_actions": round(mean(data[q]["steps"] for q in common), 2)}
    return {"gains": len(gains), "losses": len(losses), "common": len(common),
            "net_pp": round(100*(len(gains)-len(losses))/len(b), 2), "paired_sign_p": float(f"{prob:.5g}"),
            "gains_with_one_lemma_step": len(direct),
            "gains_with_multistep_lemma_path": sum(bool(b[q]["used"]) and b[q]["steps"] > 1 for q in gains),
            "gains_using_lemma_below_root": len(below),
            "gains_without_lemma_on_path": sum(not b[q]["used"] for q in gains),
            "lemma_use_on_gains": dict(Counter(n for q in gains for n in sorted(set(b[q]["used"])))),
            "common_before": costs(a), "common_after": costs(b),
            "less_work_on_common": sum(work(b[q]) < work(a[q]) for q in common),
            "more_work_on_common": sum(work(b[q]) > work(a[q]) for q in common)}


def aggregate(rows, seeds, cap, limit):
    wins = [r for r in rows.values() if r["won"]]
    return {"cases": len(rows), "wins": len(wins), "pct": round(100*len(wins)/len(rows), 2),
            "by_seed": {s: sum(r["won"] and seeds[k] == s for k, r in rows.items()) for s in sorted(set(seeds.values()))},
            "work_limit": sum(r["limited"] for r in rows.values()),
            "mean_expanded": round(mean(r["expanded"] for r in rows.values()), 2),
            "mean_work": round(mean(work(r) for r in rows.values()), 1),
            "mean_candidates": round(mean(r["candidates"] for r in rows.values()), 2),
            "mean_ms": round(mean(r["us"] for r in rows.values())/1000, 3),
            "median_ms": round(median(r["us"] for r in rows.values())/1000, 3),
            "charged_expanded": round(mean(r["expanded"] if r["won"] else cap for r in rows.values()), 2),
            "charged_work": round(mean(work(r) if r["won"] else limit for r in rows.values()), 1),
            "smaller_caps": {f"{steps}/{checks}": sum(r["expanded"] <= steps and work(r) <= checks for r in wins)
                             for steps, checks in ((8, 4000), (16, 8000))},
            "both_passes_within_ms": {ms: sum(max(r["times"]) <= ms*1000 for r in wins) for ms in (10, 25, 50)},
            "lemma_wins": sum(bool(r["used"]) for r in wins),
            "below_root_wins": sum(any(t.startswith("rl-") for t in r["path"][1:]) for r in wins),
            "distinct_lemmas_used": len({l for r in wins for l in r["used"]})}


def breakdown(meta, fit, groups):
    """Post-hoc diagnostics only. Do not give the searcher reference proofs."""
    known = {r["shape"] for seed in SEEDS for r in records(OLD/"compare"/str(seed)/"audit.jsonl")
             if r["direct"] == "excluded"}
    probe_ids = set(fit["questions"])
    for mode in MODES:
        known.update(r["shape"] for r in records(HOLD/mode/"809"/"audit.jsonl")
                     if r["problem"] in probe_ids)
    pool = ROOT/("confirmation" if "refresh" in meta else "fresh")/NAME
    shapes, expressions = defaultdict(set), {}
    for seed in sorted(set(meta["seeds"].values())):
        for mode in MODES:
            for row, rule in bank(pool/mode/str(seed)):
                key = row["problem"]
                if meta["seeds"].get(key) == seed and row["depth"] >= 3 and row["direct"] == "excluded":
                    shapes[key].add(row["shape"])
                    expressions[key] = rule.expression
    if set(expressions) != set(meta["seeds"]):
        raise ValueError("could not recover public targets")
    tags = {
        "unseen_shape": [k for k in expressions if not shapes[k] & known],
        "seen_shape": [k for k in expressions if shapes[k] & known],
        "forall": [k for k, expr in expressions.items() if "forall" in expr],
        "without_forall": [k for k, expr in expressions.items() if "forall" not in expr],
        "arithmetic_tokens": [k for k, expr in expressions.items() if {"0", "S", "+", "*"} & set(expr)],
        "equals": [k for k, expr in expressions.items() if "=" in expr],
    }
    return {name: {"n": len(keys), "wins": {a: sum(rows[k]["won"] for k in keys)
                                             for a, rows in groups.items()}}
            for name, keys in tags.items()}


def report(probe, trial, dest):
    fit, meta, checks = read(probe/"fit.json"), read(trial/"manifest.json"), read(trial/"check.json")
    if (checks["manifest"] != checksum(trial/"manifest.json") or meta["probe_hash"] != checksum(probe/"fit.json")
            or checks["verification"]["sha256"] != checksum(trial/"proofs.mm")
            or fit["verification"]["sha256"] != checksum(probe/"proofs.mm")
            or any(v["verification"]["status"] != "passed" for v in (fit, checks))
            or set(meta["seeds"]) & set(fit["questions"])):
        raise ValueError("experiment lineage or certification error")
    groups = defaultdict(dict)
    for i in range(meta["repeats"]):
        path = trial/f"pass{i}.jsonl"
        if checksum(path) != checks["rows"][i]:
            raise ValueError("changed pass")
        seen = set()
        for r in records(path):
            arm, key = r["arm"], r["id"]
            if ((arm, key) in seen or bool(r["proof"]) != r["won"] or r["rep"] != i
                    or not set(r["used"]) <= set(meta["arms"][arm]) or work(r) > meta["work"]
                    or r["expanded"] > meta["budget"]):
                raise ValueError("invalid observation")
            seen.add((arm, key))
            us = r.pop("us")
            r.pop("rep")
            if i == 0:
                groups[arm][key] = dict(r, times=[])
            old = groups[arm][key]
            if r != {k: v for k, v in old.items() if k != "times"}:
                raise ValueError("non-repeatable proof or cost")
            old["times"].append(us)
        if seen != {(a, q) for a in meta["arms"] for q in meta["seeds"]}:
            raise ValueError("missing task")
    for rows in groups.values():
        for r in rows.values():
            r["us"] = mean(r["times"])
    result = {"manifest": meta, "checks": checks, "calibration": fit["counts"],
              "diagnostics": breakdown(meta, fit, groups),
              "calibration_verification": fit["verification"],
              "arms": {name: aggregate(groups[name], meta["seeds"], meta["budget"], meta["work"])
                       for name in meta["arms"]},
              "versus_base": {name: paired(groups["base"], group) for name, group in groups.items() if name != "base"},
              "pairwise": {f"{a}_to_{b}": paired(groups[a], groups[b]) for a, b in (
                  ("uniform", "feedback"), ("one_step", "feedback"), ("short", "feedback"),
                  ("ordinary_random", "guided_random"), ("ordinary_ranked", "guided_ranked"),
                  ("ordinary_random", "ordinary_ranked"), ("guided_random", "guided_ranked"),
                  ("ordinary_ranked", "ordinary_refit"), ("guided_ranked", "guided_refit"),
                  ("ordinary_refit", "guided_refit")) if a in groups and b in groups}}
    dest.mkdir(parents=True, exist_ok=False)
    save(dest/"results.json", result)
    write(dest/"paired.jsonl", (groups[name][key] for key in meta["seeds"] for name in meta["arms"]))
    for arm, row in result["arms"].items():
        p = result["versus_base"].get(arm, {})
        print(arm, row["wins"], p.get("gains"), p.get("losses"), row["mean_work"], row["mean_ms"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("probe", "evaluation", "destination"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    report(args.probe, args.evaluation, args.destination)
