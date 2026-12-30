"""Replay every declared win, bind the complete certificate to the public panel.
This module has no access to training labels, model files or generator traces.
"""

import argparse
from collections import defaultdict
import hashlib
from pathlib import Path
import numpy as np

from .core import Arena, emit, label_for
from .evaluate import panel, stats
from .official import confirmed
from .records import read, load, checksum, write, guard, check_time


def verify_ledger(lib, questions, folder, limit=None):
    info = read(folder / "summary.json")
    if checksum(questions) != info["queries"] or info["library"] != lib.base:
        raise ValueError("changed panel or library")
    if limit is not None and limit != info["limit"]:
        raise ValueError("limit mismatch")
    signed = confirmed(folder / "solutions.mm")
    if info["certificate"]["sha256"] != signed["sha256"]:
        raise ValueError("wrong solution file")
    expected = dict(panel(questions))
    proof = hashlib.sha256(lib.text.encode("utf8"))
    seen = set()
    results = {}
    for name, detail in info["results"].items():
        check_time()
        if not name.isidentifier():
            raise ValueError("unsafe method name")
        path = folder / (name + ".jsonl.gz")
        if checksum(path) != detail["sha"]:
            raise ValueError(f"ledger checksum mismatch {name}")
        data = {}
        for row in load(path):
            ident = row["id"]
            if ident in data or ident not in expected:
                raise ValueError("duplicate or foreign question")
            if not (0 <= row["expanded"] <= info["limit"] and 0 <= row["work"] <= info["work"]):
                raise ValueError("budget mismatch")
            data[ident] = row
            if not row["won"]:
                if row["path"] or "label" in row or row["reason"] == "closed":
                    raise ValueError("inconsistent miss")
                continue
            q = expected[ident]
            steps = row["path"]
            label = label_for(q, steps)
            if not steps or row["reason"] != "closed" or row["label"] != label:
                raise ValueError("inconsistent win")
            if label not in seen:
                seen.add(label)
                proof.update(emit(lib, q, steps, label).encode("utf8"))
        if data.keys() != expected.keys() or any(detail[k] != v for k, v in stats(data).items()):
            raise ValueError("ledger mismatch")
        results[name] = data
    if (
        proof.hexdigest() != signed["sha256"]
        or len(seen) != info["certificate"]["proofs"]
        or len(seen) + lib.raw.verified_proofs != signed["proofs"]
    ):
        raise ValueError("official certificate is not a byte-identical reconstruction")
    return results, info


def bins(audit):
    groups = defaultdict(list)
    for k, x in audit.items():
        groups["all"].append(k)
        for n in ("status", "depth"):
            if n in x:
                groups[str(x[n])].append(k)
        for n in (
            "new_shape",
            "new_plan",
            "new_edge",
            "forks",
            "clean",
            "strict",
            "hash_split",
            "new_root",
            "direct",
            "novel_bridge",
            "exotic",
            "nontrivial",
            "unseen",
        ):
            if x.get(n):
                groups[n].append(k)
        if x.get("status") in ("closed", "witness"):
            groups["credible"].append(k)
        if x.get("depth", 0) >= 4:
            groups["long"].append(k)
    return groups


def comparison(results, audit, keys, lhs, rhs, samples=4000):
    if len(lhs) != len(rhs):
        raise ValueError("need paired runs")
    parents = sorted({audit[k]["seed"] for k in keys})
    by_group = {p: i for i, p in enumerate(parents)}
    diffs = np.zeros((len(parents), 2), dtype=np.float64)
    pairs = []
    for a, b in zip(lhs, rhs, strict=True):
        win = loss = both = 0
        for k in keys:
            x = int(results[a][k]["won"])
            y = int(results[b][k]["won"])
            win += x > y
            loss += y > x
            both += x * y
            j = by_group[audit[k]["seed"]]
            diffs[j, 0] += x - y
            diffs[j, 1] += 1
        pairs.append(
            dict(
                a=a,
                b=b,
                gained=win,
                lost=loss,
                both=both,
                neither=len(keys) - win - loss - both,
                delta=win - loss,
            )
        )
    change = float(diffs[:, 0].sum() / diffs[:, 1].sum())
    ci = None
    if len(parents) >= 6 and samples:
        pick = np.random.default_rng(320930).integers(0, len(parents), size=(samples, len(parents)))
        boot = diffs[pick].sum(axis=1)
        ci = np.round(100 * np.quantile(boot[:, 0] / boot[:, 1], [0.025, 0.975]), 3).tolist()
    return dict(pairs=pairs, delta_pp=round(100 * change, 3), cluster_ci=ci, clusters=len(parents))


def summarize(results, audit, comparisons):
    if not results or any(rows.keys() != audit.keys() for rows in results.values()):
        raise ValueError("missing cases")
    report = {}
    for g, ids in bins(audit).items():
        solved = {n: sum(d[k]["won"] for k in ids) for n, d in results.items()}
        comparisons_g = {}
        for name, (a, b) in comparisons.items():
            comparisons_g[name] = comparison(results, audit, ids, a, b)
        report[g] = dict(n=len(ids), solved=solved, comparisons=comparisons_g)
    return report


def shared_args(p):
    p.add_argument("base", type=Path)
    p.add_argument("panel", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--audit", type=Path)


def main(a):
    allowed = [a.base, a.panel, a.out, *a.runs, *a.libraries]
    if a.audit:
        allowed.append(a.audit)
    guard(*allowed)
    if a.libraries and len(a.libraries) != len(a.runs) - 1:
        raise ValueError("first run must use base, one extra snapshot for each successive run")
    verified = {}
    methods = {}
    budgets = set()
    libs = [None] + a.libraries if a.libraries else [None] * len(a.runs)
    audit = read(a.audit or a.panel / "audit.json")
    for folder, extra in zip(a.runs, libs, strict=True):
        arena = Arena(a.base, extra)
        data, detail = verify_ledger(arena, a.panel / "questions.jsonl.gz", folder)
        budgets.add((detail["limit"], detail["work"], detail["queries"]))
        verified[folder.name] = dict(
            certificate=detail["certificate"],
            checks=detail["checks"],
            work=detail["work"],
            limit=detail["limit"],
            panel=detail["queries"],
            results=detail["results"],
        )
        for name, rows in data.items():
            ident = f"{folder.name}_{name}" if a.libraries else name
            if ident in methods:
                raise ValueError("duplicate method")
            methods[ident] = rows
        print("replayed", folder.name, len(data), detail["certificate"]["proofs"], flush=True)
    if len(budgets) > 1:
        raise ValueError("unmatched budget")
    pairs = {}
    for s in a.pairs:
        left, right = s.split("/")
        lhs = left.split(",")
        rhs = right.split(",")
        pairs[s] = (lhs, rhs * len(lhs) if len(rhs) == 1 else rhs)
    if a.libraries:
        for n in data:
            for f in a.runs[1:]:
                pairs[f.name + "_" + n] = ([f.name + "_" + n], [a.runs[0].name + "_" + n])
    summary = summarize(methods, audit, pairs)
    write(a.out, dict(verified=verified, groups=summary))
    print(summary["all"]["solved"], flush=True)
    print(
        {k: (x["delta_pp"], x["cluster_ci"]) for k, x in summary["all"]["comparisons"].items()},
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    shared_args(p)
    p.add_argument("runs", nargs="+", type=Path)
    p.add_argument("--libraries", nargs="*", type=Path, default=[])
    p.add_argument("--pairs", nargs="*", default=[])
    main(p.parse_args())
