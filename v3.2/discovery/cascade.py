"""Counterfactual proof growth on a shared, frozen stream of formula proposals."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from .audit import comparison
from .core import Arena, Claim, Game, export, size, tokens, well_typed
from .finite import Agenda, Solver
from .frame import flatten, leaf
from .interfaces import Tools, Focus
from .mutate import Sampler
from .official import confirmed
from .produce import one
from .records import check_time, checksum, dump, guard, load, read, write


def init(base, libraries):
    global BOX
    guard(base, *libraries)
    systems = {}
    for path in libraries:
        if path not in systems:
            lib = Arena(base, path)
            systems[path] = Agenda(Tools(lib))
    BOX = [systems[p] for p in libraries]


def expose(original, item):
    lib = original.tools.lib
    claim, extras = item.expand(lib)
    if not well_typed(lib, claim):
        return None
    focus = Focus(original.tools, claim)
    offered = focus.reveal(claim.goal, leaf(claim.goal), extras)
    viable = [
        (g, tr)
        for g, tr in offered
        if item.binds not in set(tokens(g)) and any(v in set(tokens(g)) for v, t in extras)
    ]
    if not viable:
        return None
    y, tree = min(viable, key=lambda a: size(a[0]))
    target = Claim(y, (), claim.types, claim.distinct).canonical()[0]
    if not well_typed(lib, target):
        raise ValueError("invalid projection")
    return target, claim, flatten(tree, (claim.goal,))


def attempt(agenda, job, item, cap, rounds, preference="all"):
    lib = agenda.tools.lib
    target, claim, hole = job
    game = Game(lib, target)

    def result(mode, path=(), **extra):
        if path and not game.complete(path):
            return dict(mode="invalid", steps=())
        return dict(mode=mode, steps=path, **extra)

    path = one(game)
    if path:
        return result("direct", path)
    plain = Solver(agenda, target, cap, rounds, preference).solve(target.goal)
    if plain:
        path = flatten(plain)
        if game.complete(path):
            return result("chart", path)
    solver = Solver(agenda, claim, cap, rounds, preference)
    answers = {}
    for f in sorted(claim.facts, key=size):
        tr = solver.solve(f)
        if not tr:
            return result("failed_" + str(len(answers)))
        answers[f] = flatten(tr)
    proof = (item.source, *(s for f in claim.facts for s in answers[f]))
    steps = tuple(a for atom in hole for a in (proof if atom == "@0" else (atom,)))
    if len(steps) > 3400:
        return result("length_cap")
    return result("structural", steps, inside=[answers[t] for t in claim.facts])


def sim(job):
    seed, attempts, modes, width, cap, rounds = job
    sampler = Sampler(BOX[0].tools, seed, width)
    records = []
    seen = set()
    for i, item in sampler.sample(attempts, modes):
        check_time()
        task = expose(BOX[0], item)
        if not task:
            sampler.stats["hidden"] += 1
            continue
        target, claim, hole = task
        sig = target.identity()
        if sig in seen:
            sampler.stats["duplicate"] += 1
            continue
        seen.add(sig)
        record = dict(
            id=sig,
            seed=seed,
            index=i,
            q=target.public(),
            source=asdict(item),
            raw=claim.public(),
            expose=hole,
        )
        for name, agenda in zip(("before", "after"), BOX[1:], strict=True):
            outcome = attempt(agenda, task, item, cap, rounds)
            sampler.stats[name + "_" + outcome["mode"]] += 1
            record[name] = outcome
        records.append(record)
    sampler.stats["targets"] = len(records)
    return seed, sampler.stats, records


def summarize(rows, old, added):
    outcomes = {
        k: {d["id"]: dict(won=bool(d[k]["steps"])) for d in rows} for k in ("before", "after")
    }
    audit = {x["id"]: x for x in rows}

    def analyze(samples):
        ids = [r["id"] for r in samples]
        a = Counter(r["before"]["mode"] for r in samples)
        b = Counter(r["after"]["mode"] for r in samples)
        used = Counter()
        changed = []
        lost = []
        for r in samples:
            if r["after"]["steps"] and not r["before"]["steps"]:
                used.update(set(r["after"]["steps"]) & added)
                changed.append(r["id"])
            if r["before"]["steps"] and not r["after"]["steps"]:
                lost.append(r["id"])
        return dict(
            n=len(ids),
            before=a,
            after=b,
            gained=changed,
            lost=lost,
            used=used,
            gained_using=sum(
                r["id"] in changed and bool(set(r["after"]["steps"]) & added) for r in samples
            ),
            contrast=comparison(outcomes, audit, ids, ["after"], ["before"]) if ids else None,
        )

    main = [
        r
        for r in rows
        if r["id"] not in old and "direct" not in (r["before"]["mode"], r["after"]["mode"])
    ]
    return dict(
        all=analyze(rows),
        fresh=analyze(main),
        modes={
            k: analyze([r for r in main if r["source"]["mode"] == k])
            for k in sorted({r["source"]["mode"] for r in main})
        },
    )


def certify(arena, folder, side, rows, separate):
    folder.mkdir()
    selected = []
    triples = []
    for row in rows:
        result = row[side]
        if not result["steps"]:
            continue
        label = "closed." + row["id"]
        if label in arena.raw.assertions:
            label = "replicate." + row["id"]
        q = Claim.read(row["q"])
        triples.append((label, q, result["steps"]))
        if row["id"] in separate or result["mode"] != "structural":
            continue
        keys = ("seed", "index", "q", "id", "source", "raw", "expose")
        selected.append(dict(label=label, short=[], **{k: row[k] for k in keys}, **result))
    cert = export(arena, folder / "found.mm", triples)
    file = folder / "selected.jsonl.gz"
    dump(file, selected)
    write(
        folder / "summary.json",
        dict(
            library=arena.base,
            certificate=cert,
            selected=checksum(file),
            candidates=len(selected),
            solved=len(triples),
        ),
    )
    print(side, len(triples), "structural new", len(selected), flush=True)


def run(a):
    inputs = [a.source, a.before, a.after]
    guard(a.base, a.out, *inputs, *a.exclude)
    a.out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    arenas = [Arena(a.base, p) for p in inputs]
    if not arenas[2].text.startswith(arenas[1].text) or not arenas[1].text.startswith(
        arenas[0].text
    ):
        raise ValueError("policies must be evaluated on nested libraries")
    old = set()
    for d in a.exclude:
        if d.is_file():
            old.update(t["id"] for t in load(d))
        else:
            meta = read(d / "summary.json")
            if (
                meta["selected"] != checksum(d / "selected.jsonl.gz")
                or confirmed(d / "found.mm")["sha256"] != meta["certificate"]["sha256"]
            ):
                raise ValueError("unknown previous generation")
            old.update(t["id"] for t in load(d / "selected.jsonl.gz"))
    jobs = [
        (i, a.attempts, a.modes, a.width, a.cap, a.rounds) for i in range(a.seed, a.seed + a.graphs)
    ]
    hist = {}
    cases = []
    with ProcessPoolExecutor(a.workers, initializer=init, initargs=(a.base, inputs)) as pool:
        for seed, stats, rows in pool.map(sim, jobs):
            check_time(a.out)
            hist[seed] = stats
            cases.extend(rows)
            print(seed, len(rows), "after", stats["after_structural"], flush=True)
    # Keep the first occurrence, chosen without reference to any outcome.
    unique = {}
    for row in cases:
        unique.setdefault(row["id"], row)
    rows = list(unique.values())
    added = set(arenas[2].labels) - set(arenas[1].labels)
    report = summarize(rows, old, added)
    dump(a.out / "ledger.jsonl.gz", cases)
    dump(a.out / "distinct.jsonl.gz", rows)
    results = dict(
        libraries=[arena.base for arena in arenas],
        prefix=sorted(added),
        history=len(old),
        config=dict(modes=a.modes, cap=a.cap, rounds=a.rounds, width=a.width),
        attempts=a.attempts * a.graphs,
        raw=len(cases),
        unique=len(rows),
        hist=hist,
        ledger=checksum(a.out / "ledger.jsonl.gz"),
        distinct=checksum(a.out / "distinct.jsonl.gz"),
        seconds=round(perf_counter() - start, 3),
        groups=report,
    )
    write(a.out / "analysis.json", results)
    print(report["fresh"]["contrast"], flush=True)
    for lib, side in zip(arenas[1:], ("before", "after"), strict=True):
        certify(lib, a.out / side, side, rows, old)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for x in ("base", "source", "before", "after", "out"):
        p.add_argument(x, type=Path)
    p.add_argument("--exclude", nargs="*", type=Path, default=[])
    p.add_argument("--seed", type=int, default=3340000)
    p.add_argument("--graphs", type=int, default=8)
    p.add_argument("--attempts", type=int, default=2000)
    p.add_argument("--modes", nargs="+", default=["grammar", "shuffle", "mutation", "wiring"])
    p.add_argument("--width", type=int, default=19)
    p.add_argument("--cap", type=int, default=20)
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--workers", type=int, default=4)
    run(p.parse_args())
