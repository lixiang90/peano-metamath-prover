"""Sample training-only partial and full polynomial expansions with AC permutations."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from .algebra import expanded
from .expansion import regroup, square_seed
from .generate import assemble, partition, public, seed_goal
from .normalize import Plan, Exhausted, flatten
from .regroup import transform
from .terms import KINDS, Question, advance, group, moves


def shuffled(rng, t):
    if len(t) == 1:
        return t
    op = t[0]
    return regroup(rng, op, [shuffled(rng, a) for a in flatten(t, op)])


def partial(rng, term):
    for _ in range(rng.randint(1, 12)):
        choices = [y for c, y in moves(term, 87) if c % 10 in (6, 8)]
        if not choices:
            break
        term = rng.choice(choices)
    return shuffled(rng, term)


def sample(rng, kind, mode, stats):
    for _ in range(5000):
        stats["draws"] += 1
        goal, _ = (
            square_seed(rng)
            if kind == "square" and mode == "full"
            else seed_goal(rng, kind, rng.randint(4, 11))
        )
        try:
            poly = expanded(goal.start)
        except OverflowError:
            continue
        if mode == "full" and (
            not 3 <= len(poly) <= 16 or not 8 <= sum(map(len, poly)) <= 47
        ):
            continue
        sig = group(goal.start)
        if partition(sig) != "train":
            continue
        if mode == "full":
            start = regroup(rng, "+", [regroup(rng, "*", m) for m in poly])
        else:
            start = partial(rng, goal.start)
        q = Question(kind, start, goal.target)
        if q.done(start):
            continue
        if group(start) != sig:
            raise ValueError("changed the group")
        # The hidden original is used only for training trajectories.
        plan = Plan(180, 95)
        try:
            transform(plan, q.start, goal.start)
        except Exhausted:
            stats["exhausted"] += 1
            continue
        term = start
        for i, code in enumerate(plan.actions, 1):
            try:
                term = advance(term, code)
            except ValueError:
                if code % 10 not in (6, 8):
                    raise
                advance(term, code, 192)
                stats["overlong"] += 1
                break
            if q.done(term):
                stats[mode] += 1
                stats["rewrites"] += i
                return dict(public(q), group=sig, panel=mode, path=plan.actions[:i])
        else:
            raise ValueError("incorrect constructive certificate")
    raise ValueError("not enough samples")


def build(job):
    path, number, size = job
    if path.with_suffix(".json").exists():
        record = read(path.with_suffix(".json"))
        if checksum(path) != record["sha256"]:
            raise ValueError("corrupt part")
        return record
    rng = Random(f"ac-training/{number}")
    rows, stats = [], Counter()
    for i in range(size):
        for kind in KINDS:
            row = sample(rng, kind, "full" if i % 2 == 0 else "partial", stats)
            rows.append(dict(row, seed=number))
    write(path, rows)
    record = {"sha256": checksum(path), "stats": stats, "seed": number}
    save(path.with_suffix(".json"), record)
    return record


def generate(root, name, seed, count, size, workers, previous):
    folder = root / "graphs" / name
    folder.mkdir(parents=True, exist_ok=True)
    cfg = dict(seed=seed, count=count, size=size, split="train", sampler="ac-v1")
    dest = folder / "plan.json"
    if dest.exists() and read(dest) != cfg:
        raise ValueError("sampling configuration changed")
    save(dest, cfg)
    jobs = [(folder / f"{i}.jsonl", i, size) for i in range(seed, seed + count)]
    stats, parts = Counter(), {}
    with ProcessPoolExecutor(workers) as pool:
        for i, x in enumerate(pool.map(build, jobs), 1):
            stats.update(x["stats"])
            parts[str(x["seed"])] = x["sha256"]
            if i % 8 == 0 or i == count:
                print(i, count, dict(stats), flush=True)
    save(folder / "manifest.json", dict(plan=checksum(dest), parts=parts, stats=stats))
    assemble(root, name, folder, previous=previous)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("--start", type=int, default=7800000)
    p.add_argument("--count", type=int, default=128)
    p.add_argument("--size", type=int, default=160)
    p.add_argument("--workers", type=int, default=7)
    p.add_argument("--previous", nargs="+", default=["raw", "broad"])
    a = p.parse_args()
    generate(a.root, a.name, a.start, a.count, a.size, a.workers, a.previous)
