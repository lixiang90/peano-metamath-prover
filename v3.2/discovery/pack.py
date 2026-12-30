"""Freeze verified trajectories as compact state/action batches."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np

from .core import Arena, Claim, Game
from .features import Codec, SLOTS, allocate, insert, samples
from .records import read, write, guard, checksum, check_time
from .produce import combined
from .official import confirmed
from .rollout import read_trials


def validated(folder):
    info = read(folder / "summary.json")
    if info["certificate"]["sha256"] != confirmed(folder / "generated.mm")["sha256"]:
        raise ValueError("unverified graphs")
    yield from combined([folder])


def prepare(a):
    guard(a.base, a.out, *a.data, *a.trials, *a.exclude, *([a.block] if a.block else []))
    a.out.mkdir(parents=True, exist_ok=False)
    t = perf_counter()
    lib = Arena(a.base)
    codec = Codec(lib)
    trials = {}
    for file in a.trials:
        trials.update(read_trials(file))
    blocked = {r["id"] for f in a.exclude for r in validated(f)}
    if a.block:
        blocked.update(read(a.block))
    cases = {}
    for folder in a.data:
        for r in validated(folder):
            if r["seed"] < a.end and r["eligible"] and r["id"] not in blocked:
                cases.setdefault(r["id"], r)
    keys = list(cases)
    Random(a.seed).shuffle(keys)
    n = a.count
    batch = allocate(n)
    batch["pi"] = np.zeros((n, SLOTS), np.float32)
    batch["v"] = np.full((n, SLOTS), -1, np.float32)
    batch["parent"] = np.zeros((n,), np.int32)
    batch["idh"] = np.zeros((n,), dtype="S32")
    batch["cost"] = np.full((n, SLOTS), -1, np.float32)
    stats = Counter()
    j = 0
    extra = []

    def save(index, game, row, item, alts, ref, length):
        state, step, opts = item
        rng = Random(int(row["id"], 16) + len(state.path))
        rng.shuffle(opts)
        if len(opts) > SLOTS:
            stats["slot_samples"] += 1
            chosen = [o for o in opts if o.step == step]
            others = [o for o in opts if o.step != step]
            opts = chosen + others[: SLOTS - len(chosen)]
            rng.shuffle(opts)
        entry = codec.features(game, state, opts)
        insert(batch, index, entry)
        stats["elided"] += int(entry[2])
        stats["root"] += int(not state.path)
        stats["rows"] += 1
        stats["symbols"] += len(entry[0])
        batch["parent"][index] = row["seed"]
        batch["idh"][index] = row["id"].encode()
        slot = {o.step: i for i, o in enumerate(opts)}
        target = batch["pi"][index]
        target[slot[step]] = 1.0
        if not state.path:
            # Compare different first actions followed by a common search.
            # Failed probes are budget outcomes. Never call theorems false.
            for b in alts:
                if b["step"] not in slot:
                    continue
                k = slot[b["step"]]
                batch["v"][index, k] = float(b["won"])
                batch["cost"][index, k] = (b["expanded"] if b["won"] else 24) / 24
                if b["won"]:
                    target[k] += 0.5 * min(1.0, length / len(b["path"]))
                stats["action_values"] += 1
            if ref in slot and ref != step:
                target[slot[ref]] += 0.5
        target /= target.sum()

    print("eligible", len(keys), "probes", len(trials), flush=True)
    for ix, k in enumerate(keys):
        if ix % 1000 == 0:
            check_time(a.out)
        r = cases[k]
        alts = trials.get(k, [])
        q = Claim.read(r["q"])
        game = Game(lib, q)
        ref = tuple(r["steps"])
        good = [tuple(b["path"]) for b in alts if b["won"]]
        for path in good:
            if not game.complete(path):
                raise ValueError("off-policy replay failed")
        chosen = min([ref, *good], key=len)
        stats["improved"] += int(len(chosen) < len(ref))
        stats["reproved"] += int(bool(good))
        valid = list(samples(lib, codec, game, chosen, None))
        if not valid:
            stats["skipped"] += 1
            continue
        # Limit the influence of long proofs. Sample one decision per
        # theorem first, then a second pass over other proof locations.
        rng = Random(int(k, 16) + a.seed)
        selected = 0 if rng.random() < 0.60 else rng.randrange(len(valid))
        save(j, game, r, valid[selected], alts, ref[0], len(chosen))
        if len(valid) > 1:
            rem = [i for i in range(len(valid)) if i != selected]
            extra.append((ix, tuple(chosen), rng.choice(rem)))
        j += 1
        if j >= n:
            break
    stats["unique_cases"] = j
    Random(a.seed).shuffle(extra)
    for ix, path, choice in extra:
        if j >= n:
            break
        k = keys[ix]
        row = cases[k]
        game = Game(lib, Claim.read(row["q"]))
        point = list(samples(lib, codec, game, path, None))[choice]
        save(j, game, row, point, trials.get(k, []), row["steps"][0], len(path))
        j += 1
    if not j:
        raise ValueError("empty decision set")
    archive = a.out / "table.npz"
    np.savez_compressed(archive, **{name: v[:j] for name, v in batch.items()}, schema=codec.schema)
    report = dict(
        rows=j,
        library=lib.base,
        codec=codec.fingerprint,
        vocab=codec.vocab,
        inputs={str(f): checksum(f / "summary.json") for f in [*a.data, *a.trials, *a.exclude]},
        config={
            k: [str(x) for x in v] if isinstance(v, list) else str(v) for k, v in vars(a).items()
        },
        stats=stats,
        sha=checksum(archive),
        seconds=round(perf_counter() - t, 2),
    )
    write(a.out / "table.json", report)
    print(stats, report["seconds"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("data", type=Path, nargs="+")
    p.add_argument("--trials", type=Path, nargs="*", default=[])
    p.add_argument("--exclude", type=Path, nargs="*", default=[])
    p.add_argument("--end", type=int, default=10**10)
    p.add_argument("--block", type=Path)
    p.add_argument("--count", type=int, default=10000)
    p.add_argument("--seed", type=int, default=32114)
    prepare(p.parse_args())
