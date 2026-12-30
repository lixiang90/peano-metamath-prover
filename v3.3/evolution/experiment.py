"""Shared provenance for independent rollout, blind query and scoring stages."""

from functools import lru_cache
from pathlib import Path

from .features import Space
from .ledger import EXE, checksum, key, read, write
from .predict import Portable
from .study import basis, grammar, manifest, parallel, safe_name


@lru_cache(maxsize=4)
def network(root, models, name, pilot):
    space = Space(grammar(basis(root, name)))
    model, rates, meta = Portable.load(models / name, pilot)
    if meta["theory"] != name or meta["base"] != space.g.info["sha"]:
        raise ValueError("theory mismatch")
    if "empirical" in meta:
        from .control import empirical

        file = models / name / "empirical.json"
        if checksum(file) != meta["empirical"]:
            raise ValueError("action history changed")
        model.empirical = empirical(read(file))
    return space, model, rates, meta


def input_info(root, models, name):
    b = basis(root, name)
    return dict(axioms=checksum(b / "axioms.mm"), model=checksum(models / name / "model.json"))


def validate_output(folder, task):
    status = read(folder / "receipt.json")
    if status["identity"] != key(task):
        raise ValueError("different input")
    for f, h in status["files"].items():
        if checksum(folder / f) != h:
            raise ValueError(f"corrupted {folder / f}")
    return status


def record(folder, task, files, **notes):
    status = dict(identity=key(task), files={f: checksum(folder / f) for f in files}, **notes)
    write(folder / "receipt.json", status)
    return status


def run_batch(a, stage, worker, inputs, specs, paths):
    jobs = []
    for seed in sorted({s for name in specs for s in specs[name]}):
        for name in specs:
            if seed not in specs[name]:
                continue
            safe_name(name)
            jobs.append(dict(name=name, seed=seed, plan=inputs[name], job=specs[name][seed]))
    if not jobs:
        raise ValueError("empty plan")
    manifest(a.out, dict(stage=stage, jobs=jobs))
    pending = []
    for task in jobs:
        folder = a.out / task["name"] / str(task["seed"])
        if (folder / "receipt.json").is_file():
            if not a.resume:
                raise ValueError("existing output")
            validate_output(folder, task)
        else:
            pending.append((a, task))
    parallel(worker, pending, a.workers, [a.out, EXE, *paths])
    records = {}
    for t in jobs:
        name = t["name"]
        f = a.out / name / str(t["seed"])
        validate_output(f, t)
        records.setdefault(name, {})[str(t["seed"])] = checksum(f / "receipt.json")
    write(
        a.out / "complete.json", dict(stage=stage, plan=checksum(a.out / "plan.json"), receipts=records)
    )
    print(stage, len(jobs), "complete")


def cohort(folder, stage):
    summary = read(folder / "complete.json")
    if summary["stage"] != stage or summary["plan"] != checksum(folder / "plan.json"):
        raise ValueError("bad provenance")
    plan = read(folder / "plan.json")
    if plan["stage"] != stage:
        raise ValueError("different design")
    for task in plan["jobs"]:
        n, s = task["name"], str(task["seed"])
        if checksum(folder / n / s / "receipt.json") != summary["receipts"][n][s]:
            raise ValueError("changed results")
        yield task, validate_output(folder / n / s, task)


def options(p, *names):
    for k in names:
        p.add_argument(k, type=Path)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--resume", action="store_true")


@lru_cache(maxsize=5)
def earlier(folder, name):
    data = folder / name / "public.json.gz"
    return set(read(data)["statements"])
