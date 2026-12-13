"""Paired, fixed-attempt experiments with historical value tables frozen before generation."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
from shutil import copyfile
from v3.bridges.study import run
from v3.extraction.extract import K2, build
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .policy import MODES, RULES, sampler

CREDIT = Path(__file__).with_name("rates.json")
PILOT = (14009, 14011, 14029, 14033)
HOLDOUT = (15013, 15017, 15031, 15053, 15061, 15073, 15077, 15083)


def play(job):
    folder, arm, seed, steps, verifier = job
    credit = read(folder.parent / "credit.json")["libraries"][folder.name]
    g = sampler(folder, arm, seed, credit)
    return run((*job, True), generator=g, policy=asdict(MODES[arm]))


def study(dest, verifier, arms, seeds, workers, steps=600, credit=CREDIT, families=("pa", "k2")):
    if set(seeds) & set(read(credit)["seeds"]):
        raise ValueError("calibration seeds cannot be used for testing")
    dest.mkdir(parents=True, exist_ok=False)
    copyfile(credit, dest / "credit.json")
    plan = {
        "families": families,
        "seeds": seeds,
        "steps": steps,
        "refine": True,
        "rule_arm": RULES,
        "arms": {a: asdict(MODES[a]) for a in arms},
        "credit": checksum(credit),
        "verifier": checksum(verifier),
    }
    save(dest / "plan.json", plan)
    for n in families:
        build(dest / n, K2 if n == "k2" else None, verifier)
    jobs = [(dest / n, a, s, steps, verifier) for s in seeds for n in families for a in arms]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, x in enumerate(pool.map(play, jobs), 1):
            print(i, len(jobs), *x, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dest", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--credit", type=Path, default=CREDIT)
    p.add_argument("--arms", nargs="+", choices=list(MODES), default=["balanced", "efficient", "feedback"])
    p.add_argument("--families", nargs="+", choices=["pa", "k2"], default=["pa", "k2"])
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--steps", type=int, default=600)
    p.add_argument("--seeds", type=int, nargs="+")
    p.add_argument("--holdout", action="store_true")
    a = p.parse_args()
    seeds = a.seeds or (HOLDOUT if a.holdout else PILOT)
    if min(a.workers, a.steps) < 1 or any(len(set(x)) != len(x) for x in (a.arms, a.families, seeds)):
        p.error("positive steps and workers, distinct arms, families and seeds required")
    study(a.dest, a.metamath, a.arms, seeds, a.workers, a.steps, a.credit, a.families)
