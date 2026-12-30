"""Replay the same historical *successes* with strictly older libraries.

This is an attribution diagnostic, never an estimate of a population win rate.
Replay uses the original proposal and retry protocol, even if the source lemma
of the mutation does not exist in the earlier library. Only the public target
and the sampled slot are supplied, never proof terms.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .cascade import attempt, expose
from .core import Arena, Claim, Game, export, freeze
from .finite import Agenda
from .interfaces import Tools
from .mutate import Proposal
from .limits import Exhausted
from .official import confirmed
from .records import check_time, checksum, dump, guard, load, read, write
from .rotation import rotations


def collect(folder):
    meta = read(folder / "summary.json")
    if (
        meta["ledger"] != checksum(folder / "ledger.jsonl.gz")
        or meta["selected"] != checksum(folder / "selected.jsonl.gz")
        or confirmed(folder / "found.mm")["sha256"] != meta["certificate"]["sha256"]
    ):
        raise ValueError("altered generation")
    config = {k: meta[k] for k in ("cap", "rounds", "preference")}
    selected = {r["id"]: r for r in load(folder / "selected.jsonl.gz")}
    cases = []
    for record in load(folder / "ledger.jsonl.gz"):
        if record["id"] not in selected:
            continue
        hit = selected.pop(record["id"])
        first = record["trials"][0]
        if (
            hit["mode"] != "structural"
            or hit["steps"] != record["trials"][-1]["steps"]
            or record["q"] != hit["q"]
            or Claim.read(hit["q"]).identity() != hit["id"]
        ):
            raise ValueError("invalid selected case")
        cases.append(
            dict(
                folder=folder.name,
                library=meta["library"],
                config=config,
                seed=record["seed"],
                index=record["index"],
                id=record["id"],
                q=record["q"],
                source=first["source"],
                path=hit["steps"],
            )
        )
    if selected:
        raise ValueError("missing cases")
    return cases


def solve_task(agenda, record, *, allow_missing=False):
    q = Claim.read(record["q"])
    item = Proposal(**{k: freeze(v) for k, v in record["source"].items()})
    lib = agenda.tools.lib
    trials = []
    for i, choice in enumerate(rotations(item, lib)):
        job = expose(agenda, choice)
        if not job or job[0] != q:
            if not i:
                if not allow_missing:
                    raise ValueError("the projected statement has changed")
                # The public formula is locked. The old library may be
                # unable to derive its projection through a smaller gate.
                # Never copy that derivation from the other arm.
                from .finite import Solver
                from .frame import flatten
                from .produce import one

                trials.append("no_projection")
                game = Game(lib, q)
                direct = one(game)
                if direct and game.complete(direct):
                    return dict(trials=trials + ["direct"], steps=direct)
                tree = Solver(agenda, q, **record["config"]).solve(q.goal)
                if tree and game.complete(flatten(tree)):
                    return dict(trials=trials + ["chart"], steps=flatten(tree))
            continue
        try:
            outcome = attempt(agenda, job, choice, **record["config"])
        except Exhausted as exc:
            exc.trials = [*trials, "budget"]
            raise
        trials.append(outcome["mode"])
        if outcome["steps"]:
            if not Game(lib, q).complete(outcome["steps"]):
                raise ValueError("incorrect replay")
            return dict(trials=trials, steps=outcome["steps"])
    return dict(trials=trials, steps=[])


def execute(job):
    base, library, out, layers, idx, records = job
    guard(base, library, out)
    lib = Arena(base, library)
    agenda = Agenda(Tools(lib))
    results = []
    triples = []
    for j, record in enumerate(records):
        check_time(out)
        if idx > layers.index(record["library"]):
            results.append(None)
            continue
        row = solve_task(agenda, record)
        steps = row["steps"]
        if lib.base == record["library"] and list(steps) != record["path"]:
            raise ValueError("the original derivation cannot be reproduced")
        if steps:
            triples.append((f"recheck{j}." + record["id"], Claim.read(record["q"]), steps))
        results.append(row)
    cert = export(lib, out / f"layer{idx}.mm", triples)
    return results, cert


def run(a):
    guard(a.base, a.out, *a.layers, *a.generations)
    a.out.mkdir(parents=True, exist_ok=False)
    records = [r for d in a.generations for r in collect(d)]
    layers = []
    prior = b""
    new = []
    for lib in a.layers:
        layers.append(confirmed(lib)["sha256"])
        full = lib.read_bytes()
        if prior and not full.startswith(prior):
            raise ValueError("snapshots must be nested in chronological order")
        import re

        new.append(
            {n.decode("ascii") for n in re.findall(rb"(?m)^(\S+) \$p \|- ", full[len(prior) :])}
        )
        prior = full
    if not records or not set(r["library"] for r in records) <= set(layers):
        raise ValueError("check the library of each generation")
    jobs = [(a.base, lib, a.out, layers, i, records) for i, lib in enumerate(a.layers)]
    with ProcessPoolExecutor(max_workers=a.workers, max_tasks_per_child=1) as pool:
        outcomes = list(pool.map(execute, jobs))
    stats = {}
    for j, record in enumerate(records):
        results = [rows[j] for rows, cert in outcomes if rows[j] is not None]
        record["answers"] = results
        for i, y in enumerate(results):
            y["calls"] = sorted(set(y["steps"]) & new[i]) if i else []
        folder = record["folder"]
        state = stats.setdefault(
            folder,
            dict(
                total=0,
                success=[0] * len(results),
                new=[0] * len(results),
                used=[0] * len(results),
                lost=[0] * len(results),
            ),
        )
        state["total"] += 1
        for i, y in enumerate(results):
            state["success"][i] += bool(y["steps"])
            if i:
                if not results[i - 1]["steps"] and y["steps"]:
                    state["new"][i] += 1
                    state["used"][i] += bool(y["calls"])
                state["lost"][i] += int(bool(results[i - 1]["steps"]) and not y["steps"])
    archive = a.out / "history.jsonl.gz"
    dump(archive, records)
    write(
        a.out / "summary.json",
        dict(
            stats=stats,
            ledger=checksum(archive),
            layers=layers,
            certificates=[cert for _, cert in outcomes],
        ),
    )
    print(stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--layers", nargs="+", type=Path, required=True)
    p.add_argument("--generations", nargs="+", type=Path, required=True)
    p.add_argument("--workers", type=int, default=3)
    run(p.parse_args())
