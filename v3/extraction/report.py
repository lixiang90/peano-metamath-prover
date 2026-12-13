"""Summarize certified paired batches. Equal-size diversity uses exact rarefaction."""

import argparse
from collections import Counter, defaultdict
from math import comb, prod
from pathlib import Path
from statistics import mean
from zipfile import ZIP_DEFLATED, ZipFile

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records
from .study import library, visible


FIELDS = ("goal", "root", "shape", "topology", "kernel", "axiom_set")


def unique(rows):
    # The same public question can have many proofs. Count its first occurrence only.
    first = {}
    for r in rows:
        first.setdefault(r["problem"], r)
    return list(first.values())


def rare(rows, field, n):
    """E[number of distinct values in n uniform draws without replacement]."""
    if n > len(rows) or n < 0:
        raise ValueError("invalid sample size")
    total = comb(len(rows), n)
    bins = Counter(Counter(r[field] for r in rows).values())
    return round(sum(freq * (1 - comb(len(rows) - k, n) / total) for k, freq in bins.items()), 2)


def stratified(rows, quotas, field):
    """Independent uniform samples within each public-premise count."""
    sizes = Counter()
    categories = defaultdict(Counter)
    for r in rows:
        h = r["hypotheses"]
        sizes[h] += 1
        categories[r[field]][h] += 1
    totals = {h: comb(sizes[h], n) for h, n in quotas.items()}
    if not all(totals.values()):
        raise ValueError("invalid stratum sizes")

    def absent(counts):
        return prod(comb(sizes[h] - k, quotas[h]) / totals[h] for h, k in counts.items() if h in quotas)

    return round(sum(1 - absent(c) for c in categories.values()), 2)


def matched(rows, reference):
    data, base = unique(rows), unique(reference)
    quotas = Counter(r["hypotheses"] for r in data) & Counter(r["hypotheses"] for r in base)

    def expected(items):
        return {
            field: stratified(items, quotas, field) for field in ("goal", "topology", "kernel", "axiom_set")
        }

    return {
        "draw": sum(quotas.values()),
        "quotas": dict(sorted(quotas.items())),
        "arm": expected(data),
        "base": expected(base),
    }


def counts(rows):
    unique_rows = unique(rows)
    return {
        "rows": len(rows),
        "distinct": len(unique_rows),
        **{k: len({r[k] for r in unique_rows}) for k in FIELDS},
        "non_span_cuts": sum(r["novel"] for r in unique_rows),
    }


def summary(rows, n):
    distinct = unique(rows)
    return {
        **counts(rows),
        "draw": n,
        "equal_size": {f: rare(distinct, f, n) for f in FIELDS},
        "uses_extract": sum(r["uses_extract"] for r in distinct),
        "uses_theorem_extract": sum(r["uses_theorem"] for r in distinct),
        "branched": sum(r["branched"] for r in distinct),
        "mp_after_expansion": sum(r["primitive_root"] == "ax-mp" for r in distinct),
        "mean_premises": round(mean(r["hypotheses"] for r in distinct), 2) if distinct else None,
        "mean_length": round(mean(r["tokens"] for r in distinct), 2) if distinct else None,
        "at_most_three_premises": counts([r for r in distinct if r["hypotheses"] <= 3]),
        "top": dict(Counter(r["root"] for r in distinct).most_common(3)),
    }


def paired(by_seed, ref):
    # Compare each pair under the same generation budget.
    differences = defaultdict(list)
    for data, base in zip(by_seed, ref, strict=True):
        for k, v in data.items():
            differences[k].append(v - base[k])
    return {
        k: {"wins": sum(d > 0 for d in ds), "ties": ds.count(0), "min": min(ds), "max": max(ds)}
        for k, ds in differences.items()
    }


def coverage(folder, arm, seeds, rows, meta):
    """Count each extracted action at most once per distinct eligible problem."""
    selected = {(r["seed"], r["id"]) for r in unique(rows)}
    actions = Counter()
    for seed in seeds:
        path = folder / arm / str(seed)
        if checksum(path / "audit.jsonl") != read(path / "run.json")["audit"]:
            raise ValueError("changed audit")
        for r in records(path / "audit.jsonl"):
            if (seed, r["id"]) in selected:
                selected.remove((seed, r["id"]))
                actions.update(k for k in r["rules"] if k in meta["rules"])
    if selected:
        raise ValueError("missing theorem traces")
    return {
        "actions": len(actions),
        "from_theorems": sum(meta["rules"][k]["kind"] == "$p" for k in actions),
        "counts": dict(actions.most_common()),
    }


