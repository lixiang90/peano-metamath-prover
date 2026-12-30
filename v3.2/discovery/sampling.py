"""Freeze public tasks from one or more disjoint proof-graph lineages."""

import argparse
from collections import Counter
from pathlib import Path
from statistics import median

from .core import Arena, Claim
from .records import guard, write, checksum, dump
from .novelty import index, score
from .pack import validated
from .partition import stratify


def ancestors(folders):
    ids = set()
    seeds = set()
    for f in folders:
        for row in validated(f):
            ids.add(row["id"])
            seeds.add(row["seed"])
    return ids, seeds


def build(a):
    inputs = [*a.inputs, *a.exclude]
    guard(a.base, a.out, *inputs, *([a.index] if a.index else []))
    lib = Arena(a.base)
    a.out.mkdir(parents=True, exist_ok=False)
    avoid, blocked = ancestors(a.exclude)
    counts = Counter()
    seen = set()
    available = []
    sigs = index(a.index) if a.index else None
    for folder in a.inputs:
        for row in validated(folder):
            if row["seed"] in blocked:
                raise ValueError("parent overlap")
            counts["raw"] += 1
            if not row["eligible"]:
                continue
            counts["eligible"] += 1
            if row["id"] in avoid or row["id"] in seen:
                counts["overlap"] += 1
                continue
            seen.add(row["id"])
            q = Claim.read(row["q"])
            if q.identity() != row["id"]:
                raise ValueError("identity mismatch")
            if len(q.facts) > a.conditions or row["depth"] < a.min_depth:
                counts["outside"] += 1
                continue
            if sigs is not None:
                row.update(score(lib, row, sigs, a.mod))
                if not row["clean"] or (a.strict and not row["strict"]):
                    counts["internal_or_similar"] += 1
                    continue
                if a.novel and not row["hash_split"]:
                    counts["old_neighborhood"] += 1
                    continue
            elif a.novel or a.strict:
                raise ValueError("need a training index")
            row["source"] = folder.name
            row["nodes"] = len(row["steps"])
            row["words"] = q.words()
            available.append(row)
    n = a.count or len(available)
    print("pool", len(available), counts, flush=True)
    selected = stratify(available, a.seed, n)
    fields = "seed shape status depth forks clean strict hash_split unseen novel_bridge new_root source nodes words"
    audit = {r["id"]: {k: r[k] for k in fields.split() if k in r} for r in selected}
    write(a.out / "audit.json", audit)
    file = a.out / "questions.jsonl.gz"
    dump(file, ({"id": r["id"], "q": r["q"]} for r in selected))
    record = dict(
        queries=checksum(file),
        n=len(selected),
        counts=counts,
        groups=len({r["seed"] for r in selected}),
        seed=a.seed,
        inputs=list(map(str, a.inputs)),
        config={
            "mod": a.mod,
            "strict": a.strict,
            "novel": a.novel,
            "min": a.min_depth,
            "conditions": a.conditions,
        },
        sha={
            str(f): checksum(f / "summary.json") for f in [*inputs, *([a.index] if a.index else [])]
        },
        source=Counter(r["source"] for r in selected),
        status=Counter(r["status"] for r in selected),
        medians={k: median(r[k] for r in selected) for k in ("depth", "words", "nodes")},
    )
    write(a.out / "summary.json", record)
    print(n, record["source"], record["status"], record["medians"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("inputs", type=Path, nargs="+")
    p.add_argument("--exclude", type=Path, nargs="*", default=[])
    p.add_argument("--index", type=Path)
    p.add_argument("--count", type=int, default=512)
    p.add_argument("--min-depth", type=int, default=2)
    p.add_argument("--conditions", type=int, default=6)
    p.add_argument("--mod", type=int, default=5)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--novel", action="store_true")
    p.add_argument("--strict", action="store_true")
    build(p.parse_args())
