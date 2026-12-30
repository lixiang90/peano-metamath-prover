"""Can a later admission prove an earlier one in one step?

One-sided, conservative check for backwards subsumption in a greedy sieve.
This does not delete any discovery or change any previously evaluated policy.
"""

import argparse
from collections import Counter
import gc
from pathlib import Path
from tempfile import TemporaryDirectory

from .chronicle import checked_blocks, verify_blocks
from .core import Arena, Claim, Game
from .horizon import label, materialize, read_world
from .records import EXE, check_time, checksum, guard, load, write
from .surface import fit


def candidate_pairs(records):
    for i, (n, j, old) in enumerate(records):
        goal = Claim.read(old["q"])
        if goal.facts:
            continue
        for name, when, new in records[i + 1 :]:
            source = Claim.read(new["q"])
            if not source.facts and fit(source.goal, goal.goal, dict(source.types), {}):
                yield n, j, name, when, goal


def measure(base, initial, world, tmp):
    w = read_world(world)
    history = []
    by_name = {}
    for g in w["rounds"]:
        ledger = world / f"g{g['generation']}.jsonl.gz"
        rows = {label(r): r for r in load(ledger)}
        for n in g["kept"]:
            history.append((n, g["generation"], rows[n]))
            by_name[n] = rows[n]
    matches = list(candidate_pairs(history))
    verified = {}
    checks = []
    if matches:
        file = tmp / "full.mm"
        materialize(initial, world, file)
        lib = Arena(base, file, strict=False)
        triples = []
        for n, then, name, when, target in matches:
            if n in verified:
                continue
            game = Game(lib, target)
            step = game.apply(game.root, name)
            if not step or step.goals or not game.closed(step) or not game.complete([name]):
                continue
            triples.append(("instance." + n.removeprefix("closed."), target, [name]))
            dependencies = [z for z, _, r in history if n in r["steps"]]
            verified[n] = dict(
                general=name,
                old=by_name[n]["q"],
                new=by_name[name]["q"],
                earlier=then,
                later=when,
                consumers=dependencies,
            )
        checks = verify_blocks(lib, tmp, checked_blocks(lib, triples))
        lib.compile.cache_clear()
    counts = Counter(
        admitted=len(history),
        covered=len(verified),
        with_consumers=sum(bool(x["consumers"]) for x in verified.values()),
        same_generation=sum(x["earlier"] == x["later"] for x in verified.values()),
    )
    return dict(
        source=checksum(world / "world.json"),
        seed=w["spec"]["seed"],
        counts=counts,
        replacements=verified,
        certificates=checks,
    )


def run(a):
    guard(a.base, a.initial, a.out.parent, EXE, *a.runs)
    results = {}
    totals = {}
    for root in a.runs:
        for p in sorted(root.glob("*/world.json")):
            check_time()
            arm = p.parent.name.split("_", 1)[-1]
            if arm not in ("short", "value"):
                continue
            with TemporaryDirectory(dir=a.out.parent) as tmp:
                summary = measure(a.base, a.initial, p.parent, Path(tmp))
            seed = summary["seed"]
            group = results.setdefault(arm, {})
            if seed in group:
                raise ValueError("repeated seed")
            group[seed] = summary
            totals.setdefault(arm, Counter()).update(summary["counts"])
            gc.collect()
    if set(results["short"]) != set(results["value"]):
        raise ValueError("missing matched history")
    write(a.out, dict(origin=checksum(a.initial), totals=totals, worlds=results))
    print(totals)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("runs", type=Path, nargs="+")
    run(p.parse_args())
