"""Retry a public conjecture with alternate legal bindings to a reused field."""

import argparse
from collections import Counter
from dataclasses import replace, asdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .cascade import attempt, expose
from .core import Arena, Claim, export, rename, tokens, size
from .finite import Agenda
from .interfaces import Tools
from .mutate import Sampler
from .records import guard, check_time, write, dump, checksum


def rotations(item, lib):
    yield item
    bound = dict(lib.rules_as_claims[item.source].types)[item.binds]
    fields = dict(item.fields)
    for name in dict.fromkeys(tokens(item.value)):
        typ = fields.get(name)
        if typ is None or not (bound == typ or (typ, bound) in lib.casts):
            continue
        value = rename(item.value, {item.binds: name, name: item.binds})
        yield replace(item, value=value)


def init(base, extra):
    global POLICY
    guard(base, extra)
    POLICY = Agenda(Tools(Arena(base, extra)))


def branch(job):
    seed, attempts, width, cap, rounds, modes, cost, preference = job
    lib = POLICY.tools.lib
    sampler = Sampler(POLICY.tools, seed, width)
    rows = []
    existed = set()
    stats = Counter()
    for j, item in sampler.sample(attempts, modes):
        check_time()
        if size(item.value) > cost:
            continue
        task = expose(POLICY, item)
        if task is None:
            continue
        target = task[0]
        sig = target.identity()
        if sig in existed:
            continue
        existed.add(sig)
        record = dict(id=sig, q=target.public(), index=j, seed=seed, trials=[])
        for h, choice in enumerate(rotations(item, lib)):
            test = task if h == 0 else expose(POLICY, choice)
            if test is None or test[0] != target:
                stats["not_identical"] += 1
                continue
            outcome = attempt(POLICY, test, choice, cap, rounds, preference)
            stats["initial_" + outcome["mode"] if not h else "retry_" + outcome["mode"]] += 1
            trial = dict(source=asdict(choice), expose=test[2], raw=test[1].public(), **outcome)
            record["trials"].append(trial)
            if outcome["steps"]:
                stats["solved"] += 1
                break
        rows.append(record)
    return seed, dict(stats), rows


def collect(a):
    guard(a.base, a.extra, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    jobs = [
        (s, a.attempts, a.width, a.cap, a.rounds, a.modes, a.cost, a.preference)
        for s in range(a.seed, a.seed + a.graphs)
    ]
    seen = {}
    hist = {}
    with ProcessPoolExecutor(a.workers, initializer=init, initargs=(a.base, a.extra)) as pool:
        for seed, stats, records in pool.map(branch, jobs):
            hist[seed] = stats
            for r in records:
                seen.setdefault(r["id"], r)
            print(seed, len(seen), stats["solved"] if "solved" in stats else 0, flush=True)
    totals = Counter()
    selected = []
    triples = []
    for sig, r in seen.items():
        hit = r["trials"][-1]
        totals["initial_" + r["trials"][0]["mode"]] += 1
        totals["final_" + hit["mode"]] += 1
        totals["trials"] += len(r["trials"])
        if not hit["steps"]:
            continue
        q = Claim.read(r["q"])
        name = "closed." + sig
        if name in lib.raw.assertions:
            name = "repeat." + sig
        triples.append((name, q, hit["steps"]))
        if hit["mode"] == "structural":
            if len(r["trials"]) > 1:
                totals["new"] += 1
            selected.append(
                dict(
                    id=sig, q=r["q"], label=name, index=r["index"], seed=r["seed"], short=[], **hit
                )
            )
    dump(a.out / "ledger.jsonl.gz", seen.values())
    dump(a.out / "selected.jsonl.gz", selected)
    cert = export(lib, a.out / "found.mm", triples)
    write(
        a.out / "summary.json",
        dict(
            hist=hist,
            stats=totals,
            library=lib.base,
            n=len(seen),
            cost=a.cost,
            preference=a.preference,
            cap=a.cap,
            width=a.width,
            rounds=a.rounds,
            modes=a.modes,
            attempts=a.attempts,
            ledger=checksum(a.out / "ledger.jsonl.gz"),
            selected=checksum(a.out / "selected.jsonl.gz"),
            certificate=cert,
        ),
    )
    print(totals, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "extra", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--seed", type=int, default=3343000)
    p.add_argument("--graphs", type=int, default=4)
    p.add_argument("--attempts", type=int, default=1600)
    p.add_argument("--width", type=int, default=19)
    p.add_argument("--cost", type=int, default=11)
    p.add_argument("--cap", type=int, default=26)
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument(
        "--preference", choices=["all", "size", "shape", "strict", "walk"], default="all"
    )
    p.add_argument("--modes", nargs="+", default=["independent"])
    collect(p.parse_args())
