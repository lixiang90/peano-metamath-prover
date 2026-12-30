"""Randomly instantiate open rules recognized by their repeated interface."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from .core import Arena, Claim, Game, export, size, tokens
from .finite import Agenda, Solver
from .frame import flatten, leaf
from .interfaces import Tools
from .mutate import Sampler
from .produce import one
from .records import check_time, checksum, dump, guard, write


def init(base, extra):
    global AGENDA
    guard(base, extra)
    AGENDA = Agenda(Tools(Arena(base, extra)))


def process(agenda, item, stats, cap, rounds):
    lib = agenda.tools.lib
    claim, inputs = item.expand(lib)
    focus = Solver(agenda, claim, cap, rounds)
    # A proof context with one temporary hole. No substitutions are released.
    revealed = list(focus.reveal(claim.goal, leaf(claim.goal), inputs))
    eligible = [
        (g, tr)
        for g, tr in revealed
        if item.binds not in set(tokens(g)) and any(v in set(tokens(g)) for v, t in inputs)
    ]
    if not eligible:
        stats["not_reduced"] += 1
        return None
    y, tr = min(eligible, key=lambda a: size(a[0]))
    stats["exposed"] += 1
    target = Claim(y, (), claim.types, claim.distinct).canonical()[0]
    public = Game(lib, target)
    if one(public):
        stats["direct"] += 1
        return None
    solution = {}
    for f in sorted(claim.facts, key=size):
        tree = focus.solve(f)
        if tree is None:
            stats["failed_at_" + str(len(solution))] += 1
            return None
        solution[f] = tree
    stats["complete"] += 1
    hole = flatten(tr, (claim.goal,))
    core = tuple(flatten(solution[t]) for t in claim.facts)
    path = tuple(
        step
        for action in hole
        for step in ((item.source, *(s for p in core for s in p)) if action == "@0" else (action,))
    )
    if len(path) > 3400:
        stats["length_cap"] += 1
        return None
    if not public.complete(path):
        stats["replay_rejected"] += 1
        return None
    # Report if the same finite chart alone can already prove the conclusion.
    ref = Solver(agenda, target, cap, rounds).solve(target.goal)
    plain = flatten(ref) if ref else ()
    if plain and not public.complete(plain):
        plain = ()
    stats["replayed"] += 1
    if plain:
        stats["already_reachable"] += 1
    else:
        stats["beyond_chart"] += 1
    return dict(
        q=target.public(),
        id=target.identity(),
        steps=path,
        source=asdict(item),
        raw=claim.public(),
        inside=core,
        expose=hole,
        short=plain,
    )


def simulate(job):
    seed, attempts, modes, cap, rounds, width = job
    sampler = Sampler(AGENDA.tools, seed, width)
    result = []
    histogram = Counter()
    for i, item in sampler.sample(attempts, modes):
        check_time()
        stats = Counter()
        row = process(AGENDA, item, stats, cap, rounds)
        histogram.update(stats)
        histogram.update({item.mode + "_" + k: v for k, v in stats.items()})
        if row:
            result.append(dict(seed=seed, index=i, **row))
    return dict(seed=seed, source=sampler.stats, stats=histogram), result


def mine(a):
    guard(a.base, a.extra, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    start = perf_counter()
    jobs = [
        (seed, a.attempts, a.modes, a.cap, a.rounds, a.width)
        for seed in range(a.seed, a.seed + a.graphs)
    ]
    logs = []
    records = []
    hits = {}
    stats = Counter()
    with ProcessPoolExecutor(a.workers, initializer=init, initargs=(a.base, a.extra)) as pool:
        for info, data in pool.map(simulate, jobs):
            check_time(a.out)
            logs.append(info)
            records.extend(data)
            stats.update(info["stats"])
            stats.update(info["source"])
            for r in data:
                if r["id"] not in hits or len(r["steps"]) < len(hits[r["id"]]["steps"]):
                    hits[r["id"]] = r
            print(info["seed"], "replayed", len(data), "unique", len(hits), flush=True)
    accepted = []
    proofs = []
    for sig, row in sorted(hits.items()):
        name = "closed." + sig
        q = Claim.read(row["q"])
        proofs.append((name, q, row["steps"]))
        if row["short"]:
            proofs.append(("compare." + sig, q, row["short"]))
        accepted.append(dict(label=name, **row))
    cert = export(lib, a.out / "found.mm", proofs)
    dump(a.out / "records.jsonl.gz", records)
    dump(a.out / "selected.jsonl.gz", accepted)
    summary = dict(
        library=lib.base,
        stats=stats,
        unique=len(hits),
        novel_to_chart=sum(not r["short"] for r in accepted),
        runs=logs,
        modes=a.modes,
        cap=a.cap,
        rounds=a.rounds,
        width=a.width,
        ledger=checksum(a.out / "records.jsonl.gz"),
        selected=checksum(a.out / "selected.jsonl.gz"),
        certificate=cert,
        seconds=round(perf_counter() - start, 3),
    )
    write(a.out / "summary.json", summary)
    print(
        {
            k: v
            for k, v in summary.items()
            if k in ("unique", "novel_to_chart", "certificate", "seconds")
        }
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "extra", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--seed", type=int, default=3338001)
    p.add_argument("--graphs", type=int, default=1)
    p.add_argument("--attempts", type=int, default=450)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument(
        "--modes",
        nargs="+",
        choices=("grammar", "shuffle", "mutation", "wiring", "independent"),
        default=["grammar", "shuffle", "mutation"],
    )
    p.add_argument("--cap", type=int, default=18)
    p.add_argument("--rounds", type=int, default=1)
    p.add_argument("--width", type=int, default=19)
    mine(p.parse_args())
