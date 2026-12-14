"""A separate challenge with fully distributed squares and no random-walk clues."""

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from v3.generic.transfer import read
from .expansion import example, regroup
from .algebra import combine, expanded
from .normalize import Plan
from .regroup import transform
from .generate import load, public, question, partition
from .terms import group, SYMBOLS, Question, advance

DEFINITION = {"rootDev": ("dev", 10400000, 16)}
WIDE = {"limitDev": ("dev", 10600000, 12), "limitTest": ("test", 10700000, 40)}


def partition_shapes(k, n):
    """All allocations of k monomial powers to variables, up to renaming."""
    # Positive-weight vectors in nondecreasing order enumerate multisets.
    choices = sorted(
        [v for v in product(range(n + 1), repeat=k) if 0 < sum(v) <= n], key=sum
    )
    shapes = {}

    def walk(vectors, first, remaining):
        if not remaining:
            letters = [
                "".join(letter * count for letter, count in zip(SYMBOLS, col))
                for col in zip(*vectors)
            ]
            if all(letters):
                term = combine("+", [combine("*", s) for s in letters])
                sig = group("*" + term + term)
                shapes.setdefault(sig, tuple(letters))
            return
        for index in range(first, len(choices)):
            v = choices[index]
            if sum(v) > remaining:
                break
            walk(vectors + [v], index, remaining - sum(v))

    walk([], 0, n)
    return shapes


def exclusions(folder, split):
    excluded = [split] + [
        prefix + split.title() for prefix in ("flat", "distant", "practice")
    ]
    if split == "test":
        excluded.append("minimumTest")
    blocked = {r["group"] for key in excluded for r in load(folder, key)}
    blocked.update(group(q["start"]) for q in load(folder, "named", visible=True))
    return excluded, blocked


def render(rng, sig, row):
    letters = list(SYMBOLS)
    rng.shuffle(letters)
    rename = str.maketrans(SYMBOLS, "".join(letters))
    root = regroup(
        rng, "+", [regroup(rng, "*", term.translate(rename)) for term in row]
    )
    goal = "*" + root + root
    if group(goal) != sig:
        raise ValueError("wrong polynomial")
    for _ in range(256):
        t = regroup(rng, "+", [regroup(rng, "*", m) for m in expanded(goal)])
        if root not in t:
            break
    else:
        raise ValueError("could not hide the root")
    q = Question("square", t)
    proof = Plan(100000, 95)
    transform(proof, t, goal)
    u = t
    for i, action in enumerate(proof.actions, 1):
        u = advance(u, action)
        if q.done(u):
            return dict(
                public(q),
                path=proof.actions[:i],
                group=sig,
                leaves=48,
                monomials=len(row) ** 2,
                panel="two_terms" if len(row) == 2 else "three_terms",
            )
    raise ValueError("failed to prove the sampled problem")


def budgeted(root, tag, catalog):
    folder = root / "data"
    split, seed, count = WIDE[tag]
    excluded, blocked = exclusions(folder, split)
    data = folder / (tag + ".jsonl")
    if data.exists():
        raise ValueError("existing split")
    rng = Random(seed)
    keys = {
        k: sorted(t for t in d if partition(t) == split and t not in blocked)
        for k, d in catalog.items()
    }
    available = {k: len(v) for k, v in keys.items()}
    for candidates in keys.values():
        rng.shuffle(candidates)
    rows = []
    for key in range(seed, seed + count):
        renderer = Random("full-width-square-" + str(key))
        for k in [2] * 7 + [3]:
            sig = keys[k].pop()
            row = render(renderer, sig, catalog[k][sig])
            if len(row["start"]) != 95 or group(row["start"]) != sig or sig in blocked:
                raise ValueError("different size, polynomial or duplicate")
            blocked.add(sig)
            rows.append(dict(row, seed=key))
    visible = folder / (tag + ".public.jsonl")
    write(data, rows)
    write(visible, (public(question(r)) for r in rows))
    info = dict(
        split=split,
        start=seed,
        seeds=count,
        n=len(rows),
        excluded=excluded,
        available=available,
        monomials=Counter(r["monomials"] for r in rows),
        actions=sum(len(r["path"]) for r in rows),
        sha256=checksum(data),
        public=checksum(visible),
    )
    save(data.with_suffix(".json"), info)
    print(tag, info, flush=True)
    return info


def sample(root, tag):
    folder = root / "data"
    split, start, seeds = DEFINITION[tag]
    data = folder / (tag + ".jsonl")
    if data.exists():
        raise ValueError("existing split")
    excluded, blocked = exclusions(folder, split)
    initial = len(blocked)
    stats = Counter()
    rows = []
    for seed in range(start, start + seeds):
        rng = Random(f"expanded-roots/{seed}")
        for _ in range(8):
            row = example(rng, split, "square", blocked, stats)
            rows.append(
                dict(
                    row,
                    seed=seed,
                    panel="two_terms" if row["monomials"] == 4 else "three_terms",
                )
            )
        if (seed + 1) % 8 == 0:
            print(tag, len(rows), stats, flush=True)
    if len(blocked) - initial != len(rows) or len(set(r["id"] for r in rows)) != len(
        rows
    ):
        raise ValueError("repeated polynomial or statement")
    visible = folder / (tag + ".public.jsonl")
    write(data, rows)
    write(visible, (public(question(row)) for row in rows))
    info = dict(
        split=split,
        start=start,
        seeds=seeds,
        n=len(rows),
        excluded=excluded,
        excluded_groups=initial,
        size=Counter(r["leaves"] for r in rows),
        monomials=Counter(r["monomials"] for r in rows),
        stats=stats,
        sha256=checksum(data),
        public=checksum(visible),
    )
    save(data.with_suffix(".json"), info)
    return info


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("report", type=Path)
    a = p.parse_args()
    catalog = {2: partition_shapes(2, 12), 3: partition_shapes(3, 8)}
    _, used = exclusions(a.root / "data", "test")
    left = {
        k: len(
            {
                sig
                for n in range(6, 1 + 47 // (2 * k))
                for sig in partition_shapes(k, n)
                if partition(sig) == "test" and sig not in used
            }
        )
        for k in (2, 3)
    }
    print("old test availability", left, flush=True)
    results = dict(original_remaining=left)
    for k in [*DEFINITION, *WIDE]:
        path = a.root / "data" / (k + ".json")
        results[k] = (
            read(path)
            if path.exists()
            else (
                sample(a.root, k) if k in DEFINITION else budgeted(a.root, k, catalog)
            )
        )
    save(a.report, results)
