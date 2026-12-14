"""Fresh equalities selected by a lower bound on *every* rewrite path.

The ordinary evaluation remains unchanged. This additional evaluation fixes
the same selected weights and primary controls before sampling anything. Only
the public expressions enter the filter. No candidate is tested by a solver.
"""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from v3.scale.trial import fingerprint
from .algebra import expanded
from .bounds import lower, validate
from .generate import load, partition, public, scramble
from .terms import SYMBOLS, Question, group, inverse

HERE = Path(__file__).parent
NAME = "minimumTest"
SEEDS = range(9500000, 9500032)
QUOTA = 4


def tree(rng, n, letters, p):
    if n == 1:
        return rng.choice(letters)
    i = rng.randrange(1, n)
    return (
        ("+" if rng.random() < p else "*")
        + tree(rng, i, letters, p)
        + tree(rng, n - i, letters, p)
    )


def interval(cost):
    if cost >= 20:
        return "at_least_20"
    if 14 <= cost <= 17:
        return "14_to_17"
    return None


def sample(arg):
    seed, reserved = arg
    rng = Random(seed)
    rows = []
    coverage = set(reserved)
    counts = Counter()
    stats = Counter()
    for _ in range(100000):
        stats["draws"] += 1
        n = rng.randint(26, 38)
        t = tree(
            rng, n, rng.sample(SYMBOLS, rng.randint(5, 16)), rng.uniform(0.05, 0.20)
        )
        if "+" not in t:
            continue
        try:
            poly = expanded(t)
        except OverflowError:
            continue
        if not (4 <= len(poly) <= 80 and sum(map(len, poly)) > 48):
            continue
        sig = group(t)
        if partition(sig) != "test" or sig in coverage:
            continue
        coverage.add(sig)
        stats["walks"] += 1
        length = rng.randint(40, 64)
        seq, undo = scramble(rng, Question("equal", t, t), length, 95)
        if len(undo) != length:
            continue
        if rng.randrange(2):
            q = Question("equal", seq[-1], t)
            path = list(reversed(undo))
        else:
            q = Question("equal", t, seq[-1])
            path = list(map(inverse, undo))
        bound = lower(q)
        k = sum(bound.values())
        panel = interval(k)
        if not panel or counts[panel] >= QUOTA:
            continue
        if (
            q.replay(path) != q.target
            or group(q.start) != sig
            or group(q.target) != sig
        ):
            raise ValueError("reference does not certify this group")
        validate(bound, path)
        counts[panel] += 1
        rows.append(
            dict(
                public(q), seed=seed, path=path, group=sig, panel=panel, required=bound
            )
        )
        if len(rows) == 2 * QUOTA:
            return rows, stats
    raise ValueError("insufficient samples for requested interval")


def generate(root, workers, manifest):
    data = root / "data"
    dst = data / (NAME + ".jsonl")
    if dst.exists() or dst.with_suffix(".json").exists():
        raise ValueError("existing supplemental evaluation")
    reserved = {
        r["group"] for s in ("test", "flatTest", "distantTest") for r in load(data, s)
    }
    reserved.update(group(q["start"]) for q in load(data, "named", visible=True))
    items = []
    stats = Counter()
    with ProcessPoolExecutor(workers) as pool:
        for subset, count in pool.map(sample, [(s, reserved) for s in SEEDS]):
            items.extend(subset)
            stats.update(count)
    n = 2 * QUOTA * len(SEEDS)
    if (
        len(items) != n
        or len({q["id"] for q in items}) != n
        or len({q["group"] for q in items}) != n
    ):
        raise ValueError("duplicate within new evaluation")
    write(dst, items)
    source = data / (NAME + ".public.jsonl")
    write(source, [public(Question(q["kind"], q["start"], q["target"])) for q in items])
    meta = dict(
        split="test",
        n=n,
        groups=n,
        previous=["test", "flatTest", "distantTest", "named"],
        count=stats,
        seed_range=[min(SEEDS), max(SEEDS)],
        per_panel_seed=QUOTA,
        cells=Counter(q["panel"] for q in items),
        required=Counter(sum(q["required"].values()) for q in items),
        lengths=Counter(len(q["path"]) for q in items),
        sha256=checksum(dst),
        public=checksum(source),
    )
    save(dst.with_suffix(".json"), meta)
    save(manifest, meta)
    print(meta, flush=True)


def comparison():
    base = HERE / "frozen.json"
    original = read(base)["spec"]
    panel = original["panels"]["primary"]
    trials = {
        k: dict(panel, split=NAME, cap=cap, batch=128)
        for k, cap in (("primary", 64), ("extra", 128))
    }
    return dict(
        track="rewrites",
        prefix="minimum",
        weights={"model": original["weights"]["model"]},
        policy_model=original["policy_model"],
        panels=trials,
        original_lock=fingerprint(base),
        bounds=fingerprint(HERE / "bounds.py"),
        generator=fingerprint(Path(__file__)),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("spec", type=Path)
    p.add_argument("manifest", type=Path)
    p.add_argument("--workers", type=int, default=5)
    a = p.parse_args()
    save(a.spec, comparison())
    generate(a.root, a.workers, a.manifest)
