"""Re-run sampled interventions without sharing a single result across subsets."""

from argparse import ArgumentParser
from pathlib import Path

from .decks import Design, restore
from .feedback import dependencies, reference
from .intervention import play, policy_budget
from .ledger import checksum, key, read, stop, write
from .search import Solver
from .study import basis, grammar, parallel, validate_receipt


def one(args):
    a, task = args
    name, seed = task["name"], task["seed"]
    g = grammar(basis(a.root, name))
    check = validate_receipt(a.source, task)
    folder = a.source / name / str(seed)
    data = read(folder / "episode.json.gz")
    policy = reference(a.root, task)
    cfg = Design(**task["config"])
    if data["base"] != g.info["sha"]:
        raise ValueError("different library")
    n = p = 0
    for turn, windows in zip(restore(data["trace"]), data["outcomes"], strict=True):
        proposals = [turn["pool"][k] for k in turn["chosen"]]
        for window, results in zip(turn["windows"], windows, strict=True):
            stop(a.out)
            before = turn["history"] + window["common"]
            library = before + proposals
            if policy is not None:
                solver = policy.solver(g, library)
            else:
                solver = Solver(g, [x.q for x in library])
            for (_, item), record in zip(window["batch"], results, strict=True):
                r = play(solver, item.q, len(before), len(proposals), policy_budget(cfg), collapse=False)
                if key(record) != key(r):
                    raise ValueError(f"intervention changed {name}/{seed}/{p}")
                p += 1
                n += len(r["responses"])
    write(
        a.out / name / (str(seed) + ".json"), dict(job=task, receipt=check["sha"], probes=p, searches=n)
    )
    return name, seed, p, n


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for k in ("root", "source", "out"):
        parser.add_argument(k, type=Path)
    parser.add_argument("--seeds", nargs="+", type=int, required=True)
    parser.add_argument("--workers", type=int, default=3)
    a = parser.parse_args()
    jobs = [t for t in read(a.source / "plan.json")["jobs"] if t["seed"] in a.seeds]
    if not jobs:
        raise ValueError("unknown seeds")
    paths = [a.source, a.out, *dependencies(a.root, jobs), *(basis(a.root, t["name"]) for t in jobs)]
    parallel(one, [(a, t) for t in jobs], a.workers, paths)
    info = [read(a.out / t["name"] / (str(t["seed"]) + ".json")) for t in jobs]
    summary = dict(
        plan=checksum(a.source / "plan.json"), records=info, searches=sum(r["searches"] for r in info)
    )
    write(a.out / "complete.json", summary)
    print("independent searches", summary["searches"])
