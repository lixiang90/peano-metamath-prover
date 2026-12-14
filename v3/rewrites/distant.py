"""Long public PA problems too large for a fully distributed intermediate.

One panel extends a single walk. The other hides a shared expression by walking
independently on two branches, assembling both paths into a checked witness.
"""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from .algebra import expanded
from .generate import assemble, partition, public, scramble, seed_goal, shorten
from .terms import KINDS, Question, advance, group, inverse, parts

PANELS = ("large", "fork")


def walk(t, rng, lo, hi, limit):
    seq, undo = scramble(rng, Question("equal", t, t), rng.randint(lo, hi), limit)
    return seq[-1], list(reversed(undo))


def fork(rng, seed, w):
    """Independent trajectories. Only the resulting task is shown to a solver."""
    if seed.kind == "equal":
        start, back = walk(seed.start, rng, 13, 22, 95)
        goal, other = walk(seed.start, rng, 13, 22, 95)
        return Question("equal", start, goal), back + list(
            map(inverse, reversed(other))
        )
    if seed.kind == "divides":
        start, back = walk(seed.start, rng, 14, 24, 95)
        goal, other = walk(seed.target, rng, 11, 20, 94 - len(w))
        return Question("divides", start, goal), back + [
            inverse(code) + 10 for code in reversed(other)
        ]
    x, back = walk(w, rng, 9, 17, 47)
    y, other = walk(w, rng, 9, 17, 47)
    start, stem = walk(seed.start[0] + x + y, rng, 6, 12, 95)
    # Restore each branch to the common ancestor. Offsets change after the first.
    return Question(seed.kind, start), [
        *stem,
        *(10 + a for a in back),
        *(10 * (1 + len(w)) + a for a in other),
    ]


def prune(q, path):
    t = q.start
    index = {t: 0}
    states = [t]
    out = []
    for a in path:
        t = advance(t, a)
        if t in index:
            i = index[t]
            for y in states[i + 1 :]:
                del index[y]
            del states[i + 1 :]
            del out[i:]
        else:
            index[t] = len(states)
            states.append(t)
            out.append(a)
        if q.done(t):
            return out
    raise ValueError("walks do not meet")


def sample(rng, kind, panel, split, stats):
    for _ in range(20000):
        stats["draws"] += 1
        n = rng.randint(13, 19) if panel == "large" else rng.randint(9, 15)
        seed, hidden = seed_goal(rng, kind, n)
        if panel == "fork" and kind == "divides" and len(seed.target) < 11:
            continue
        try:
            poly = expanded(seed.start)
        except OverflowError:
            continue
        if sum(map(len, poly)) <= 48:
            continue
        sig = group(seed.start)
        if partition(sig) != split:
            continue
        if panel == "fork":
            q, path = fork(rng, seed, hidden)
            if q.done(q.start):
                continue
            path = prune(q, path)
        else:
            seq, undo = scramble(rng, seed, rng.randint(24, 40), 95)
            q = Question(kind, seq[-1], seed.target)
            path = shorten(seed, seq, undo, 95)
        if (
            len(path) < 24
            or len({v % 10 for v in path}) < 4
            or (hidden and hidden in q.start)
        ):
            continue
        final = q.replay(path)
        if group(q.start) != sig or group(final) != sig:
            raise ValueError("changed polynomial")
        if hidden and kind in ("even", "square") and parts(final)[0] in q.start:
            continue
        stats["length"] += len(path)
        stats[panel] += 1
        return dict(public(q), group=sig, panel=panel, path=path)
    raise ValueError(f"low yield for {kind} {panel}")


def shard(job):
    folder, split, seed, n = job
    path = folder / f"{seed}.jsonl"
    header = path.with_suffix(".json")
    if header.exists():
        meta = read(header)
        if meta["sha256"] != checksum(path):
            raise ValueError("changed shard")
        return meta
    rng = Random(f"distant/{split}/{seed}")
    stats = Counter()
    rows = []
    for _ in range(n):
        for panel in PANELS:
            for kind in KINDS:
                rows.append(dict(sample(rng, kind, panel, split, stats), seed=seed))
    write(path, rows)
    meta = dict(seed=seed, stats=stats, sha256=checksum(path))
    save(header, meta)
    return meta


def generate(a):
    folder = a.root / "graphs" / a.name
    folder.mkdir(parents=True, exist_ok=True)
    cfg = dict(
        split=a.split,
        seed=a.start,
        count=a.count,
        size=a.size,
        panels=list(PANELS),
        sampler="distant-v1",
    )
    spec = folder / "plan.json"
    if spec.exists() and read(spec) != cfg:
        raise ValueError("choose a different directory")
    save(spec, cfg)
    jobs = [(folder, a.split, i, a.size) for i in range(a.start, a.start + a.count)]
    stats, parts = Counter(), {}
    with ProcessPoolExecutor(a.workers) as pool:
        for i, meta in enumerate(pool.map(shard, jobs), 1):
            parts[str(meta["seed"])] = meta["sha256"]
            stats.update(meta["stats"])
            if i % 8 == 0 or i == a.count:
                print(i, a.count, dict(stats), flush=True)
    save(folder / "manifest.json", dict(plan=checksum(spec), parts=parts, stats=stats))
    if a.split == "train":
        if a.per_cell:
            raise ValueError("unexpected training quota")
        old = ["raw", "broad", "dense"]
    else:
        old = [a.split, "flatDev" if a.split == "dev" else "flatTest"]
    assemble(a.root, a.name, folder, a.per_cell, old, exclude_named=a.split != "train")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("split", choices=["train", "dev", "test"])
    p.add_argument("--start", required=True, type=int)
    p.add_argument("--count", required=True, type=int)
    p.add_argument("--size", type=int, default=8)
    p.add_argument("--per-cell", type=int)
    p.add_argument("--workers", type=int, default=8)
    generate(p.parse_args())
