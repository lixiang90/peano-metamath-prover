"""Publish optional, deduplicated HAVE supervision without changing earlier training releases."""

import argparse
from collections import Counter
from itertools import product
from math import prod
from pathlib import Path

from v3.generic.study import save
from v3.extraction.report import rare
from v3.pipeline.dataset import auxiliary_key, spans
from v3.reuse.assets import checksum, records, write
from .policy import canonical
from .report import DIVERSITY, effective, independent


def protected():
    base = Path(__file__).parents[1]
    return {
        r["id"]
        for name in (
            "bridges/questions",
            "rounds/results/ledger",
            "pipeline/pilot/validation",
            "pipeline/pilot/test",
        )
        for r in records(base / (name + ".jsonl"))
    }


def select(evidence, blocked, arm="feedback"):
    eligible = [r for r in evidence if r["arm"] == arm and r["fresh"] and r["phase"] in ("holdout", "repeat")]
    kept = {}
    filtered = 0
    for r in sorted(eligible, key=lambda x: (not x["robust"], x["key"], x["family"])):
        obs = r["observation"]
        proof = r["proof"]
        if (
            auxiliary_key(obs, obs["goal"]) != r["problem"]
            or spans(obs, r["hint"])
            or not proof["won"]
            or not proof["consumed"]
            or not proof["prepare"]
            or not proof["proof"]
            or proof["formula"] != r["hint"]
        ):
            raise ValueError("invalid HAVE example")
        if r["problem"] in blocked or auxiliary_key(obs, r["hint"]) in blocked:
            filtered += 1
            continue
        kept.setdefault(r["problem"], r)
    return list(kept.values()), {
        "memberships": len(eligible),
        "blocked": filtered,
        "duplicates": len(eligible) - filtered - len(kept),
    }


def weights(rows):
    """Small grid over inverse frequencies. Keep uniform if no safe improvement."""
    fields = ("root", "goal", "topology", "axiom_set")
    freq = {k: Counter(r[k] for r in rows) for k in fields}
    base = distribution(rows, [1.0] * len(rows))
    best = base["root"]["effective"]
    selected = [1.0] * len(rows)
    if len(freq["goal"]) == len(rows) or len(freq["topology"]) == len(rows):
        return selected
    for powers in product((0, 0.0625, 0.125, 0.25, 0.5), repeat=len(fields)):
        raw = [prod(freq[k][r[k]] ** -p for k, p in zip(fields, powers, strict=True)) for r in rows]
        avg = sum(raw) / len(raw)
        mass = [round(w / avg, 8) for w in raw]
        if max(mass) > 2 or min(mass) < 0.5:
            continue
        dist = distribution(rows, mass)
        if dist["root"]["effective"] > best and all(
            dist[k]["effective"] >= base[k]["effective"] for k in DIVERSITY
        ):
            best = dist["root"]["effective"]
            selected = mass
    return selected


def distribution(rows, mass):
    out = {}
    for key in (*DIVERSITY, "root"):
        counts = Counter()
        for r, w in zip(rows, mass, strict=True):
            counts[r[key]] += w
        out[key] = {
            "distinct": len(counts),
            "effective": effective(counts.values()),
            "largest_share": round(max(counts.values()) / sum(mass), 4) if rows else 0,
        }
    return out


def spread(rows):
    """Greedy sample with no repetitions on six axes. Not a maximum packing."""

    def signatures(r):
        formula = canonical(r["hint"].split(), r["observation"]["variable_types"])
        return (*(r[k] for k in DIVERSITY), formula, tuple(r["proof"]["path"]))

    pending = [(r, signatures(r)) for r in rows]
    freq = Counter((i, x) for _, keys in pending for i, x in enumerate(keys))
    roots = Counter(r["root"] for r in rows)
    used = Counter()
    picked = []

    def priority(item):
        r, keys = item
        conflicts = sum(freq[i, x] for i, x in enumerate(keys))
        return used[r["root"]], conflicts, roots[r["root"]], not r["robust"], r["problem"]

    while pending:
        chosen, keys = min(pending, key=priority)
        picked.append(chosen)
        used[chosen["root"]] += 1
        pending = [
            (r, other) for r, other in pending if all(x != y for x, y in zip(keys, other, strict=True))
        ]
    return picked


def publish(rows, path):
    mass = weights(rows)
    examples = []
    for r, w in zip(rows, mass, strict=True):
        examples.append(
            {
                "task": "have",
                "observation": r["observation"],
                "target": {"op": "HAVE", "formula": r["hint"], "spans": []},
                "metadata": {
                    "id": r["problem"],
                    "origin": "generic",
                    "evidence": "rescue",
                    "proof": r["proof"]["proof"],
                    "prepare": r["proof"]["prepare"],
                    "family": r["family"],
                    "phase": r["phase"],
                    "weight": w,
                },
            }
        )
    write(path, examples)
    return {
        "rows": len(rows),
        "sha256": checksum(path),
        "by_library": Counter(r["family"] for r in rows),
        "by_phase": Counter(r["phase"] for r in rows),
        "double": sum(r["robust"] for r in rows),
        "formulas": len({r["hint"] for r in rows}),
        "canonical_formulas": len(
            {canonical(r["hint"].split(), r["observation"]["variable_types"]) for r in rows}
        ),
        "solver_paths": len({tuple(r["proof"]["path"]) for r in rows}),
        "heads": Counter(r["hint"].split()[0] for r in rows),
        "raw": distribution(rows, [1] * len(rows)),
        "weighted": distribution(rows, mass),
    }


def export(folder):
    blocked = protected()
    src = folder / "evidence.jsonl"
    events = records(src)
    rows, stats = select(events, blocked)
    stats.update(protected=len(blocked), source=checksum(src))
    pools = {a: select(events, blocked, a) for a in ("balanced", "efficient", "feedback")}
    draw = min(len(pool) for pool, _ in pools.values())
    stats["comparison"] = {}
    for arm, (pool, info) in pools.items():
        stats["comparison"][arm] = {
            **info,
            "rows": len(pool),
            "independent": len(independent(pool)),
            "diverse": len(spread(pool)),
            "double": sum(r["robust"] for r in pool),
            "original_non_copy": sum(r["original_non_copy"] is True for r in pool),
            "raw": distribution(pool, [1] * len(pool)),
            "draw": draw,
            "equal_size": {k: rare(pool, k, draw) for k in DIVERSITY},
        }
    for name, pool in (("train", rows), ("core", independent(rows)), ("diverse", spread(rows))):
        stats[name] = publish(pool, folder / (name + ".jsonl"))
        print(name, stats[name]["rows"], stats[name]["by_library"])
    save(folder / "sample_summary.json", stats)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    export(p.parse_args().folder)
