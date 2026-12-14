"""Length extrapolation with an unconditional lower bound in the ten-law game.

Choose the original-order checkpoint from the preceding long-equation study.
Freeze all checkpoints, budgets and methods without running a solver on this
new split. Sample by the provable lower bound, never by model success.
"""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
import argparse

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from v3.scale.trial import fingerprint, freeze, jobs
from .algebra import expanded
from .bounds import lower, validate
from .generate import load, partition, public, question, scramble
from .minimum import tree
from .roots import exclusions
from .terms import Question, SYMBOLS, group, inverse

HERE = Path(__file__).parent
NAME = "longerTest"
SEEDS = range(11600000, 11600032)
QUOTA = 2


def sample(arg):
    seed, excluded = arg
    rng = Random(seed)
    stats = Counter()
    seen = set(excluded)
    rows = []
    for _ in range(100000):
        stats["draws"] += 1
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
        if tag in seen or partition(tag) != "test":
            continue
        seen.add(tag)
        stats["walks"] += 1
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
        raw = lower(q)
        b = sum(raw.values())
        if 30 <= b <= 34:
            panel = "30_to_34"
        elif b >= 40:
            panel = "at_least_40"
        else:
            continue
        if stats[panel] >= QUOTA:
            continue
        if (
            q.replay(path) != q.target
            or group(q.start) != tag
            or group(q.target) != tag
        ):
            raise ValueError("incorrect generation witness")
        validate(raw, path)
        rows.append(
            dict(public(q), path=path, required=raw, group=tag, panel=panel, seed=seed)
        )
        stats[panel] += 1
        if len(rows) == QUOTA * 2:
            rng.shuffle(rows)
            return rows, stats
    raise ValueError("not enough qualifying walks")


def generate(root, workers):
    data = root / "data"
    dst = data / (NAME + ".jsonl")
    if dst.exists() or dst.with_suffix(".json").exists():
        raise FileExistsError(dst)
    prior, excluded = exclusions(data, "test")
    excluded.update(group(q["start"]) for q in load(data, "limitTest", visible=True))
    rows = []
    counts = Counter()
    with ProcessPoolExecutor(workers) as pool:
        for batch, stats in pool.map(sample, [(seed, excluded) for seed in SEEDS]):
            counts.update(stats)
            rows += batch
    n = 2 * QUOTA * len(SEEDS)
    if (
        len(rows) != n
        or len({r["id"] for r in rows}) != n
        or len({r["group"] for r in rows}) != n
    ):
        raise ValueError("duplicate or missing problem")
    write(dst, rows)
    visible = data / (NAME + ".public.jsonl")
    write(visible, [public(question(r)) for r in rows])
    info = dict(
        split="test",
        n=n,
        count=counts,
        previous=prior + ["named", "limitTest"],
        seed_range=[min(SEEDS), max(SEEDS)],
        per_panel_seed=QUOTA,
        required=Counter(sum(r["required"].values()) for r in rows),
        lengths=Counter(len(r["path"]) for r in rows),
        public=checksum(visible),
        sha256=checksum(dst),
    )
    save(dst.with_suffix(".json"), info)
    return info


def design():
    src = HERE / "practice_lock.json"
    old = read(src)["spec"]
    panel = old["panels"]["primary"]
    return dict(
        track="rewrites",
        prefix="longer",
        policy_model="random",
        weights=old["weights"],
        panels={"primary": dict(panel, split=NAME, cap=128, batch=128)},
        previous=fingerprint(src),
        bounds=fingerprint(HERE / "bounds.py"),
        generator=fingerprint(Path(__file__)),
    )


def seal(root, manifest, lock, workers):
    spec = design()
    if (
        manifest.exists()
        or lock.exists()
        or any((root / "runs" / j["name"]).exists() for j in jobs(spec))
    ):
        raise FileExistsError("expected new results")
    info = generate(root, workers)
    save(manifest, info)
    save(lock, freeze(root, spec))
    print(info["n"], info["required"], fingerprint(lock), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--manifest", type=Path, default=HERE / "longer_data.json")
    p.add_argument("--lock", type=Path, default=HERE / "longer_lock.json")
    a = p.parse_args()
    seal(a.root, a.manifest, a.lock, a.workers)
