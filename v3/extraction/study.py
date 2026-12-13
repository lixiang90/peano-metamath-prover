"""Paired, fixed-attempt generation with proof-carrying extracted PA+ rules."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import copy
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from metamath_generator.generic import GenericConfig
from metamath_generator.token_mm import TokenDatabase
from v3.generic.joins import JoinGenerator
from v3.generic.study import check, inspect, save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .extract import K2, build

SEEDS = (8009, 8011, 8017, 8039, 8053, 8069, 8081, 8087)
ARMS = {"pa": ("base", "single", "multi", "all"), "k2": ("base", "axioms", "multi")}
FRESH = (9001, 9011, 9029, 9041, 9059, 9067, 9091, 9103)
CONFIRM = {
    "pa": ("base", "multi", "staged", "unseeded"),
    "k2": ("base", "axioms", "multi", "staged", "unseeded", "staged_axioms"),
}


def visible(manifest, arm):
    arm = {"staged": "multi", "unseeded": "multi", "staged_axioms": "axioms"}.get(arm, arm)
    if arm not in {"base", "single", "axioms", "multi", "all"}:
        raise ValueError(arm)
    names = list(manifest["source"])
    for name, r in manifest["rules"].items():
        if (
            arm == "all"
            or (arm == "single" and r["arity"] == 1)
            or (arm == "multi" and r["arity"] >= 2)
            or (arm == "axioms" and r["arity"] >= 2 and r["kind"] == "$a")
        ):
            names.append(name)
    return names


def library(folder):
    path = folder / "rules.mm"
    meta = read(folder / "manifest.json")
    if checksum(path) != meta["sha256"]:
        raise ValueError("modified proof library")
    return _verified(path, meta["sha256"]), meta


@lru_cache(maxsize=2)
def _verified(path, sha256):
    """Invalidate the parsed database if the library at this path is rebuilt."""
    return TokenDatabase.from_file(path)


def view(db, names):
    subset = copy(db)
    subset.assertions = {k: db.assertions[k] for k in names}
    return subset


class Unseeded(JoinGenerator):
    """Seed only from the old library. Do not insert unsolved extracted rules as facts."""

    def __init__(self, database, config, original):
        self.original = set(original)
        super().__init__(database, config)

    def _seed(self):
        all_rules = self.source_rules
        self.source_rules = [r for r in all_rules if r.label in self.original]
        try:
            super()._seed()
        finally:
            self.source_rules = all_rules


class Staged(Unseeded):
    """In addition, delay sampling the extra actions for half the attempts."""

    def generate(self, steps):
        start = len(self.generated)
        all_rules = self.source_rules
        self.source_rules = [r for r in all_rules if r.label in self.original]
        try:
            super().generate(steps // 2)
        finally:
            self.source_rules = all_rules
        deferred = {r.label for r in all_rules} - self.original
        if any(deferred.intersection(item.proof) for item in self.generated[start:]):
            raise ValueError("early use of a deferred rule")
        super().generate(steps - steps // 2)
        return self.generated[start:]


def sampler(folder, arm, seed):
    db, meta = library(folder)
    data = view(db, visible(meta, arm))
    cfg = GenericConfig(seed=seed)
    if arm in ("staged", "staged_axioms"):
        return Staged(data, cfg, meta["source"])
    if arm == "unseeded":
        return Unseeded(data, cfg, meta["source"])
    return JoinGenerator(data, cfg)


def generate(job, *, generator=None, rule_arm=None, refine_cut=None):
    folder, arm, seed, steps, exe = job
    out = folder / arm / str(seed)
    out.mkdir(parents=True, exist_ok=False)
    db, meta = library(folder)
    names = visible(meta, rule_arm or arm)
    g = generator if generator is not None else sampler(folder, arm, seed)
    if list(g.assertions) != names or g.config.seed != seed:
        raise ValueError("generator configuration does not match the declared actions or seed")
    start = perf_counter()
    g.generate(steps)
    elapsed = perf_counter() - start
    hidden = set(db.assertions) - set(names)
    if any(hidden.intersection(item.proof) for item in g.generated):
        raise ValueError("generator used a hidden label")
    # Keep identical one-step exclusion tests within each family. Only now
    # give the auditor the union of the rules, never the generator itself.
    g.database = view(db, visible(meta, "all"))
    rows, cuts = inspect(g, "|-", out, refine_cut=refine_cut)
    certification = check(out, g, "|-", cuts, exe)
    stats = {
        "arm": arm,
        "seed": seed,
        "steps": steps,
        "rules": len(names),
        "elapsed": round(elapsed, 4),
        "source": meta["sha256"],
        "judgments": len(rows),
        "direct": Counter(r["direct"] for r in rows),
        "cuts": len(cuts),
        "stats": dict(g.stats),
        "audit": checksum(out / "audit.jsonl"),
        "theorems": checksum(out / "theorems.jsonl"),
        "examples": checksum(out / "cuts.jsonl"),
        **certification,
    }
    save(out / "run.json", stats)
    return folder.name, arm, seed, len(rows), len(cuts)


def study(dest, exe, steps=600, seeds=SEEDS, workers=6, arms_by_library=ARMS):
    dest.mkdir(parents=True, exist_ok=False)
    save(
        dest / "plan.json",
        {
            "arms": arms_by_library,
            "seeds": seeds,
            "steps": steps,
            "verifier": checksum(exe),
            "config": asdict(GenericConfig()),
            "filter": "union within library",
        },
    )
    for name in arms_by_library:
        m = build(dest / name, K2 if name == "k2" else None, exe)
        print(name, m["arity"], m["verified"], flush=True)
    jobs = [
        (dest / name, arm, seed, steps, exe)
        for seed in seeds
        for name, arms in arms_by_library.items()
        for arm in arms
    ]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, row in enumerate(pool.map(generate, jobs), 1):
            print(i, len(jobs), *row, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dest", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--steps", type=int, default=600)
    p.add_argument("--seeds", type=int, nargs="+")
    p.add_argument("--confirm", action="store_true")
    a = p.parse_args()
    a.seeds = a.seeds or (FRESH if a.confirm else SEEDS)
    if min(a.steps, a.workers) < 1 or len(set(a.seeds)) != len(a.seeds):
        p.error("positive settings and distinct seeds required")
    study(a.dest, a.metamath, a.steps, a.seeds, a.workers, CONFIRM if a.confirm else ARMS)
