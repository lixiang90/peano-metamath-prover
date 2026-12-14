"""Improve *training* demonstrations with a frozen solver, retaining every problem.

Reachability is inside the union of the two trajectories (and one move to
any admissible witness). We never take the shortest path on an unrestricted
graph, sample by success, or expose the reference trajectory to the solver.
"""

import argparse
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write, records
from .generate import load, partition, question
from .terms import advance, group, moves


def shorten(q, known, proposal):
    """Use the original on ties, and check every move of both inputs."""
    nodes = {q.start}
    for path in (known, proposal):
        if path is None:
            continue
        t = q.start
        for code in path:
            t = advance(t, code)
            nodes.add(t)
        if not q.done(t):
            raise ValueError("teacher did not reach a terminal state")
    if not known or q.done(q.start):
        raise ValueError("expected a nonterminal question")
    queue = deque([(q.start, ())])
    visited = {q.start}
    while queue:
        t, path = queue.popleft()
        if len(path) + 1 >= len(known):
            break
        for code, u in moves(t):
            if q.done(u):
                answer = [*path, code]
                if proposal is None or len(answer) >= len(proposal):
                    if proposal is not None and len(answer) == len(proposal):
                        return answer, "teacher"
                    return answer, "original_shortcut"
                return answer, "joint_shortcut"
            if u in nodes and u not in visited:
                queue.append((u, (*path, code)))
                visited.add(u)
    return known, "unchanged"


def check_train(row):
    q = question(row)
    if row["group"] != group(q.start) or partition(row["group"]) != "train":
        raise ValueError("cannot imitate on a reserved problem")
    return q


def enhance(batch):
    out = []
    stats = Counter()
    for r, proposed in batch:
        q = question(r)
        if proposed["id"] != r["id"]:
            raise ValueError("wrong trajectory")
        path = proposed["path"]
        best, source = shorten(q, r["path"], path)
        if group(q.replay(best)) != r["group"]:
            raise ValueError("changed polynomial group")
        if path:
            stats["teacher_solved"] += 1
            stats["teacher_steps"] += len(path)
            stats["teacher_strictly_shorter"] += len(path) < len(r["path"])
        stats["saved"] += len(r["path"]) - len(best)
        stats["original_steps"] += len(r["path"])
        stats["improved"] += best != r["path"]
        stats[source] += 1
        out.append(dict(r, path=best))
    return stats, out


def run(a):
    import torch

    from .network import load_policy
    from .predict import Inference, solve

    start = perf_counter()
    base = a.root / "data"
    meta = read(base / (a.source + ".json"))
    if meta["split"] != "train" or (base / (a.source + ".public.jsonl")).exists():
        raise ValueError("training panels only")
    rows = load(base, a.source)
    if a.take:
        rows = rows[: a.take]
    if (base / f"{a.name}.json").exists():
        raise ValueError("output exists")
    work = a.root / "imitation" / a.name
    work.mkdir(parents=True, exist_ok=True)
    spec = dict(
        input=meta["sha256"],
        weights=checksum(a.weights),
        source=a.source,
        budget=a.budget,
        method=a.method,
        batch=a.batch,
        n=len(rows),
    )
    file = work / "plan.json"
    if file.exists() and read(file) != spec:
        raise ValueError("cannot mix runs")
    save(file, spec)
    inputs = [check_train(r) for r in rows]
    torch.set_num_threads(2)
    model = Inference(load_policy(a.weights, a.device), torch.device(a.device))
    costs, stats, data = Counter(), Counter(), []
    files = {}
    with ProcessPoolExecutor(a.workers) as pool:
        waiting = deque()
        for j in range(0, len(rows), a.batch):
            part = work / f"{j:07d}.jsonl"
            batch = inputs[j : j + a.batch]
            if part.with_suffix(".json").exists():
                if read(part.with_suffix(".json"))["sha256"] != checksum(part):
                    raise ValueError("modified proposals")
                ans = records(part)
            else:
                pred = solve(batch, [a.method], a.budget, model)
                ans = [dict(id=r["id"], **r["results"][a.method]) for r in pred]
                write(part, ans)
                save(part.with_suffix(".json"), dict(sha256=checksum(part)))
            files[part.name] = checksum(part)
            for record in ans:
                if record["expanded"] > a.budget:
                    raise ValueError("overspent")
                costs["expanded"] += record["expanded"]
                costs["edges"] += record["edges"]
            waiting.append(
                pool.submit(enhance, list(zip(rows[j : j + a.batch], ans, strict=True)))
            )
            while waiting and (len(waiting) > a.workers or j + a.batch >= len(rows)):
                changed, results = waiting.popleft().result()
                stats.update(changed)
                data.extend(results)
            if j % (a.batch * 8) == 0 or j + a.batch >= len(rows):
                print(
                    j + len(batch),
                    len(data),
                    stats["teacher_solved"],
                    stats["improved"],
                    stats["saved"],
                    round(perf_counter() - start, 1),
                    flush=True,
                )
    if [r["id"] for r in rows] != [r["id"] for r in data]:
        raise ValueError("changed examples")
    dst = base / (a.name + ".jsonl")
    write(dst, data)
    save(work / "proposals.json", files)
    summary = dict(
        **spec,
        split="train",
        costs=costs,
        stats=stats,
        rewrites=sum(len(r["path"]) for r in data),
        groups=len({r["group"] for r in data}),
        lengths=Counter(len(r["path"]) for r in data),
        sha256=checksum(dst),
        proposals=checksum(work / "proposals.json"),
        seconds=round(perf_counter() - start, 2),
    )
    save(dst.with_suffix(".json"), summary)
    print(summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("source")
    p.add_argument("name")
    p.add_argument("--weights", type=Path, required=True)
    p.add_argument("--method", default="parts")
    p.add_argument("--device", default="cuda")
    p.add_argument("--batch", type=int, default=256)
    p.add_argument("--budget", type=int, default=32)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--take", type=int)
    run(p.parse_args())
