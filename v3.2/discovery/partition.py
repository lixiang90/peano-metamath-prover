"""Build a public panel without consulting solver outcomes. Audit kept separate."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

from .records import dump, checksum, write, guard
from .pack import validated
from .core import Claim


def stratify(rows, seed, n):
    pools = defaultdict(list)
    for r in rows:
        pools[r["seed"]].append(r)
    rng = Random(seed)
    for p in pools.values():
        rng.shuffle(p)
    if n > len(rows):
        raise ValueError(f"need {n}, have {len(rows)}")
    selected = []
    while len(selected) < n:
        names = [k for k, v in pools.items() if v]
        rng.shuffle(names)
        for k in names:
            selected.append(pools[k].pop())
            if len(selected) == n:
                break
    return selected


def build(a):
    guard(a.input, a.out, *a.exclude)
    a.out.mkdir(parents=True, exist_ok=False)
    excluded = set()
    shapes = set()
    edges = set()
    steps = set()
    groups = set()
    for f in a.exclude:
        for row in validated(f):
            excluded.add(row["id"])
            groups.add(row["seed"])
            shapes.add(row["shape"])
            edges.update(map(tuple, row["edges"]))
            steps.add(tuple("@" if s.startswith("@") else s for s in row["steps"]))
    counts = Counter()
    choices = []
    for r in validated(a.input):
        if r["seed"] in groups:
            raise ValueError("parent graph overlap")
        if not r["eligible"]:
            continue
        counts["eligible"] += 1
        if r["id"] in excluded:
            counts["overlap"] += 1
            continue
        q = Claim.read(r["q"])
        if q.identity() != r["id"]:
            raise ValueError("fingerprint mismatch")
        r["new_shape"] = r["shape"] not in shapes
        r["new_edge"] = any(tuple(e) not in edges for e in r["edges"])
        r["new_plan"] = tuple("@" if x.startswith("@") else x for x in r["steps"]) not in steps
        choices.append(r)
    rows = stratify(choices, a.seed, a.count)
    audit = {
        r["id"]: {
            k: r[k]
            for k in (
                "seed",
                "status",
                "depth",
                "shape",
                "new_shape",
                "new_edge",
                "new_plan",
                "forks",
            )
        }
        for r in rows
    }
    write(a.out / "audit.json", audit)
    file = a.out / "questions.jsonl.gz"
    dump(file, ({"id": r["id"], "q": r["q"]} for r in rows))
    report = dict(
        seed=a.seed,
        n=a.count,
        counts=counts,
        groups=len(set(r["seed"] for r in rows)),
        status=Counter(r["status"] for r in rows),
        plan=sum(r["new_plan"] for r in rows),
        shape=sum(r["new_shape"] for r in rows),
        edge=sum(r["new_edge"] for r in rows),
        sha=checksum(file),
        inputs={str(f): checksum(f / "summary.json") for f in [*a.exclude, a.input]},
    )
    write(a.out / "summary.json", report)
    print({k: v for k, v in report.items() if k != "inputs"}, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("input", type=Path)
    p.add_argument("--exclude", type=Path, nargs="*", default=[])
    p.add_argument("--seed", type=int, default=11200)
    p.add_argument("--count", type=int, default=512)
    build(p.parse_args())
