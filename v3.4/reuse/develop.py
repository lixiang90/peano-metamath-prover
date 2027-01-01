"""Exploratory capacity curves. Never read a prospective test archive here."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

from evolution.ledger import checksum, key, read, stop, write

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
from .evidence import Use, aggregate, external, layout


def first(trials, active, room, omit=None):
    cost = 0
    for j, (idx, fee, _, _, path) in enumerate(trials):
        if idx == omit or idx not in active:
            continue
        cost += fee
        if cost > room:
            break
        if path:
            return j, cost
    return None, min(cost, room)


def summary(g, qs, cells, records, selected, tests, offset):
    stats = Counter(quota=len(selected))
    usage = defaultdict(list)
    ready = set(selected)
    for i, ((path, _, used, _), _, direct, trials, proper) in enumerate(cells):
        if path or not trials:
            continue
        room = tests - used
        j, cost = first(trials, ready, room)
        stats["fees"] += cost
        if j is None:
            continue
        idx, _, _, depth, program = trials[j]
        stats["gain"] += 1
        if direct is not None:
            continue
        stats["clean"] += 1
        if j not in proper:
            continue
        stats["strict"] += 1
        stats["deep"] += int(depth >= 2)
        lost, other = first(trials, ready, room, idx)
        stats["withdraw_fees"] += other
        if lost is None:
            stats["necessary"] += 1
            batch, mode = records[i]
            usage[idx].append(Use(i, batch, mode, external(program, offset + idx)))
    stats.update(aggregate(g, qs, usage))
    return stats


def assess(job):
    a, n, plan = job
    tic = perf_counter()
    folder = a.out / n
    g = load_base(a.root, n)
    plan0 = read(a.observed / "plan.json")
    cfg = plan0["config"]
    req = require(a.observed, n)
    if (
        req["base"] != g.info["sha"]
        or checksum(a.source / "public" / n / "questions.json.gz") != plan0["input"][n]["questions"]
    ):
        raise ValueError("different subjects")
    require(a.picks, n)
    cells = read(a.observed / n / "outcomes.json.gz")
    records = layout(read(a.source / "hidden" / n / "sampling.json.gz"))
    qs = questions(a.source / "public", n)
    if len(qs) != len(cells) or len(cells) != len(records):
        raise ValueError("incomplete panel")
    selected = read(a.picks / n / "chosen.json.gz")
    old = read(a.catalog / n / "baseline.json.gz") if cfg["prior"] else []
    require(a.catalog, n)
    if require(a.catalog, n)["library.json.gz"] != plan0["input"][n]["library"]:
        raise ValueError("different library")
    res = {}
    for mode, choices in selected.items():
        stop(a.out)
        res[mode] = {}
        for k in a.limits:
            res[mode][str(k)] = summary(
                g, qs, cells, records, choices[:k], cfg["budget"]["tests"], len(g.blueprints) + len(old)
            )
    write(folder / "results.json", res)
    note = dict(
        system=n, plan=key(plan), base=g.info["sha"], counts=req["counts"], seconds=perf_counter() - tic
    )
    seal(folder, note, ["results.json"])
    return n, req["counts"]["base"], len(res), round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for k in ("picks", "observed", "catalog", "source"):
        p.add_argument(k, type=Path)
    p.add_argument("--limits", nargs="+", type=int, default=[16, 32, 64, 128, 256])
    a = p.parse_args()
    if read(a.source / "plan.json")["config"]["stage"] not in ["development", "screen", "sandbox"]:
        raise ValueError("development only")
    if read(a.picks / "plan.json")["catalog"] != checksum(a.catalog / "complete.json"):
        raise ValueError("mismatched selection")
    plan = dict(
        origins=origins(a),
        limits=a.limits,
        choices=checksum(a.picks / "complete.json"),
        observed=checksum(a.observed / "complete.json"),
        panel=checksum(a.source / "complete.json"),
    )
    declare(a.out, plan)
    parallel(
        assess,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [
            *bases(a),
            a.picks,
            a.catalog,
            a.observed,
            a.source / "public",
            a.out,
            *(a.source / "hidden" / n / "sampling.json.gz" for n in a.systems),
        ],
        a.workers,
    )
    finish(a.out, a.systems)
    table = {}
    for n in a.systems:
        data = read(a.out / n / "results.json")
        for name, levels in data.items():
            for level, row in levels.items():
                table.setdefault(name, {}).setdefault(level, Counter()).update(row)
    write(a.out / "curves.json", table)
    for name, levels in table.items():
        print(name, *[f"{r['strict']}/{r['independent']}" for r in levels.values()])
