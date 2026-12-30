"""Cross the exact same proof library with symbolic, frequency and neural search.

An additional comparison adds proven open conjectures or an equal number
of old fragments to a common library. It never uses later test solutions.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from .decks import compact_order
from .experiment import input_info, record, validate_output
from .ledger import EXE, checksum, key, read, stop, write
from .lineage import LibraryCost
from .proof import Derivation, Packet
from .reconstruct import double
from .recurrent import admissible
from .strict_eval import complete
from .study import basis, grammar, manifest, parallel
from .terms import Clause
from .validation import checked


def subset(source, n, stage):
    done = read(source / "complete.json")
    if done["stage"] != stage or done["plan"] != checksum(source / "plan.json"):
        raise ValueError("changed cohort")
    for t in read(source / "plan.json")["jobs"]:
        if t["name"] != n:
            continue
        s = str(t["seed"])
        f = source / n / s
        if checksum(f / "receipt.json") != done["receipts"][n][s]:
            raise ValueError("changed receipt")
        report = validate_output(f, t)
        if "verifier" not in report["check"] or t["plan"]["pilot"]:
            raise ValueError("pilot inputs")
        yield t, f


def opened(panel, run, g, n, inputs):
    plan = read(panel / "plan.json")["systems"][n]
    if (
        plan["config"]["partition"] != "train"
        or plan["base"] != g.info["sha"]
        or read(panel / "complete.json")["plan"] != checksum(panel / "plan.json")
    ):
        raise ValueError("need disjoint training sources")
    solved = []
    db = LibraryCost(g, [])
    seeds = []
    for t, folder in subset(run, n, "search"):
        stop()
        seeds.append(t["seed"])
        if t["plan"]["inputs"] != inputs:
            raise ValueError("different solver")
        source = panel / "public" / n / (str(t["seed"]) + ".json.gz")
        if checksum(source) != t["job"]["public"]:
            raise ValueError("different training question")
        record = read(folder / "answers.json.gz")["results"]
        if set(record) != {"policywide"} or t["plan"]["arms"]["policywide"]["using"] != "base":
            raise ValueError("unexpected solver")
        for q, ((steps, *_), _) in zip(read(source), record["policywide"], strict=True):
            if not steps:
                continue
            clause = Clause.read(q)
            if complete(g, db, clause, steps):
                solved.append(Derivation(clause, tuple(steps)))
    if sorted(seeds) != sorted(plan["seeds"]):
        raise ValueError("missing training attempts")
    return solved


def acquire(base, g, n, config, previous, panel, search):
    actual = [checksum(f / "complete.json") for f in (previous, panel, search)]
    if actual != config["sources"]:
        raise ValueError("wrong knowledge sources")
    first, folder = next(subset(previous, n, "growth"))
    if (
        first["plan"]["inputs"] != config["inputs"]
        or first["plan"]["admission"] != "retained"
        or first["plan"]["inputs"]["axioms"] != g.info["sha"]
    ):
        raise ValueError("wrong training snapshot")
    data = read(folder / "libraries.json.gz")
    historic, large = ([Derivation.read(q) for q in data[k]] for k in ("historic", "large"))
    if large[: len(historic)] != historic:
        raise ValueError("old knowledge was overwritten")
    all_open = opened(panel, search, g, n, config["inputs"])
    new = [x for x in all_open if admissible(x.q)]
    room = min(len(new), len(large) - len(historic), config["limit"])
    candidates = [new[i] for i in compact_order(new)[:room]]
    collections = dict(
        historic=historic,
        large=large,
        fresh=historic + candidates,
        matched=large[: len(historic) + room],
    )
    report = dict(
        solved=len(all_open),
        eligible=len(new),
        capacity=room,
        columns={k: len(v) for k, v in collections.items()},
    )
    packet = Packet(base, g)
    for items in collections.values():
        if len(items) != len({x.q.tag() for x in items}):
            raise ValueError("duplicate knowledge")
        # Deductions are all over the primitive axioms. No dependencies.
        for item in items:
            packet.append(item)
    return packet, collections, report


def build(args):
    a, n, tasks = args
    config = tasks[0]["plan"]
    base = basis(a.root, n)
    g = grammar(base)
    packet, books, info = acquire(base, g, n, config, a.previous, a.panel, a.search)
    dest = a.out / n
    check = checked(packet, dest, "equal", True)
    double(packet, check)
    write(dest / "selection.json", dict(plan=key(config), check=check, details=info))
    public = sorted({x.q.tag() for prior in books.values() for x in prior})
    contents = {k: [x.public() for x in v] for k, v in books.items()}
    counts = {k: dict(accepted=len(v), words=sum(x.q.words() for x in v)) for k, v in books.items()}
    for task in tasks:
        stop(a.out)
        folder = dest / str(task["seed"])
        write(folder / "public.json.gz", dict(statements=public))
        write(folder / "libraries.json.gz", contents)
        record(
            folder,
            task,
            ["libraries.json.gz", "public.json.gz"],
            check=check,
            counts=counts,
            shared=True,
            selection=checksum(dest / "selection.json"),
        )
    return n, info


def audit(a, n, g, base, jobs, target):
    packet, books, details = acquire(base, g, n, jobs[0]["plan"], a.recursive, a.extra, a.tape)
    note = read(a.growth / n / "selection.json")
    if note["details"] != details:
        raise ValueError("different capacity")
    verified = double(packet, note["check"])
    old = {x.q for v in books.values() for x in v}
    if target & {x.tag() for x in old}:
        raise ValueError("visible target")
    digest = key({k: [x.public() for x in v] for k, v in books.items()})
    worlds = {}
    for t in jobs:
        s = str(t["seed"])
        folder = a.growth / n / s
        if (
            key(read(folder / "libraries.json.gz")) != digest
            or validate_output(folder, t)["check"] != note["check"]
            or t["plan"] != jobs[0]["plan"]
        ):
            raise ValueError("changed library")
        worlds[s] = old
    return Counter(selected_verified=verified, worlds=len(jobs), public_pool=len(old)), worlds


def run(a):
    cfg = read(a.config)
    names = cfg["systems"]
    sources = [checksum(x / "complete.json") for x in (a.previous, a.panel, a.search)]
    systems = {
        n: dict(
            inputs=input_info(a.root, a.models, n),
            pilot=False,
            sources=sources,
            admission="crossed",
            methods={k: dict(policy=k) for k in ("historic", "large", "fresh", "matched")},
            limit=cfg["limit"],
        )
        for n in names
    }
    tasks = [
        dict(plan=systems[n], name=n, seed=s, job={})
        for s in range(cfg["start"], cfg["start"] + cfg["count"])
        for n in names
    ]
    manifest(a.out, dict(stage="growth", jobs=tasks))
    todo = []
    for n in names:
        batch = [t for t in tasks if t["name"] == n]
        if (a.out / n / "selection.json").is_file():
            if not a.resume:
                raise ValueError("existing selection")
            if all((a.out / n / str(t["seed"]) / "receipt.json").exists() for t in batch):
                continue
        todo.append((a, n, batch))
    paths = [
        a.previous,
        a.search,
        a.panel / "public",
        a.panel / "plan.json",
        a.panel / "complete.json",
        a.out,
        EXE,
    ]
    parallel(build, todo, a.workers, [*paths, *(basis(a.root, n) for n in names)])
    receipts = {}
    for t in tasks:
        n, s = t["name"], str(t["seed"])
        folder = a.out / n / s
        if validate_output(folder, t)["selection"] != checksum(a.out / n / "selection.json"):
            raise ValueError("changed inputs")
        receipts.setdefault(n, {})[s] = checksum(folder / "receipt.json")
    write(
        a.out / "complete.json",
        dict(stage="growth", plan=checksum(a.out / "plan.json"), receipts=receipts),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "models", "previous", "panel", "search", "config", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--workers", type=int, default=3)
    run(p.parse_args())
