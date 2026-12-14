"""Bounded best-first proof search using public subterms, semantic matches, or FIFO."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from heapq import heappop, heappush
from pathlib import Path
from time import perf_counter

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .algebra import expanded, target
from .generate import load, question
from .normalize import solve
from .terms import ends, moves, parts


@lru_cache(maxsize=65536)
def trees(t):
    return frozenset(t[i:k] for i, k in enumerate(ends(t)) if k - i > 1)


@lru_cache(maxsize=65536)
def difference(a, b):
    if a == b:
        return 0
    x, y = trees(a), trees(b)
    return len(x ^ y) + 0.25 * abs(len(a) - len(b)) + int(a[0] != b[0])


@lru_cache(maxsize=65536)
def alignment(a, b):
    """Structural edit estimate. A swap or a common root can align two subproblems."""
    if a == b:
        return 0
    raw = difference(a, b)
    if len(a) == 1 or len(b) == 1:
        return raw + 1
    same = expanded(a) == expanded(b)
    if a[0] != b[0]:
        return raw + (0 if same else 2)
    x, y = parts(a)
    u, v = parts(b)
    if expanded(x) == expanded(u) and expanded(y) == expanded(v):
        return alignment(x, u) + alignment(y, v)
    if expanded(x) == expanded(v) and expanded(y) == expanded(u):
        return 1 + alignment(x, v) + alignment(y, u)
    return raw + (0 if same else 2)


def distance(q, t, method, goal=None):
    if method == "fifo":
        return 0
    if method == "align":
        if t[0] == goal[0] and q.kind != "equal":
            a, b = parts(t)
            if q.kind == "divides":
                if expanded(a) == expanded(q.target):
                    return alignment(a, q.target)
                if expanded(b) == expanded(q.target):
                    return 1 + alignment(b, q.target)
            elif expanded(a) == expanded(b):
                return alignment(a, b)
        return alignment(t, goal) + (2 if q.kind != "equal" else 0)
    if q.kind == "equal":
        return difference(t, q.target)
    x, y = parts(t)
    if q.kind == "divides":
        return min(difference(x, q.target), difference(y, q.target) + 1) + 3 * (
            t[0] != "*"
        )
    return difference(x, y) + 3 * (t[0] != ("+" if q.kind == "even" else "*"))


def search(q, method, budget, limit):
    if method in ("canonical", "context"):
        return solve(q, budget, limit, local=(method == "context"))
    start = q.start
    seen = {start}
    queue = [(0, 0, start, ())]
    goal = target(q) if method == "align" else None
    probes = count = 0
    while count < budget and queue:
        _, _, t, path = heappop(queue)
        count += 1
        for code, y in moves(t, limit):
            probes += 1
            if y in seen:
                continue
            seen.add(y)
            if q.done(y):
                return {"path": [*path, code], "expanded": count, "edges": probes}
            h = distance(q, y, method, goal)
            priority = h + (1 if method == "fifo" else 0.17) * len(path)
            heappush(queue, (priority, probes, y, path + (code,)))
    return {"path": None, "expanded": count, "edges": probes}


def job(args):
    item, methods, budget, limit = args
    q = question(item)
    results = {}
    for method in methods:
        start = perf_counter()
        result = search(q, method, budget, limit)
        result["us"] = round((perf_counter() - start) * 1e6)
        results[method] = result
    return {"id": item["id"], "results": results}


def launch(a):
    out = a.root / "runs" / a.name
    out.mkdir(parents=True, exist_ok=False)
    data = a.root / "data"
    rows = load(data, a.split, visible=True)
    start = perf_counter()
    hits, answers = Counter(), []
    with ProcessPoolExecutor(a.workers) as pool:
        jobs = ((q, a.methods, a.budget, a.limit) for q in rows)
        for record in pool.map(job, jobs, chunksize=8):
            answers.append(record)
            hits.update(
                k for k, r in record["results"].items() if r["path"] is not None
            )
            if len(answers) % 256 == 0:
                print(
                    len(answers),
                    dict(hits),
                    round(perf_counter() - start, 1),
                    flush=True,
                )
    write(out / "predictions.jsonl", answers)
    save(
        out / "plan.json",
        {
            "split": a.split,
            "methods": a.methods,
            "budget": a.budget,
            "limit": a.limit,
            "workers": a.workers,
            "seconds": perf_counter() - start,
            "public": checksum(data / (a.split + ".public.jsonl")),
            "predictions": checksum(out / "predictions.jsonl"),
        },
    )


if __name__ == "__main__":
    methods = ["fifo", "match", "align", "canonical", "context"]
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("name")
    p.add_argument("--methods", choices=methods, nargs="+", default=methods)
    p.add_argument("--budget", type=int, default=32)
    p.add_argument("--limit", type=int, default=95)
    p.add_argument("--workers", type=int, default=6)
    launch(p.parse_args())
