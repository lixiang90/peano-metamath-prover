"""Frozen random survey of libraries learned by independent lineages."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from random import Random
import argparse

from . import behavior
from .audit import comparison
from .cascade import expose
from .core import Arena, Claim, Game, emit, export, size
from .finite import Agenda
from .interfaces import Tools
from .mutate import Sampler
from .official import confirmed
from .produce import one
from .records import guard, check_time, checksum, dump, load, read, write
from .revisit import solve_task


def draw_one(job):
    a, seed = job
    ag = behavior.AG
    report, rows = behavior.sample(ag, a, seed)
    rng = Random(10000000 + seed)
    rng.shuffle(rows)
    sampler = Sampler(ag.tools, seed + 1000000, max(19, a.cost))
    mixed = []
    seen = set()
    for i, item in sampler.sample(
        a.attempts, ["grammar", "shuffle", "mutation", "wiring", "independent", "graft"]
    ):
        check_time()
        if size(item.value) > a.cost:
            continue
        target = expose(ag, item)
        if not target:
            continue
        q = target[0]
        k = q.identity()
        if k in seen:
            continue
        seen.add(k)
        mixed.append(dict(seed=seed, index=i, id=k, q=q.public(), source=asdict(item)))
    return seed, report, rows, mixed


def draw(a):
    guard(a.base, a.initial, a.out, a.protocol)
    a.out.mkdir(parents=True, exist_ok=False)
    jobs = [(a, i) for i in range(a.seed, a.seed + a.groups)]
    panels = []
    stats = {}
    with ProcessPoolExecutor(
        a.workers, initializer=behavior.init, initargs=(a.base, a.initial)
    ) as pool:
        for seed, report, rows, mixed in pool.map(draw_one, jobs):
            counts = {}
            for name, source in (("behavior", rows), ("mixed", mixed)):
                todo = [r for r in source if size(r["source"]["value"]) <= a.cost]
                panels.extend(dict(row, group=name) for row in todo)
                counts[name] = len(todo)
            stats[seed] = dict(report=report, counts=counts)
            print(seed, counts, flush=True)
    archive = a.out / "proposals.jsonl.gz"
    dump(archive, panels)
    cfg = {k: v for k, v in vars(a).items() if isinstance(v, (str, int, float))}
    write(
        a.out / "summary.json",
        dict(
            proposals=checksum(archive),
            stats=stats,
            config=cfg,
            root=confirmed(a.initial)["sha256"],
            protocol=checksum(a.protocol),
        ),
    )


def endpoints(initial, dirs):
    original = confirmed(initial)["sha256"]
    libs = [initial]
    names = ["initial"]
    excluded = set()
    tracked = []
    for path in dirs:
        report = read(path / "lineage.json")
        previous = original
        for i, state in enumerate(report["rounds"], 1):
            ledger = path / f"batch{i}" / "ledger.jsonl.gz"
            if (
                state["input"] != previous
                or checksum(ledger) != read(ledger.parent / "summary.json")["ledger"]
            ):
                raise ValueError("changed trajectory")
            excluded.update(r["id"] for r in load(ledger))
            previous = state["output"]
        last = path / f"shelf{len(report['rounds'])}" / "snapshot.mm"
        if confirmed(last)["sha256"] != previous:
            raise ValueError("changed library")
        libs.append(last)
        names.append(path.name)
        tracked.append(checksum(path / "lineage.json"))
    if len(set(names)) != len(names):
        raise ValueError("library name collision")
    return libs, names, excluded, tracked


def filter_tasks(a):
    guard(a.base, a.initial, *a.dirs, a.proposals, a.out, *a.omit)
    libs, names, excluded, tracked = endpoints(a.initial, a.dirs)
    for path in a.omit:
        excluded.update(r["id"] for r in load(path))
    history = len(excluded)
    systems = [Arena(a.base, k) for k in libs]
    meta = read(a.proposals / "summary.json")
    f = a.proposals / "proposals.jsonl.gz"
    if meta["root"] != systems[0].base or meta["proposals"] != checksum(f):
        raise ValueError("unrelated queries")
    a.out.mkdir(parents=True, exist_ok=False)
    selected = []
    counts = Counter()
    stats = Counter()
    for r in load(f):
        check_time()
        g = (r["group"], r["seed"])
        if counts[g] >= a.take:
            continue
        k = r["id"]
        if k in excluded:
            stats["seen"] += 1
            continue
        excluded.add(k)
        q = Claim.read(r["q"])
        if q.identity() != k or q.facts:
            raise ValueError("invalid proposal")
        if len(q.types) < a.min_variables:
            stats["small"] += 1
            continue
        if any(one(Game(lib, q)) for lib in systems):
            stats["direct"] += 1
            continue
        counts[g] += 1
        selected.append(dict(r, config=dict(cap=32, rounds=4, preference="walk")))
    file = a.out / "panel.jsonl.gz"
    dump(file, selected)
    write(
        a.out / "summary.json",
        dict(
            n=len(selected),
            min_variables=a.min_variables,
            omit={str(p): checksum(p) for p in a.omit},
            counts={str(k): v for k, v in counts.items()},
            removed=stats,
            history=history,
            tracks=tracked,
            queries=checksum(file),
            libraries=dict(zip(names, (lib.base for lib in systems), strict=True)),
            source=meta["proposals"],
        ),
    )
    print("panel", len(selected), history, stats, flush=True)


def worker(job):
    base, library, name, query, out = job
    guard(base, library, query, out)
    lib = Arena(base, library)
    system = Agenda(Tools(lib))
    answers = []
    triples = []
    for c in load(query):
        check_time(out)
        row = solve_task(system, c, allow_missing=True)
        answers.append(dict(row, id=c["id"]))
        if row["steps"]:
            triples.append(("survey." + c["id"], Claim.read(c["q"]), row["steps"]))
    cert = export(lib, out / (name + ".mm"), triples)
    file = out / (name + ".jsonl.gz")
    dump(file, answers)
    print(name, len(triples), flush=True)
    return dict(certificate=cert, ledger=checksum(file))


def inputs(a):
    meta = read(a.panel / "summary.json")
    libs, names, excluded, tracked = endpoints(a.initial, a.dirs)
    query = a.panel / "panel.jsonl.gz"
    if (
        meta["queries"] != checksum(query)
        or meta["tracks"] != tracked
        or meta["libraries"] != {n: checksum(p) for n, p in zip(names, libs, strict=True)}
    ):
        raise ValueError("input changed")
    audit = {c["id"]: c for c in load(query)}
    if len(audit) != meta["n"] or audit.keys() & excluded:
        raise ValueError("overlapping cases")
    return libs, names, query, audit


def solve(a):
    guard(a.base, a.initial, *a.dirs, a.panel, a.out)
    libs, names, query, audit = inputs(a)
    a.out.mkdir(parents=True, exist_ok=False)
    jobs = [(a.base, p, n, query, a.out) for p, n in zip(libs, names, strict=True)]
    with ProcessPoolExecutor(max_workers=min(len(names), a.workers), max_tasks_per_child=1) as pool:
        details = dict(zip(names, pool.map(worker, jobs), strict=True))
    write(a.out / "summary.json", dict(n=len(audit), queries=checksum(query), results=details))


def report(a):
    guard(a.base, a.initial, *a.dirs, a.panel, a.answers, a.out)
    libs, names, query, audit = inputs(a)
    info = read(a.answers / "summary.json")
    if info["queries"] != checksum(query):
        raise ValueError("panel changed")
    original = set(Arena(a.base, a.initial).labels)
    data = {}
    for path, name in zip(libs, names, strict=True):
        lib = Arena(a.base, path)
        added = set(lib.labels) - original
        signed = confirmed(a.answers / (name + ".mm"))
        expected = info["results"][name]
        archive = a.answers / (name + ".jsonl.gz")
        if (
            expected["ledger"] != checksum(archive)
            or expected["certificate"]["sha256"] != signed["sha256"]
        ):
            raise ValueError("wrong results")
        reconstructed = sha256(lib.text.encode("utf8"))
        current = {}
        for c, r in zip(audit.values(), load(archive), strict=True):
            check_time()
            k = c["id"]
            if k != r["id"]:
                raise ValueError("unmatched outcomes")
            q = Claim.read(c["q"])
            path = r["steps"]
            if path:
                reconstructed.update(emit(lib, q, path, "survey." + k).encode("utf8"))
            current[k] = dict(
                won=bool(path),
                used=bool(set(path) & added),
                mode=r["trials"][-1],
                missing="no_projection" in r["trials"],
            )
        if reconstructed.hexdigest() != signed["sha256"]:
            raise ValueError("certificate does not exactly match the ledger")
        data[name] = current

    def analyze(ids):
        rows = {}
        base = names[0]
        for n in names:
            gained = [k for k in ids if data[n][k]["won"] and not data[base][k]["won"]]
            rows[n] = dict(
                solved=sum(data[n][k]["won"] for k in ids),
                modes=Counter(data[n][k]["mode"] for k in ids),
                uses=sum(data[n][k]["used"] for k in ids),
                gain_called=sum(data[n][k]["used"] for k in gained),
                missing=sum(data[n][k]["missing"] for k in ids),
                paired=comparison(data, audit, ids, [n], [base]) if n != base and ids else None,
            )
        common = sum(
            all(data[n][k]["won"] for n in names[1:]) and not data[base][k]["won"] for k in ids
        )
        return dict(n=len(ids), results=rows, common_new=common)

    stats = {"all": analyze(list(audit))}
    for g in ("behavior", "mixed"):
        stats[g] = analyze([k for k, c in audit.items() if c["group"] == g])
    write(a.out, dict(stats=stats, panels=read(a.panel / "summary.json"), certs=info))
    for g, d in stats.items():
        print(
            g,
            d["n"],
            {n: r["solved"] for n, r in d["results"].items()},
            d["common_new"],
            flush=True,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(required=True)
    for name, fn, fields in (
        ("draw", draw, "protocol out"),
        ("filter", filter_tasks, "proposals out"),
        ("solve", solve, "panel out"),
        ("report", report, "panel answers out"),
    ):
        s = sub.add_parser(name)
        s.set_defaults(run=fn)
        for k in ("base", "initial", *fields.split()):
            s.add_argument(k, type=Path)
        if name != "draw":
            s.add_argument("--dirs", type=Path, nargs="+", required=True)
        if name == "filter":
            s.add_argument("--take", type=int, default=40)
            s.add_argument("--omit", type=Path, nargs="*", default=[])
            s.add_argument("--min-variables", type=int, default=0)
        if name == "draw":
            s.set_defaults(flat=True)
            for k, v in dict(
                seed=3359000,
                groups=12,
                attempts=2400,
                cost=15,
                samples=25000,
                width=9,
                ground=9,
                variables=3,
                alphabet=3,
                probes=26,
                limit=1200,
                fanout=8,
                extend=0,
                bridges=0,
            ).items():
                s.add_argument("--" + k, type=int, default=v)
        if name in ("draw", "solve"):
            s.add_argument("--workers", type=int, default=4)
    args = p.parse_args()
    args.run(args)
