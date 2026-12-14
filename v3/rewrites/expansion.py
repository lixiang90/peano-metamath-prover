"""An independent generator: render expanded shuffled monomials, without a walk."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .algebra import expanded
from .generate import load, partition, public, seed_goal
from .normalize import Plan, full
from .terms import KINDS, SYMBOLS, Question, advance, group, inverse


def regroup(rng, op, items):
    items = list(items)
    rng.shuffle(items)
    while len(items) > 1:
        i = rng.randrange(len(items) - 1)
        items[i : i + 2] = [op + items[i] + items[i + 1]]
    return items[0]


def certificate(q, destination):
    """Produce a reference independently of the evaluation budget, after selection."""
    plan = Plan(100000, 95)
    full(plan, q.start, 0)
    mark = len(plan.actions)
    full(plan, destination, 0)
    path = plan.actions[:mark] + list(map(inverse, reversed(plan.actions[mark:])))
    t = q.start
    for i, action in enumerate(path, 1):
        t = advance(t, action)
        if q.done(t):
            return path[:i]
    raise ValueError("missing constructed proof")


def square_seed(rng):
    # With 95 tokens, a square with two monomials in its root can use
    # eleven factor occurrences. Three monomials allow only seven.
    k = rng.choice([2, 2, 2, 3])
    n = rng.randint(6, 47 // (2 * k))
    letters = rng.sample(SYMBOLS, rng.randint(2, n))
    bounds = [0, *sorted(rng.sample(range(1, n), k - 1)), n]
    terms = [
        regroup(rng, "*", rng.choices(letters, k=b - a))
        for a, b in zip(bounds, bounds[1:])
    ]
    root = regroup(rng, "+", terms)
    return Question("square", "*" + root + root), root


def example(rng, split, kind, blocked, stats):
    for _ in range(300000):
        stats["draws"] += 1
        goal, hidden = (
            square_seed(rng)
            if kind == "square"
            else seed_goal(rng, kind, rng.randint(4, 10))
        )
        try:
            poly = expanded(goal.start)
        except OverflowError:
            continue
        leaves = sum(map(len, poly))
        if not 4 <= len(poly) <= 14 or not 10 <= leaves <= 47:
            continue
        signature = group(goal.start)
        if partition(signature) != split or signature in blocked:
            continue
        source = regroup(rng, "+", [regroup(rng, "*", m) for m in poly])
        q = Question(kind, source, goal.target)
        if q.done(source) or hidden and hidden in source:
            continue
        if signature != group(source):
            raise ValueError("rendering changed the polynomial")
        # Do not reject by any solver's outcome or path length.
        path = certificate(q, goal.start)
        blocked.add(signature)
        stats["length"] += len(path)
        return dict(
            public(q),
            group=signature,
            panel="expanded",
            path=path,
            monomials=len(poly),
            leaves=leaves,
        )
    raise ValueError(f"no more {kind} examples in {split}")


def publish(root, name, split, seed, count):
    if split not in ("dev", "test") or count <= 0 or count % 8:
        raise ValueError("positive held-out count divisible by eight required")
    dest = root / "data"
    if (dest / f"{name}.json").exists():
        raise ValueError("choose a new destination")
    prior = load(dest, split)
    blocked = {q["group"] for q in prior}
    stats = Counter()
    samples = []
    for step in range(count // 8):
        number = seed + step
        rng = Random(f"pa-expanded/{split}/{number}")
        for _ in range(8):
            for kind in KINDS:
                row = example(rng, split, kind, blocked, stats)
                samples.append(dict(row, seed=number))
        if step % 8 == 7:
            print(name, len(samples), dict(stats), flush=True)
    data = dest / f"{name}.jsonl"
    visible = dest / f"{name}.public.jsonl"
    write(data, samples)
    write(
        visible, ({k: r[k] for k in ("kind", "start", "target", "id")} for r in samples)
    )
    info = dict(
        n=len(samples),
        split=split,
        panel="expanded",
        per_kind=count,
        first_seed=seed,
        held_out_from=checksum(dest / f"{split}.jsonl"),
        stats=stats,
        sha256=checksum(data),
        public=checksum(visible),
        by_kind=Counter(q["kind"] for q in samples),
        length_max=max(len(q["path"]) for q in samples),
        length_min=min(len(q["path"]) for q in samples),
    )
    save(dest / f"{name}.json", info)
    print(info)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("split", choices=["dev", "test"])
    p.add_argument("--start", type=int, required=True)
    p.add_argument("--count", type=int, required=True)
    a = p.parse_args()
    publish(a.root, a.name, a.split, a.start, a.count)
