"""Add redundant premises to training statements without changing their proof programs."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
from pathlib import Path
from random import Random

from v3.bridges.search import setup
from v3.generic.study import save
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import checksum, write
from v3.rounds.data import public_state
from .calculus import Library, Problem
from .controls import extra_facts
from .consequence import implied
from .data import historical, identity, load


@lru_cache(maxsize=2)
def source(folder):
    _, parser, index = setup(folder, "expanded")
    return parser, Library(index)


def variant(root, q, rng):
    parser, lib = source(root / "warm" / q["family"])
    obs = q["observation"]
    target = public_state(obs, parser, q["id"])
    hs = obs["premises"].copy()
    if len(hs) >= 8:
        return
    space = 254 - len(obs["goal"].split()) - sum(1 + len(h.split()) for h in hs)
    requested = min(8 - len(hs), rng.choice((1, 2, 2, 3)))
    if rng.random() < 0.66:
        additions = implied(lib, target, rng, requested, space)
    else:
        additions = []
    derived = len(additions)
    if not additions:
        additions = extra_facts(lib, target, rng, requested, space)
    if not additions:
        return
    for fact, _ in additions:
        hs.append(str(fact.args[0]))
    noisy = dict(obs, premises=hs)
    uid = auxiliary_key(noisy, noisy["goal"])
    # The original proof can still ignore the new assumptions. Permutation
    # in the GPU training loader remaps references after the new slots exist.
    p = Problem(lib, public_state(noisy, parser, uid))
    if not p.replay(q["steps"]):
        raise ValueError("modified proof not replayable")
    return dict(
        id=uid,
        key=identity(noisy),
        parent=q["id"],
        observation=noisy,
        steps=q["steps"],
        family=q["family"],
        derived=derived,
        extra=len(additions),
    )


def block(job):
    root, qs, seed = job
    rng = Random(seed)
    return [r for q in qs if (r := variant(root, q, rng))]


def excluded(folder):
    keys = historical()
    for path in sorted(folder.glob("*.public.jsonl")):
        tag = path.name.removesuffix(".public.jsonl")
        for q in load(folder, tag, visible=True):
            keys.add(identity(q["observation"]))
    return keys


def inputs(folder, tags, excluded_keys, sample, seed):
    """Scan every source, using reservoir sampling independent of iteration batches."""
    rng = Random(seed)
    keep = []
    keys = set()
    total = 0
    for tag in tags:
        path = folder / (tag + ".jsonl")
        record = read(folder / (tag + ".json"))
        if "public" in record or checksum(path) != record["sha256"]:
            raise ValueError("invalid training source")
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                q = json.loads(line)
                key = q["key"]
                if key in keys or key in excluded_keys:
                    raise ValueError(f"overlapping source in {tag}")
                keys.add(key)
                total += 1
                if len(keep) < sample:
                    keep.append(q)
                else:
                    n = rng.randrange(total)
                    if n < sample:
                        keep[n] = q
    rng.shuffle(keep)
    return keep, keys


def generate(a):
    folder = a.root / "data"
    out = folder / (a.name + ".jsonl")
    if out.exists():
        raise ValueError("existing training material")
    forbidden = excluded(folder)
    batch, keys = inputs(folder, a.sets, forbidden, a.take, a.seed)
    print("projection", len(keys), len(forbidden), len(batch), flush=True)
    blocked = keys | forbidden
    rows = []
    stats = Counter()
    with ProcessPoolExecutor(a.workers) as pool:
        tasks = (
            (a.root, batch[j : j + 256], f"training/{a.seed}/{j}")
            for j in range(0, len(batch), 256)
        )
        for i, values in enumerate(pool.map(block, tasks), 1):
            for q in values:
                if q["key"] in blocked:
                    stats["repeated"] += 1
                    continue
                blocked.add(q["key"])
                rows.append(q)
                stats["derived" if q["derived"] else "free"] += 1
            if not i % 50:
                print(i, len(rows), dict(stats), flush=True)
    write(out, rows)
    header = {
        "source": {tag: checksum(folder / (tag + ".jsonl")) for tag in a.sets},
        "public": {p.name: checksum(p) for p in sorted(folder.glob("*.public.jsonl"))},
        "eligible": len(keys),
        "heldout": len(forbidden),
        "take": a.take,
        "seed": a.seed,
        "n": len(rows),
        "stats": stats,
        "sha256": checksum(out),
        "length": sum(len(q["steps"]) for q in rows),
    }
    save(out.with_suffix(".json"), header)
    print(len(rows), stats, header["length"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument(
        "--sets",
        nargs="+",
        default=["warm", "bulk", "composeTrain", "composeMore", "composeHard"],
    )
    p.add_argument("--take", type=int, default=180000)
    p.add_argument("--seed", type=int, default=41311)
    p.add_argument("--workers", type=int, default=8)
    generate(p.parse_args())
