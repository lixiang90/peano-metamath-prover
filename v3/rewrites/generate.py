"""Sample equations and latent witnesses by reversible random walks on PA+ terms."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records, write
from .terms import KINDS, SYMBOLS, Question, group, inverse, moves

PANELS = {"train": (3, 9, 2, 16), "regular": (5, 8, 6, 14), "wide": (9, 12, 12, 22)}


def partition(group_id):
    """Reserve an entire variable-renaming-invariant polynomial class."""
    return (("train",) * 8 + ("dev", "test"))[int(group_id[:12], 16) % 10]


def tree(rng, n, letters):
    if n == 1:
        return rng.choice(letters)
    i = rng.randrange(1, n)
    return rng.choice("+*") + tree(rng, i, letters) + tree(rng, n - i, letters)


def seed_goal(rng, kind, size):
    letters = rng.sample(SYMBOLS, rng.randint(2, min(9, size + 1)))
    if kind == "equal":
        t = tree(rng, size + rng.randint(2, 5), letters)
        return Question(kind, t, t), None
    w = tree(rng, size, letters)
    if kind == "divides":
        d = tree(rng, rng.randint(2, size), letters)
        return Question(kind, "*" + d + w, d), w
    return Question(kind, ("+" if kind == "even" else "*") + w + w), w


def scramble(rng, seed, distance, limit):
    # Keep a simple path and allow moves anywhere. Vary the chance of
    # multiplication expanding into a sum rather than fix a normal form.
    states = [seed.start]
    history = {seed.start: 0}
    reverse = []
    prefer = rng.choice([1.0, 2.0, 4.0])
    for i in range(distance):
        options = []
        weights = []
        for code, target in moves(states[-1], limit):
            if target in history or seed.done(target):
                continue
            j = code % 10
            options.append((code, target))
            weight = prefer if j in (6, 8) else 1.0
            weights.append(weight * (1.4 if code // 10 < 3 else 1.0))
        if not options:
            break
        code, target = rng.choices(options, weights)[0]
        history[target] = i + 1
        states.append(target)
        reverse.append(inverse(code))
    return states, reverse


def shorten(seed, states, reverse, limit):
    """Remove detours when the walk has a chord, retaining a checked witness."""
    index = {t: i for i, t in enumerate(states)}
    i = len(reverse)
    out = []
    while i:
        parent = i - 1
        action = reverse[parent]
        valid = False
        for code, u in moves(states[i], limit):
            if code == reverse[i - 1] and u == states[i - 1]:
                valid = True
            if seed.done(u):
                parent, action = 0, code
                break
            if index.get(u, i) < parent:
                parent, action = index[u], code
        if parent and not valid:
            raise ValueError("non-invertible move")
        out.append(action)
        i = parent
    return out


def public(q):
    return {"kind": q.kind, "start": q.start, "target": q.target, "id": q.key()}


def question(row):
    q = Question(row["kind"], row["start"], row["target"])
    if q.key() != row["id"]:
        raise ValueError("altered task")
    return q


def draw(rng, panel, kind, split, seen, blocked, stats):
    small, large, short, long = PANELS[panel]
    limit = 63 if panel != "wide" else 85
    for _ in range(30000):
        stats["attempts"] += 1
        seed, hidden = seed_goal(rng, kind, rng.randint(small, large))
        try:
            tag = group(seed.start)
        except OverflowError:
            continue
        if partition(tag) != split or tag in blocked:
            continue
        distance = rng.randint(short, long)
        states, reverse = scramble(rng, seed, distance, limit)
        if len(reverse) < short:
            continue
        # A literal occurrence of a term in Polish notation is a complete
        # subtree. The held-out goals do not contain the original witness.
        if hidden and panel != "train" and hidden in states[-1]:
            continue
        q = Question(kind, states[-1], seed.target)
        row = public(q)
        if row["id"] in seen:
            continue
        path = shorten(seed, states, reverse, limit)
        if len(path) < short or len(set(a % 10 for a in path)) < min(3, short):
            continue
        final = q.replay(path, limit)
        if group(q.start) != tag or group(final) != tag:
            raise ValueError("rewrite changed the polynomial class")
        stats["length"] += len(path)
        stats["accepted"] += 1
        return dict(row, group=tag, path=path, panel=panel)
    raise ValueError(f"low acceptance rate in {panel} / {kind}")


def build(job):
    split, seed, n, directory, train_panel = job
    path = directory / f"{seed}.jsonl"
    if path.with_suffix(".json").is_file():
        header = read(path.with_suffix(".json"))
        if header["sha256"] != checksum(path):
            raise ValueError("changed output shard")
        return header
    rng = Random(f"pa-rewrite/{split}/{seed}")
    seen, blocked = set(), set()
    rows = []
    stats = Counter()
    panels = [train_panel] if split == "train" else ["regular", "wide"]
    for _ in range(n):
        for panel in panels:
            for kind in KINDS:
                row = draw(rng, panel, kind, split, seen, blocked, stats)
                row["seed"] = seed
                seen.add(row["id"])
                if split != "train":
                    blocked.add(row["group"])
                rows.append(row)
    write(path, rows)
    header = {"sha256": checksum(path), "seed": seed, "stats": stats}
    save(path.with_suffix(".json"), header)
    return header


def generate(out, split, start, count, size, workers, train_panel="train"):
    out.mkdir(parents=True, exist_ok=True)
    plan = dict(split=split, seed=start, count=count, size=size, panels=list(PANELS))
    if train_panel != "train":
        if split != "train" or train_panel not in PANELS:
            raise ValueError("only the training curriculum can change")
        plan.update(train_panel=train_panel, ranges=list(PANELS[train_panel]))
    if (out / "plan.json").exists() and read(out / "plan.json") != plan:
        raise ValueError("mismatched sampling settings")
    save(out / "plan.json", plan)
    jobs = [
        (split, seed, size, out, train_panel) for seed in range(start, start + count)
    ]
    stats, shards = Counter(), {}
    with ProcessPoolExecutor(workers) as pool:
        for i, header in enumerate(pool.map(build, jobs), 1):
            shards[str(header["seed"])] = header["sha256"]
            stats.update(header["stats"])
            if i % 8 == 0 or i == count:
                print(out, i, count, dict(stats), flush=True)
    save(
        out / "manifest.json",
        {"plan": checksum(out / "plan.json"), "parts": shards, "stats": stats},
    )


def read_shards(out):
    plan = read(out / "plan.json")
    manifest = read(out / "manifest.json")
    if manifest["plan"] != checksum(out / "plan.json"):
        raise ValueError("changed sampler")
    for i in range(plan["seed"], plan["seed"] + plan["count"]):
        file = out / f"{i}.jsonl"
        if manifest["parts"][str(i)] != checksum(file):
            raise ValueError("changed tasks or labels")
        for row in records(file):
            if row["seed"] != i or partition(row["group"]) != plan["split"]:
                raise ValueError("wrong partition")
            yield row


def assemble(root, name, source, per_cell=None, previous=(), *, exclude_named=False):
    data = root / "data"
    data.mkdir(parents=True, exist_ok=True)
    split = read(source / "plan.json")["split"]
    if (data / f"{name}.json").exists() or (split != "train" and not per_cell):
        raise ValueError("use a new output and specify held-out counts")
    blocked = set()
    ids = set()
    reserved = set()
    for tag in previous:
        for old in load(data, tag):
            ids.add(old["id"])
            if split != "train":
                reserved.add(old["group"])
    if exclude_named:
        reserved.update(group(q["start"]) for q in load(data, "named", visible=True))
    rows, count = [], Counter()
    for row in read_shards(source):
        cell = row["kind"] + "/" + row["panel"]
        tag = row["group"]
        if row["id"] in ids or (per_cell and count[cell] >= per_cell):
            continue
        if split != "train" and (tag in blocked or tag in reserved):
            continue
        rows.append(row)
        count[cell] += 1
        blocked.add(tag)
        ids.add(row["id"])
    if per_cell and (len(rows) != per_cell * 8 or set(count.values()) != {per_cell}):
        raise ValueError(f"insufficient distinct groups: {count}")
    dst = data / (name + ".jsonl")
    write(dst, rows)
    info = {
        "manifest": checksum(source / "manifest.json"),
        "split": split,
        "n": len(rows),
        "groups": len(blocked),
        "previous": list(previous),
        "cells": count,
        "rewrites": sum(len(r["path"]) for r in rows),
        "lengths": Counter(len(r["path"]) for r in rows),
        "sha256": checksum(dst),
    }
    if split != "train":
        path = data / (name + ".public.jsonl")
        write(path, (public(question(row)) for row in rows))
        info["public"] = checksum(path)
    save(data / (name + ".json"), info)
    print(info)


def load(folder, name, visible=False):
    path = folder / (name + (".public" if visible else "") + ".jsonl")
    info = read(folder / (name + ".json"))
    if checksum(path) != info["public" if visible else "sha256"]:
        raise ValueError("changed data")
    result = records(path)
    if len(result) != info["n"]:
        raise ValueError("incomplete panel")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("split", choices=["train", "dev", "test"])
    p.add_argument("--start", type=int, required=True)
    p.add_argument("--count", type=int, required=True)
    p.add_argument("--size", type=int, default=64)
    p.add_argument("--workers", type=int, default=5)
    p.add_argument("--train-panel", choices=list(PANELS), default="train")
    p.add_argument("--per-cell", type=int)
    p.add_argument("--previous", nargs="*", default=[])
    a = p.parse_args()
    source = a.root / "graphs" / a.name
    if min(a.start, a.count, a.size, a.workers) < 1:
        p.error("require positive shard settings")
    generate(source, a.split, a.start, a.count, a.size, a.workers, a.train_panel)
    assemble(a.root, a.name, source, a.per_cell, a.previous)
