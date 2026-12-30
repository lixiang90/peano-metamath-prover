"""Small self-contained experiment for one local Metamath source.

No earlier training artifact or knowledge bank is read. Produce random
training histories, a single shared model, random libraries, a blind problem
set, evidence for every arm, and one re-playable library and solution.
"""

import subprocess
import sys
from argparse import ArgumentParser
from pathlib import Path

from evolution.ledger import ROOT, checksum, read, stop, write

HERE = Path(__file__).resolve().parent


def demo(a):
    sys.path.insert(0, str(ROOT / "src"))
    from evolution.casefiles import emit, from_search
    from evolution.experiment import cohort
    from evolution.ingest import SOURCES, export
    from evolution.narrow import verify
    from evolution.proof import Derivation, Packet
    from evolution.prove import as_text
    from evolution.study import grammar, safe_name
    from evolution.terms import Clause
    from evolution.validation import checked

    name = a.source if a.source in SOURCES else "custom"
    safe_name(name)
    src = SOURCES.get(name, Path(a.source))
    root = a.out.resolve()
    if root.exists() and any(root.iterdir()):
        raise ValueError("choose an empty output directory")
    base = root / "bases" / name
    meta = export(src, base, a.judgment, a.exclude, a.official)
    g = grammar(base)
    print(name, meta["logic"], "inference rules,", g.n_syntax, "syntax rules,", g.skipped, "skipped")
    if not any(x.statement.premises for x in g.blueprints):
        raise ValueError("No rules with inputs, cannot build a proof graph in this judgment")

    def call(module, *args):
        stop(root)
        cmd = [sys.executable, str(HERE / "run.py"), module, *map(str, args)]
        subprocess.run(cmd, cwd=ROOT, check=True)

    official = ["--official"] if a.official else []
    pilot = [] if a.official else ["--pilot"]
    workers = ["--workers", a.workers]
    call(
        "study",
        "collect",
        root,
        root / "raw",
        name,
        "--start",
        a.seed,
        "--count",
        a.training,
        *workers,
        *official,
    )
    call("dataset", root, root / "raw", root / "features", *workers, *pilot)
    call("forks", root, root / "raw", root / "branches", name, *workers, *pilot)
    call(
        "fitfork",
        root / "features",
        root / "branches",
        root / "model",
        name,
        "--device",
        a.device,
        "--steps",
        a.steps,
        "--seed",
        a.seed,
        *pilot,
    )
    growth = dict(
        growth=dict(generations=4, cold=True),
        methods={k: dict(policy=k) for k in ("short", "mean", "joint")},
    )
    baseline = dict(engine="stable", guide="none", using="base")
    policy = dict(baseline, guide="fork")
    arms = dict(
        base=baseline,
        frequency=dict(baseline, guide="frequency", settings=dict(agenda=1.4)),
        policy=policy,
    )
    for k in growth["methods"]:
        arms[k] = dict(policy, using=k, access="smaller")
    write(root / "selection.json", growth)
    write(root / "goals.json", dict(per_mode=4, min_hard=1, modes=["walk", "pool", "splice", "closed"]))
    write(
        root / "solver.json",
        dict(
            budget=dict(expansions=9, tests=176, width=9),
            decisions=dict(agenda=3.2, rank_cap=12),
            arms=arms,
        ),
    )
    future = a.seed + a.training
    call(
        "explore",
        root,
        root / "features",
        root / "model",
        root / "libraries",
        root / "selection.json",
        name,
        "--start",
        future,
        "--count",
        a.test,
        *workers,
        *pilot,
    )
    call(
        "panel",
        root,
        root / "libraries",
        root / "targets",
        root / "goals.json",
        "--exclude",
        root / "features",
        *workers,
    )
    call(
        "examine",
        root,
        root / "model",
        root / "libraries",
        root / "targets",
        root / "answers",
        root / "solver.json",
        *workers,
    )
    call(
        "outcomes",
        root,
        root / "libraries",
        root / "targets",
        root / "answers",
        root / "metrics.json.gz",
        "--compare",
        "policy/base",
        "policy/frequency",
        "mean/short",
        "joint/mean",
    )
    if a.official:
        call(
            "reconstruct",
            root,
            root / "features",
            root / "libraries",
            root / "targets",
            root / "answers",
            root / "audit",
            "--exclude",
            root / "features",
            *workers,
        )
    # The exported library always comes from the first seed. Never select
    # a library on downstream accuracy. A solved example is illustrative.
    catalog = root / "libraries" / name / str(future) / "libraries.json.gz"
    book = read(catalog)["mean"]
    packet = Packet(base, g)
    for item in book:
        packet.append(Derivation.read(item), True)
    result = checked(packet, root, "knowledge", a.official, keep=True)
    if verify((root / "knowledge.mm").read_text("utf8").split())["proofs"] != len(book):
        raise ValueError("missing discovery")
    write(root / "book.json.gz", {"mean": book})
    found = None
    for task, report in cohort(root / "answers", "search"):
        if found is not None:
            break
        s = task["seed"]
        output = read(root / "answers" / name / str(s) / "answers.json.gz")["results"]
        for method in ("mean", "policy", "short", "joint", "frequency", "base"):
            index = next((i for i, ((p, *_), _) in enumerate(output[method]) if p), None)
            if index is None:
                continue
            found = from_search(
                root, root / "libraries", root / "targets", root / "answers", name, s, index, method
            )
            receipt = emit(root, root / "example", found, a.official)
            found["certificate"] = receipt["sha"]
            write(root / "example/trace.json", found)
            write(root / "example/goal.json", as_text(g, Clause.read(found["target"]["raw"][0])))
            break
    metrics = read(root / "metrics.json.gz")["overall"]["all"]
    summary = dict(
        condition=name,
        seed=a.seed,
        training=a.training,
        test=a.test,
        steps=a.steps,
        official=a.official,
        base=meta["sha"],
        model=checksum(root / "model" / name / "model.json"),
        admitted=result["proofs"],
        library=result["sha"],
        observations={k: [v["solved"], v["n"]] for k, v in metrics.items()},
        example=found["certificate"] if found else None,
    )
    write(root / "report.json", summary)
    print("Library", root / "knowledge.mm")
    print("Report", root / "report.json")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("source", help="pa, hol, ql, nf, set, iset, or a path to a local .mm database")
    p.add_argument("out", type=Path)
    p.add_argument("--judgment", default="|-")
    p.add_argument("--exclude", nargs="+", default=[])
    p.add_argument("--training", type=int, default=16)
    p.add_argument("--test", type=int, default=4)
    p.add_argument("--steps", type=int, default=64)
    p.add_argument("--seed", type=int, default=625000)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--device", default="cpu")
    p.add_argument("--official", action="store_true")
    a = p.parse_args()
    if min(a.steps, a.test, a.workers) < 1 or a.training < 8:
        p.error("need positive sizes and at least 8 training histories")
    demo(a)
