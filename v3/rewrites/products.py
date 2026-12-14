"""Fine-tune on the local factor permutations left after aligning sums.

Retain only training-partition monomials. No square inputs or saved
decisions from evaluations are used. Vary both the target bracketing
and whether the start is independent or sampled by an inverse walk.
"""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .algebra import combine
from .expansion import regroup
from .generate import partition, public, scramble, shorten
from .normalize import Plan
from .regroup import transform
from .terms import SYMBOLS, Question, advance, group, inverse


def simple(q, path):
    """Delete cycles, then bypass detours with checked single steps."""
    states = [q.start]
    positions = {q.start: 0}
    actions = []
    for code in path:
        t = advance(states[-1], code)
        if t in positions:
            j = positions[t]
            for u in states[j + 1 :]:
                positions.pop(u)
            del states[j + 1 :]
            del actions[j:]
        else:
            positions[t] = len(states)
            states.append(t)
            actions.append(code)
    if states[-1] != q.target:
        raise ValueError("teacher missed target")
    return shorten(q, states[::-1], actions[::-1], 95)


def demonstration(q):
    a, b = Plan(4096, 95), Plan(4096, 95)
    transform(a, q.start, q.target)
    transform(b, q.target, q.start)
    return min(
        simple(q, a.actions),
        simple(q, list(map(inverse, reversed(b.actions)))),
        key=len,
    )


def draw(job):
    seed, quota = job
    rng = Random(seed)
    rows = []
    for _ in range(quota * 50):
        variables = rng.sample(SYMBOLS, rng.randint(2, 12))
        left = rng.choices(variables, k=rng.randint(2, 10))
        right = (
            left
            if rng.randrange(3) == 0
            else rng.choices(variables, k=rng.randint(2, 10))
        )
        seq = left + right
        mode = rng.randrange(5)
        if mode < 3:
            goal = "*" + combine("*", sorted(left)) + combine("*", sorted(right))
        elif mode == 3:
            goal = combine("*", seq)
        else:
            goal = regroup(rng, "*", seq)
        key = group(goal)
        if partition(key) != "train":
            continue
        if rng.randrange(3) == 0:
            seed_q = Question("equal", goal, goal)
            states, undo = scramble(rng, seed_q, rng.randint(7, 32), 95)
            q = Question("equal", states[-1], goal)
            path = shorten(seed_q, states, undo, 95)
            name = "walk"
        else:
            q = Question("equal", regroup(rng, "*", seq), goal)
            if q.start == goal:
                continue
            path = demonstration(q)
            name = "independent"
        if len(path) < 4:
            continue
        if q.replay(path) != goal or group(q.start) != key:
            raise ValueError("wrong product")
        rows.append(dict(public(q), seed=seed, group=key, path=path, panel=name))
        if len(rows) == quota:
            return rows
    raise RuntimeError("insufficient products")


def generate(root, name, workers, count, quota):
    file = root / "data" / (name + ".jsonl")
    if file.exists():
        raise FileExistsError(file)
    seen = set()
    rows = []
    start = 10800000
    with ProcessPoolExecutor(workers) as pool:
        jobs = [(i, quota) for i in range(start, start + count)]
        for i, batch in enumerate(pool.map(draw, jobs), 1):
            for row in batch:
                if row["id"] not in seen:
                    seen.add(row["id"])
                    rows.append(row)
            if i % 8 == 0:
                print(i, len(rows), flush=True)
    write(file, rows)
    header = dict(
        n=len(rows),
        split="train",
        groups=len({r["group"] for r in rows}),
        seed=start,
        count=count,
        quota=quota,
        sha256=checksum(file),
        actions=sum(len(r["path"]) for r in rows),
        panels=Counter(r["panel"] for r in rows),
    )
    print(header)
    save(file.with_suffix(".json"), header)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--name", default="productWalk")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--count", type=int, default=64)
    p.add_argument("--quota", type=int, default=1024)
    a = p.parse_args()
    generate(a.root, a.name, a.workers, a.count, a.quota)
