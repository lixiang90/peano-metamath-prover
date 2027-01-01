"""Create legal decision sets exclusively from the production partition."""

from argparse import ArgumentParser
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.board import Board
from evolution.dataset import save_npz
from evolution.forks import Options, Records
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.proof import replay

from .common import (
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    seal,
    witnesses,
)
from .generate import validate


def collect(job):
    a, n, plan = job
    tic = perf_counter()
    cpu = process_time()
    cfg = plan["config"]
    g = load_base(a.root, n)
    folder = a.out / n
    info = validate(a.source, n)
    if info["base"] != g.info["sha"] or checksum(a.source / "complete.json") != plan["source"]:
        raise ValueError("mixed inputs")
    items = witnesses(a.source, n)
    groups = read(a.source / "hidden" / n / "sources.json.gz")
    options = Options(**cfg["options"])
    records = Records(g, options)
    solver = Board(g)
    for i, (item, origin) in enumerate(zip(items, groups, strict=True)):
        if i % 256 == 0:
            stop(a.out)
        replay(g, g.blueprints, item)
        rng = Random(seed_of("choices", cfg["seed"], n, i))
        records.sample(solver, item.q, item.path, rng, origin[0])
    data = records.arrays()
    if not len(data.get("goals", [])):
        raise ValueError("no legal choices")
    save_npz(folder / "decisions.npz", data)
    write(folder / "frequency.json.gz", records.history)
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=records.counts,
        chance=float(data["chance"].mean()),
        shapes={k: list(v.shape) for k, v in data.items()},
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["decisions.npz", "frequency.json.gz"])
    return n, records.counts["rows"], records.counts["offered"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("source", type=Path)
    a = p.parse_args()
    cfg = read(a.config)
    if read(a.source / "plan.json")["config"]["stage"] not in cfg["sources"]:
        raise ValueError("source is not a production split")
    plan = dict(config=cfg, origins=origins(a), source=checksum(a.source / "complete.json"))
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(collect, jobs, [*bases(a), a.source, a.out], a.workers)
    finish(a.out, a.systems)
