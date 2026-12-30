"""Pair counterfactual self-play with machine imitation on identical targets."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter
import numpy as np

from .core import Arena, Claim, Game, label_for
from .evaluate import panel
from .features import Codec, SLOTS, insert, samples
from .lessons import empty, save_table
from .pack import validated
from .records import guard, read, write, check_time, dump, checksum
from .rollout import read_trials


def render(lib, codec, game, point, seed, reserve):
    state, step, options = point
    keep = set(reserve) if not state.path else set()
    keep.add(step)
    rng = Random(seed + len(state.path))
    opts = list(options)
    rng.shuffle(opts)
    if len(opts) > SLOTS:
        pos = [o for o in opts if o.step in keep]
        opts = pos + [o for o in opts if o.step not in keep][: SLOTS - len(pos)]
        rng.shuffle(opts)
    entry = codec.features(game, state, opts)
    return entry, {o.step: i for i, o in enumerate(opts)}


def check_alternatives(game, rows, limit, work):
    seen = set()
    for r in rows:
        if r["step"] in seen or r["expanded"] > limit or r["work"] > work:
            raise ValueError("unpaired action or overspend")
        if not game.play((r["step"],)):
            raise ValueError("unavailable intervention")
        seen.add(r["step"])
        if r["won"]:
            p = r["path"]
            if p[0] != r["step"] or not game.complete(p) or r["label"] != label_for(game.target, p):
                raise ValueError("bad recorded intervention")
        elif r["path"]:
            raise ValueError("partial answer presented as complete")
    return seen


def build(a):
    start = perf_counter()
    guard(a.base, a.out, a.extra, a.panel, a.trials, *a.graphs)
    lib = Arena(a.base, a.extra)
    codec = Codec(lib)
    a.out.mkdir(parents=True, exist_ok=False)
    meta = read(a.trials / "summary.json")
    audit = read(a.panel / "audit.json")
    file = a.panel / "questions.jsonl.gz"
    questions = dict(panel(file))
    if meta["queries"] != checksum(file) or meta["library"] != lib.base:
        raise ValueError("the blind game changed")
    trials = read_trials(a.trials)
    if questions.keys() != trials.keys():
        raise ValueError("unobserved problem")
    references = {}
    for f in a.graphs:
        for r in validated(f):
            k = r["id"]
            if k in questions and r["seed"] == audit[k]["seed"]:
                if Claim.read(r["q"]) != questions[k]:
                    raise ValueError("public statement changed")
                references[k] = tuple(r["steps"])
    if references.keys() != questions.keys():
        raise ValueError("unidentified question")
    n = len(questions) * a.points
    paired = (empty(n), empty(n))
    counts = Counter()
    ledger = []
    j = 0
    for num, (k, q) in enumerate(questions.items()):
        if num % 100 == 0:
            check_time(a.out)
        game = Game(lib, q)
        original = references[k]
        branches = trials[k]
        keep = check_alternatives(game, branches, meta["limit"], meta["work"])
        good = [tuple(t["path"]) for t in branches if t["won"]]
        # Break ties in favor of a successful independent path.
        shortest = min(good + [original], key=len)
        counts["shorter"] += int(len(shortest) < len(original))
        counts["changed"] += int(shortest != original)
        counts["reproved"] += int(bool(good))
        paths = [original, shortest]
        keep.update(p[0] for p in paths)
        choices = [list(samples(lib, codec, game, path, None)) for path in paths]
        total = min(a.points, *(len(c) for c in choices))
        if not total:
            counts["no_decision"] += 1
            continue
        seed = int(k, 16) ^ a.seed
        positions = [
            (0, *sorted(Random(seed).sample(range(1, len(c)), total - 1))) for c in choices
        ]
        ledger.append(dict(id=k, first=j, count=total, paths=paths, positions=positions))
        for offset in range(total):
            for group, b in enumerate(paired):
                point = choices[group][positions[group][offset]]
                state, step, _ = point
                entry, slots = render(lib, codec, game, point, seed, keep)
                i = j + offset
                insert(b, i, entry)
                b["idh"][i] = k.encode()
                b["parent"][i] = audit[k]["seed"]
                pi = b["pi"][i]
                pi[slots[step]] = 1.0
                if group == 1 and not state.path:
                    # Late failures are specific to this rollout and budget.
                    for r in branches:
                        if r["step"] not in slots:
                            raise ValueError("probed move omitted")
                        slot = slots[r["step"]]
                        b["v"][i, slot] = float(r["won"])
                        b["cost"][i, slot] = r["expanded"] / meta["limit"] if r["won"] else 1.0
                        if r["won"]:
                            pi[slot] += 1.25 / (1 + r["expanded"] / meta["limit"])
                        counts["observations"] += 1
                    pi /= pi.sum()
            if offset == 0 and not choices[0][0][0].path and not choices[1][0][0].path:
                if any(
                    not np.array_equal(paired[0][f][j], paired[1][f][j])
                    for f in ("x", "a", "f", "valid")
                ):
                    raise ValueError("different initial decisions")
                counts["identical_roots"] += 1
        j += total
    ledger_file = a.out / "provenance.jsonl.gz"
    dump(ledger_file, ledger)
    for name, b in zip(("construct", "replay"), paired, strict=True):
        directory = a.out / name
        directory.mkdir()
        save_table(
            lib,
            codec,
            b,
            j,
            directory,
            dict(
                ledger=checksum(ledger_file),
                arm=name,
                stats=counts,
                queries=meta["queries"],
                trials=meta["sha256"],
                model=meta["model"],
                seconds=round(perf_counter() - start, 2),
            ),
        )
    write(
        a.out / "summary.json",
        dict(
            seed=a.seed,
            statistics=counts,
            n=j,
            ledger=checksum(ledger_file),
            inputs={str(f): checksum(f / "summary.json") for f in [*a.graphs, a.trials, a.panel]},
        ),
    )
    print(counts, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("extra", type=Path)
    p.add_argument("panel", type=Path)
    p.add_argument("trials", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("graphs", nargs="+", type=Path)
    p.add_argument("--seed", type=int, default=3287711)
    p.add_argument("--points", type=int, default=4)
    build(p.parse_args())
