"""Fresh train and test groups for the long-equation transfer experiment.

Use ordinary random walks on training polynomials only. Both training arms
share every equality and step. They differ in which endpoint is being
rewritten and which endpoint it is expected to reach at that step.
"""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .algebra import expanded
from .bounds import lower, validate
from .generate import load, partition, public, question, scramble
from .longer import sample
from .minimum import tree
from .roots import exclusions
from .terms import Question, SYMBOLS, group, inverse

HERE = Path(__file__).parent
TRAIN = "extendedWalk"
TEST = "extendedTest"
TSEEDS = range(11700000, 11700064)
HELD = range(11800000, 11800032)


def build(seed):
    rng = Random(seed)
    rows = []
    seen = set()
    for _ in range(50000):
        t = tree(
            rng,
            rng.randint(40, 48),
            rng.sample(SYMBOLS, rng.randint(9, 16)),
            rng.uniform(0.04, 0.14),
        )
        if "+" not in t:
            continue
        try:
            poly = expanded(t)
        except OverflowError:
            continue
        if not (4 <= len(poly) <= 56 and sum(map(len, poly)) > 48):
            continue
        tag = group(t)
        if tag in seen or partition(tag) != "train":
            continue
        seen.add(tag)
        n = rng.randint(96, 160)
        seq, undo = scramble(rng, Question("equal", t, t), n, 95)
        if len(undo) != n:
            continue
        if rng.randrange(2):
            q = Question("equal", seq[-1], t)
            path = list(reversed(undo))
        else:
            q = Question("equal", t, seq[-1])
            path = list(map(inverse, undo))
        bound = lower(q)
        if sum(bound.values()) < 25:
            continue
        validate(bound, path)
        rows.append(
            dict(
                public(q),
                seed=seed,
                path=path,
                group=tag,
                required=bound,
                panel="extended",
            )
        )
        if len(rows) == 128:
            return rows
    raise ValueError("insufficient training data")


def store(folder, name, split, rows, seeds, previous):
    path = folder / (name + ".jsonl")
    if path.exists() or path.with_suffix(".json").exists():
        raise FileExistsError(path)
    n = len(rows)
    if (
        len({r["group"] for r in rows}) != n
        or len({r["id"] for r in rows}) != n
        or any(partition(r["group"]) != split for r in rows)
    ):
        raise ValueError("cross-split or duplicated examples")
    write(path, rows)
    info = dict(
        split=split,
        n=n,
        seed_range=[min(seeds), max(seeds)],
        sha256=checksum(path),
        actions=sum(len(r["path"]) for r in rows),
        previous=previous,
        lower=Counter(sum(r["required"].values()) for r in rows),
        panels=Counter(r["panel"] for r in rows),
    )
    if split == "test":
        obs = folder / (name + ".public.jsonl")
        write(obs, [public(question(r)) for r in rows])
        info["public"] = checksum(obs)
    save(path.with_suffix(".json"), info)
    print(name, n, info["actions"], flush=True)
    return info


def generate(root, workers, out):
    if out.exists():
        raise FileExistsError(out)
    folder = root / "data"
    prior, reserved = exclusions(folder, "test")
    for name in ("limitTest", "longerTest"):
        reserved.update(group(q["start"]) for q in load(folder, name, visible=True))
    with ProcessPoolExecutor(workers) as pool:
        items = []
        for rows, _ in pool.map(sample, [(s, reserved) for s in HELD]):
            items.extend(rows)
        test = store(
            folder,
            TEST,
            "test",
            items,
            HELD,
            prior + ["named", "limitTest", "longerTest"],
        )
        by_key = {}
        for i, batch in enumerate(pool.map(build, TSEEDS), 1):
            for r in batch:
                by_key.setdefault(r["group"], r)
            if i % 16 == 0:
                print("training groups", len(by_key), flush=True)
    train = store(folder, TRAIN, "train", list(by_key.values()), TSEEDS, [])
    save(out, {TRAIN: train, TEST: test})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--workers", type=int, default=7)
    p.add_argument("--out", type=Path, default=HERE / "extend_data.json")
    a = p.parse_args()
    generate(a.root, a.workers, a.out)
