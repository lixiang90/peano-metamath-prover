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
from .abstraction import solve as abstract
from .cut import ORDERS, solve as cut
from .generate import load, question
from .normalize import solve
from .regroup import solve as regroup
from .terms import ends, inverse, moves, parts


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
    if method == "blend":
        return distance(q, t, "align", goal) + 0.25 * distance(q, t, "match")
    if method == "counts":
        if q.kind == "equal":
            return mismatch(t, q.target)
        x, y = parts(t)
        if q.kind == "divides":
            delta = min(mismatch(x, q.target), mismatch(y, q.target) + 1)
            op = "*"
        else:
            delta = mismatch(x, y)
            op = "+" if q.kind == "even" else "*"
        return delta + 2 * (t[0] != op) + 0.25 * distance(q, t, "align", goal)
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


@lru_cache(maxsize=65536)
def fragments(t):
    """Multiset of literal and polynomial subtrees, counting repeats."""
    raw = [t[i:k] for i, k in enumerate(ends(t)) if k > i + 1]
    return Counter(raw), Counter(map(expanded, raw))


@lru_cache(maxsize=65536)
def mismatch(a, b):
    x, y = fragments(a)
    u, v = fragments(b)
    return (
        (len(a) + len(b) - 2) / 2
        - 2 * sum((x & u).values())
        + 0.4 * ((len(a) + len(b) - 2) / 2 - 2 * sum((y & v).values()))
    )


def bidirectional(q, budget, limit, moving=False):
    """Meet a rendered goal in the middle. Count expansions on both sides."""
    start, end = q.start, target(q)
    if len(end) > limit:
        return search(q, "align", budget, limit)
    queues = [[(0, 0, t)] for t in (start, end)]
    routes = [{start: ()}, {end: ()}]
    steps = edges = 0
    while steps < budget and all(queues):
        i = steps % 2
        if moving:
            a, b = (len(h[0][-1]) for h in queues)
            if abs(a - b) > 6:
                i = int(a < b)
        destination = queues[1 - i][0][-1] if moving else start if i else end
        _, _, t = heappop(queues[i])
        steps += 1
        path = routes[i][t]
        for code, y in moves(t, limit):
            edges += 1
            if y in routes[i]:
                continue
            new = path + (code,)
            routes[i][y] = new
            if not i and q.done(y):
                return {"path": list(new), "expanded": steps, "edges": edges}
            if y in routes[1 - i]:
                left, right = (side[y] for side in routes)
                found = [*left, *map(inverse, reversed(right))]
                return {"path": found, "expanded": steps, "edges": edges}
            h = alignment(y, destination)
            heappush(queues[i], (h + 0.17 * len(new), edges, y))
    return {"path": None, "expanded": steps, "edges": edges}


def prefer_regroup(q, budget, limit=95):
    """Give a symbolic portfolio the same public layout information as routing."""
    size = sum(map(len, expanded(q.start)))
    if 2 * size - 1 > limit:
        return False
    return len(q.start) == 2 * size - 1 and budget >= 3 * size


@lru_cache(maxsize=4096)
def destination(q):
    return target(q)


class Symbolic:
    """Only replace the action scores in the exact same two-frontier search."""

    def evaluate(self, queries, options):
        scores = []
        for (q, t), choices in zip(queries, options, strict=True):
            # After focusing, neighbor strings still belong to the global
            # expression. Reconstruct each candidate in the local coordinates.
            candidates = dict(moves(t))
            end = destination(q)
            scores.append(
                [-distance(q, candidates[code], "blend", end) for code, _ in choices]
            )
        return scores, [0.0] * len(scores)


SHARED = {"sameFirst": "first", "sameBalance": "balance", "sameParts": "parts"}


def search(q, method, budget, limit):
    if method == "retain":
        from .bridge import attempt

        if limit != 95:
            raise ValueError("symbolic bridges require the standard limit")
        return attempt(q, "route_cut", budget, None)
    if method in ("layoutStage", "similar", "similarFactor", "similarPeel"):
        from .witnesses import plan_first, similar

        if plan_first(q, budget):
            if limit != 95:
                raise ValueError("ranked constructions require the standard term limit")
            if method != "layoutStage":
                order = {
                    "similar": "stage",
                    "similarFactor": "factor",
                    "similarPeel": "peel",
                }[method]
                return similar(q, budget, order)
            return dict(cut(q, budget, limit, "stage"), branch="stage")
        return dict(search(q, "moving", budget, limit), branch="moving")
    if method in SHARED:
        from .predict import solve as guided

        strategy = SHARED[method]
        return guided([q], [strategy], budget, Symbolic(), limit)[0]["results"][
            strategy
        ]
    if method == "moving":
        if q.kind == "equal":
            return bidirectional(q, budget, limit, moving=True)
        method = "peel"
    if method in ORDERS:
        return cut(q, budget, limit, method)
    if method == "abstract":
        return abstract(q, budget, limit)
    if method == "portfolio":
        method = "regroup" if prefer_regroup(q, budget, limit) else "blend"
    if method == "regroup":
        return regroup(q, budget, limit)
    if method == "two":
        return bidirectional(q, budget, limit)
    if method in ("canonical", "context"):
        return solve(q, budget, limit, local=(method == "context"))
    start = q.start
    seen = {start}
    queue = [(0, 0, start, ())]
    goal = target(q) if method in ("align", "blend", "counts") else None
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
    methods = [
        "fifo",
        "match",
        "align",
        "canonical",
        "context",
        "two",
        "moving",
        "blend",
        "counts",
        "regroup",
        "portfolio",
        "abstract",
        "retain",
        *ORDERS,
        *SHARED,
        "layoutStage",
        "similar",
        "similarFactor",
        "similarPeel",
    ]
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("name")
    p.add_argument("--methods", choices=methods, nargs="+", default=methods)
    p.add_argument("--budget", type=int, default=32)
    p.add_argument("--limit", type=int, default=95)
    p.add_argument("--workers", type=int, default=6)
    launch(p.parse_args())
