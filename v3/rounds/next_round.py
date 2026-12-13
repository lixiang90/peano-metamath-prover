"""Repeat random generation with a verified, versioned library of public lemmas."""

import argparse
from collections import Counter
from pathlib import Path

from metamath_generator.generic import GenericConfig
from metamath_generator.token_mm import TokenDatabase
from v3.generic.joins import JoinGenerator
from v3.generic.study import check, inspect, save
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum


def snapshot(folder):
    manifest = read(folder / "manifest.json")
    path = folder / "proofs.mm"
    check_info = manifest["check"]
    if check_info["status"] != "passed" or checksum(path) != check_info["sha256"]:
        raise ValueError("changed library")
    db = TokenDatabase.from_file(path)
    source = TokenDatabase.from_file(SOURCE)
    visible = manifest["visible"]
    if (
        len(set(visible)) != len(visible)
        or any(not k.startswith("rl-") or db.assertions[k].kind != "$p" for k in visible)
        or any(db.assertions[k] != v for k, v in source.assertions.items())
        or any(r.kind != "$p" and k not in source.assertions for k, r in db.assertions.items())
    ):
        raise ValueError("changed axioms or missing lemma")
    # The remaining $p declarations are private proof dependencies.
    db.assertions = {**source.assertions, **{k: db.assertions[k] for k in visible}}
    return db, visible


def generate(folder, dest, verifier, steps=600, seeds=(6007, 6029, 6043)):
    snapshots = {name: snapshot(folder / name) for name in ("k1", "k2")}
    before, after = (s[1] for s in snapshots.values())
    if before != after[: len(before)]:
        raise ValueError("not an extension")
    new = set(after) - set(before)
    dest.mkdir(parents=True, exist_ok=False)
    result = {}
    for name, (db, labels) in snapshots.items():
        # Reserve the same namespace for generation even when old proofs use ug- variables.
        db.labels.update(snapshots["k2"][0].variables)
        batches, used, totals, unique, new_only = {}, Counter(), Counter(), set(), set()
        for seed in seeds:
            sampler = JoinGenerator(db, GenericConfig(seed=seed))
            sampler.generate(steps)
            path = dest / name / str(seed)
            path.mkdir(parents=True)
            rows, cuts = inspect(sampler, "|-", path)
            verify = check(path, sampler, "|-", cuts, verifier)
            hits = [r for r in rows if new.intersection(r["rules"])]
            for r in hits:
                used.update(new.intersection(r["rules"]))
                new_only.add(r["problem"])
            unique.update(r["problem"] for r in rows)
            stats = dict(
                attempts=steps,
                judgments=len(rows),
                cuts=len(cuts),
                uses_new=len(hits),
                cuts_using_new=sum(r["cut"] for r in hits),
            )
            batches[seed] = {**stats, **verify}
            totals.update(stats)
            print(name, seed, stats, flush=True)
        result[name] = {
            **totals,
            "distinct": len(unique),
            "distinct_using_new": len(new_only),
            "usage": used,
            "library": checksum(folder / name / "proofs.mm"),
            "visible": len(labels),
            "batches": batches,
        }
    save(dest / "results.json", result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    a = p.parse_args()
    generate(a.folder, a.dest, a.metamath)
