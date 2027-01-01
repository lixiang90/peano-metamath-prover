"""Collect exact single-rule and subset responses on independent public targets."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation
from evolution.search import Answer

from .common import (
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    require,
    seal,
)
from .generate import validate
from .policy import load
from .tail import Engine, Trial, select


def singleton(row, budget):
    """First successful complete use in the shelf containing just that option."""
    base, _, _, trials, strict = row
    if base.path:
        return {}
    tests = Counter()
    wins = {}
    for k, t in enumerate(trials):
        tests[t.idx] += t.cost
        if t.path and tests[t.idx] + base.tested <= budget.tests and t.idx not in wins:
            wins[t.idx] = (k, k in strict)
    return wins


def encode(row):
    base, complete, direct, trials, strict = row
    return [base.public(), int(complete), direct, [t.public() for t in trials], sorted(strict)]


def decode(raw):
    return Answer.read(raw[0]), bool(raw[1]), raw[2], [Trial.read(x) for x in raw[3]], set(raw[4])


def collect(engine, q, history):
    base, p, holes = engine.search(q)
    trials = engine.scan(base, p, holes, engine.index.full, exhaustive=True)
    direct = history.prior(q)
    if direct is not None:
        direct = direct - len(engine.prior)
    complete = engine.checked(q, base.path)
    strict = set()
    for k, t in enumerate(trials):
        if not t.path:
            continue
        if engine.offset + t.idx not in t.path:
            raise ValueError("missing reference")
        if engine.checked(q, t.path):
            strict.add(k)
    return base, complete, direct, trials, strict


def level(a, n, plan):
    cfg = plan["config"]
    root = a.catalog / n
    files = plan["input"][n]
    for path, digest in [
        (root / "library.json.gz", files["library"]),
        (root / "baseline.json.gz", files["old"]),
        (a.model / "model.json", plan["model"]),
        (a.source / "public" / n / "questions.json.gz", files["questions"]),
    ]:
        if checksum(path) != digest:
            raise ValueError("unplanned inputs")
    g = load_base(a.root, n)
    if g.info["sha"] != plan["origins"][n]:
        raise ValueError("wrong formal system")
    stock = [Derivation.read(x) for x in read(root / "library.json.gz")]
    old = [Derivation.read(x) for x in read(root / "baseline.json.gz")] if cfg["prior"] else []
    return Engine(g, load(a.model), old, stock, cfg)


def scan(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    engine = level(a, n, plan)
    history = Inventory(engine.g, [d.q for d in engine.library])
    qs = questions(a.source / "public", n)
    stats = Counter()
    hits = Counter()
    strict = Counter()
    results = []
    for i, q in enumerate(qs):
        if i % 96 == 0:
            stop(a.out)
        row = collect(engine, q, history)
        base, complete, direct, trials, flags = row
        won = singleton(row, engine.budget)
        all_answer, idx = select(base, trials, engine.index.full, engine.budget)
        stats.update(
            questions=1,
            base=int(bool(base.path)),
            complete=int(complete),
            direct=int(direct is not None),
            solved_full=int(bool(all_answer.path)),
            hits=len(won),
            trials=len(trials),
            capable=int(bool(won)),
            proper=int(direct is None and bool(won)),
            strict=int(direct is None and any(s for _, s in won.values())),
        )
        if direct is None:
            hits.update(won.keys())
            strict.update(j for j, (k, s) in won.items() if s)
        if i % 151 == 0:
            # Countercheck a real allowed subset without using the precomputed trials.
            mask = int("55" * ((len(engine.extra) + 7) // 8), 16)
            actual = engine.solve(q, mask)
            if actual != select(base, trials, mask, engine.budget):
                raise ValueError("response replay differs from search")
        results.append(encode(row))
    stats.update(
        active=len(hits),
        multi=sum(x >= 2 for x in hits.values()),
        multi_strict=sum(x >= 2 for x in strict.values()),
    )
    write(folder / "outcomes.json.gz", results)
    info = dict(
        system=n,
        plan=key(plan),
        base=engine.g.info["sha"],
        counts=stats,
        search=engine.stats,
        scoring=engine.controller.stats,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, info, ["outcomes.json.gz"])
    return (
        n,
        stats["base"],
        stats["proper"],
        stats["strict"],
        stats["multi_strict"],
        stats["trials"],
        round(info["seconds"], 1),
    )


def protocol(a):
    cfg = read(a.config)
    if read(a.source / "plan.json")["config"]["stage"] not in cfg["sources"]:
        raise ValueError("not a probe or development batch")
    inputs = {}
    files = [a.model / "weights.npz", a.model / "model.json", *bases(a), a.out]
    for n in a.systems:
        lib = require(a.catalog, n)
        data = validate(a.source, n, hidden=False)
        if lib["base"] != data["base"]:
            raise ValueError("source from another theory")
        inputs[n] = dict(
            library=lib["library.json.gz"],
            old=lib["baseline.json.gz"],
            questions=data["questions.json.gz"],
        )
        files.extend(
            [
                a.catalog / n / "library.json.gz",
                a.catalog / n / "baseline.json.gz",
                a.source / "public" / n / "questions.json.gz",
            ]
        )
    plan = dict(config=cfg, input=inputs, model=checksum(a.model / "model.json"), origins=origins(a))
    return plan, files


def main():
    p = cli(ArgumentParser(description=__doc__))
    for k in ("source", "catalog", "model"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    plan, files = protocol(a)
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(scan, jobs, files, a.workers)
    finish(a.out, a.systems)