def report(folder):
    plan = read(folder / "plan.json")
    result = {
        "seeds": plan["seeds"],
        "budget": plan["steps"] * len(plan["seeds"]),
        "verifier": plan["verifier"],
        "libraries": {},
    }
    for name, arms in plan["arms"].items():
        db, meta = library(folder / name)
        origins = Counter((r["kind"], r["arity"] > 1) for r in meta["rules"].values())
        data = {
            "library": meta["sha256"],
            "verified_proofs": db.verified_proofs,
            "skipped": meta["skipped"],
            "arity": meta["arity"],
            "multi_axioms": origins["$a", True],
            "multi_theorems": origins["$p", True],
            "arms": {},
        }
        result["libraries"][name] = data
        by_arm = {}
        for arm in arms:
            runs = [read(folder / name / arm / str(s) / "run.json") for s in plan["seeds"]]
            groups = [records(folder / "metrics" / f"{name}-{arm}-{s}.jsonl") for s in plan["seeds"]]
            for s, j, group in zip(plan["seeds"], runs, groups, strict=True):
                if (
                    j["arm"] != arm
                    or j["seed"] != s
                    or j["steps"] != plan["steps"]
                    or j["verification"] != "official"
                    or j["source"] != meta["sha256"]
                    or j["judgments"] != len(group)
                    or j["cuts"] != sum(r["cut"] for r in group)
                    or any(r["seed"] != s for r in group)
                ):
                    raise ValueError("inconsistent or unverified results")
            info = {
                "visible": len(visible(meta, arm)),
                "judgments": sum(len(g) for g in groups),
                "match_states": sum(r["stats"].get("match_states", 0) for r in runs),
                "generator_seconds": round(sum(r["elapsed"] for r in runs), 3),
                "direct_unknown": sum(r["direct"].get("unknown", 0) for r in runs),
                "proofs": [r["sha256"] for r in runs],
            }
            by_arm[arm] = groups
            data["arms"][arm] = info
        for tag, cap in (("typed", 500), ("cut", 100)):
            sets = {k: [[r for r in group if r[tag]] for group in groups] for k, groups in by_arm.items()}
            merged = {k: [r for group in groups for r in group] for k, groups in sets.items()}
            n = min(cap, *(len(unique(v)) for v in merged.values()))
            measurements = {k: [counts(group) for group in groups] for k, groups in sets.items()}
            for arm, groups in sets.items():
                report = summary(merged[arm], n)
                report["per_seed"] = measurements[arm]
                report["vs_base"] = paired(measurements[arm], measurements["base"])
                if tag == "typed":
                    report["coverage"] = coverage(folder / name, arm, plan["seeds"], merged[arm], meta)
                if arm != "base" and tag == "typed":
                    report["same_premise_counts"] = matched(merged[arm], merged["base"])
                if "axioms" in arms and arm in ("multi", "staged"):
                    report["vs_axioms"] = paired(measurements[arm], measurements["axioms"])
                if arm == "staged" and "staged_axioms" in arms:
                    report["vs_staged_axioms"] = paired(measurements[arm], measurements["staged_axioms"])
                data["arms"][arm][tag] = report
    return result


def pack(dirs, out):
    if any(out.resolve().is_relative_to(d.resolve()) for d in [Path(__file__).parent, *dirs.values()]):
        raise ValueError("place the ZIP outside the input directories")
    with ZipFile(out, "x", compression=ZIP_DEFLATED, compresslevel=5) as z:
        for f in Path(__file__).parent.iterdir():
            if f.is_file():
                z.write(f, "extraction/" + f.name)
        for label, folder in dirs.items():
            for path in sorted(folder.rglob("*")):
                if path.is_file():
                    z.write(path, label + "/" + path.relative_to(folder).as_posix())
    with ZipFile(out) as z:
        if z.testzip() is not None:
            raise ValueError("archive error")
    print(out, checksum(out))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("discovery", type=Path)
    p.add_argument("confirmation", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--zip", type=Path)
    a = p.parse_args()
    folders = {"discovery": a.discovery, "confirmation": a.confirmation}
    result = {k: report(v) for k, v in folders.items()}
    if set(result["discovery"]["seeds"]) & set(result["confirmation"]["seeds"]):
        raise ValueError("confirmation must use fresh seeds")
    save(a.out, result)
    if a.zip:
        pack(folders, a.zip)
