"""Shorten the training witnesses with a fixed symbolic policy and graph shortcuts."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from .cut import solve, ORDERS
from .generate import load
from .imitate import enhance, check_train


def teach(job):
    method, budget, rows = job
    proposals = []
    for row in rows:
        result = solve(check_train(row), budget, 95, method)
        if result["expanded"] > budget:
            raise ValueError("overspent")
        proposals.append((row, dict(id=row["id"], **result)))
    stats, out = enhance(proposals)
    stats["expansions"] = sum(p["expanded"] for _, p in proposals)
    return stats, out


def build(root, source, name, method, budget, workers):
    base = root / "data"
    meta = read(base / (source + ".json"))
    if meta["split"] != "train" or (base / (source + ".public.jsonl")).exists():
        raise ValueError("training only")
    rows = load(base, source)
    start = perf_counter()
    dst = base / (name + ".jsonl")
    if dst.exists() or dst.with_suffix(".json").exists():
        raise ValueError("use a new name")
    bs = 128
    tasks = ((method, budget, rows[i : i + bs]) for i in range(0, len(rows), bs))
    stats, results = Counter(), []
    with ProcessPoolExecutor(workers) as pool:
        for part, new in pool.map(teach, tasks):
            stats.update(part)
            results.extend(new)
            if len(results) % 4096 == 0:
                print(
                    len(results),
                    stats["saved"],
                    round(perf_counter() - start, 1),
                    flush=True,
                )
    if [r["id"] for r in rows] != [r["id"] for r in results]:
        raise ValueError("changed training set")
    write(dst, results)
    report = dict(
        input=meta["sha256"],
        source=source,
        split="train",
        method=method,
        budget=budget,
        limit=95,
        n=len(results),
        stats=stats,
        groups=len({r["group"] for r in results}),
        rewrites=sum(len(r["path"]) for r in results),
        lengths=Counter(len(r["path"]) for r in results),
        sha256=checksum(dst),
        seconds=round(perf_counter() - start, 2),
    )
    save(dst.with_suffix(".json"), report)
    print(stats)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("source")
    p.add_argument("name")
    p.add_argument("--method", choices=ORDERS, default="stage")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--budget", type=int, default=128)
    a = p.parse_args()
    build(a.root, a.source, a.name, a.method, a.budget, a.workers)
