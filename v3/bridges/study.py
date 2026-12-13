"""Generate paired PA+ graphs and replay all proof certificates."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path

from v3.extraction.diversity import batch
from v3.extraction.extract import K2, build
from v3.extraction.study import generate
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from .generator import POLICIES, RULES, sampler
from .harvest import Harvest

DISCOVER = (11003, 11027, 11047, 11069)
FRESH = (12007, 12011, 12037, 12041, 12043, 12049, 12071, 12073)


def run(job, *, generator=None, policy=None):
    folder, arm, seed, steps, exe, refine = job
    g = generator if generator is not None else sampler(folder, arm, seed)
    harvest = Harvest(folder, g.variables) if refine else None
    generate(job[:5], generator=g, rule_arm=RULES, refine_cut=harvest)
    dest = folder / arm / str(seed)
    rows = batch((folder, arm, seed, steps, checksum(exe)), rule_arm=RULES)
    for r in rows:
        r.update(g.links[r["id"]])
        if harvest:
            r["extra"] = r["id"] in harvest.extra
            if r["extra"] and not r["novel"]:
                raise ValueError("refinement must produce a new hidden cut")
        if r["new"] + r["inherited"] != r["hypotheses"] or r["hypotheses"] > g.policy.limit:
            raise ValueError("incorrect premise accounting")
        if r["novel"] and not r["typed"]:
            raise ValueError("an audited cut must pass the typed check")
    file = dest / "metrics.jsonl"
    write(file, rows)
    header = read(dest / "run.json")
    save(dest / "run.json", dict(header, metrics=checksum(file), policy=policy or asdict(g.policy)))
    return folder.name, arm, seed, len(rows), sum(r["typed"] for r in rows), sum(r["novel"] for r in rows)


def study(root, verifier, arms, seeds, workers=8, steps=600, families=("pa", "k2"), refine=False):
    root.mkdir(parents=True, exist_ok=False)
    plan = {
        "families": families,
        "rule_arm": RULES,
        "arms": {a: asdict(POLICIES[a]) for a in arms},
        "seeds": seeds,
        "steps": steps,
        "verifier": checksum(verifier),
        "refine": refine,
    }
    save(root / "plan.json", plan)
    for name in families:
        build(root / name, K2 if name == "k2" else None, verifier)
    jobs = [
        (root / name, arm, s, steps, verifier, refine) for s in seeds for name in families for arm in arms
    ]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, row in enumerate(pool.map(run, jobs), 1):
            print(i, len(jobs), *row, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--arms", choices=list(POLICIES), nargs="+", default=list(POLICIES))
    p.add_argument("--families", choices=["pa", "k2"], nargs="+", default=["pa", "k2"])
    p.add_argument("--steps", type=int, default=600)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--seeds", type=int, nargs="+")
    p.add_argument("--confirm", action="store_true")
    p.add_argument("--refine", action="store_true", help="recover additional typed, non-copyable cuts")
    a = p.parse_args()
    seeds = a.seeds or (FRESH if a.confirm else DISCOVER)
    if min(a.steps, a.workers) < 1 or any(len(set(x)) != len(x) for x in (a.arms, a.families, seeds)):
        p.error("positive settings and distinct arms, families and seeds required")
    study(a.root, a.metamath, a.arms, seeds, a.workers, a.steps, a.families, a.refine)
