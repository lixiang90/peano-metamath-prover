"""A sealed public problem stream shared by all policy endpoints.

Generation is blind to every outcome. Later filtering reads only public
statement keys. The optional proof graph oracle remains in a separate file.
"""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from types import SimpleNamespace

from .behavior import sample
from .chronicle import agenda_for, checked_blocks, verify_blocks
from .circuits import build
from .core import Arena, Claim, Game
from .horizon import read_world
from .other_streams import sample_cases
from .produce import one
from .records import EXE, check_time, checksum, dump, guard, key, load, read, write
from .surface import undirected


def draw(args):
    a, mechanism, group, seed = args
    lib = Arena(a.base, a.initial)
    check_time(a.out)
    oracle = {}
    if mechanism == "graph":
        gen = build(lib, seed, None, "diverse")
        raw = []
        for j, q, steps, piece in gen.grow(a.joins):
            check_time(a.out)
            if piece.depth < a.depth or not Game(lib, q).complete(steps):
                continue
            k = q.identity()
            if k in oracle:
                continue
            oracle[k] = steps
            raw.append(dict(id=k, seed=seed, index=j, q=q.public()))
        report = dict(gen.stats)
    else:
        ag = agenda_for(lib)
        if mechanism == "behavior":
            cfg = SimpleNamespace(
                samples=a.samples,
                width=a.width,
                variables=a.variables,
                ground=9,
                extend=6,
                alphabet=3,
                probes=26,
                bridges=0,
                fanout=8,
                flat=True,
                limit=a.pool,
                shuffle_pairs=a.shuffle_pairs,
            )
            report, raw = sample(ag, cfg, seed)
        elif mechanism == "mixed":
            cfg = SimpleNamespace(
                generator="mixed", samples=a.mutations, width=a.cost, limit=a.pool
            )
            report, raw = sample_cases(ag, cfg, seed)
        else:
            raise ValueError(mechanism)
    Random(200_000_000 + seed).shuffle(raw)
    usable = []
    excluded = Counter()
    for r in raw:
        check_time(a.out)
        q = Claim.read(r["q"])
        if q.identity() != r["id"]:
            raise ValueError("bad public target")
        if mechanism != "graph" and q.words() > a.cost:
            excluded["long"] += 1
            continue
        if one(Game(lib, q)):
            excluded["initial_direct"] += 1
            continue
        usable.append(
            dict(
                r,
                group=group,
                mechanism=mechanism,
                config=(
                    dict(work=a.work, limit=a.nodes, width=a.beam)
                    if mechanism == "graph"
                    else dict(cap=a.cap, rounds=a.rounds, preference="walk")
                ),
            )
        )
    return (
        usable,
        dict(
            seed=seed,
            mechanism=mechanism,
            group=group,
            raw=len(raw),
            usable=len(usable),
            excluded=excluded,
            report=report,
        ),
        oracle,
    )


def generate(a):
    inputs = [a.base, a.initial, a.out]
    guard(*inputs)
    a.out.mkdir(parents=True, exist_ok=False)
    offsets = {"behavior": 0, "mixed": 10000, "graph": 20000}
    if not 3600000 <= a.seed < 3900000 or a.seed // 100000 == 37:
        raise ValueError("use fresh development or test seeds")
    jobs = [
        (a, mode, j, a.seed + offsets[mode] + j) for j in range(a.groups) for mode in a.mechanisms
    ]
    pool = []
    private = {}
    meta = []
    with ProcessPoolExecutor(
        a.workers, initializer=guard, initargs=tuple(inputs), max_tasks_per_child=1
    ) as workers:
        for rows, stats, oracle in workers.map(draw, jobs):
            print(stats["mechanism"], stats["seed"], len(rows), flush=True)
            pool.extend(rows)
            meta.append(stats)
            for k, path in oracle.items():
                private.setdefault(k, path)
    file = a.out / "stream.jsonl.gz"
    hidden = a.out / "witnesses.jsonl.gz"
    dump(file, pool)
    dump(hidden, (dict(id=k, steps=s) for k, s in private.items()))
    write(
        a.out / "draw.json",
        dict(
            origin=checksum(a.initial),
            groups=meta,
            stream=checksum(file),
            witnesses=checksum(hidden),
            config={k: v for k, v in vars(a).items() if not isinstance(v, Path)},
        ),
    )


def exposure(paths, *, identity=undirected):
    """Exclude even unproved and unselected public proposals, and their reverses."""
    seen = set()
    provenance = {}
    for path in paths:
        if (path / "report.json").exists():
            report = read(path / "report.json")
            file = path / "events.jsonl.gz"
            if checksum(file) != report["events"]:
                raise ValueError("changed exposure history")
            for g in load(file):
                seen.update(identity(Claim.read(r["q"])) for r in g["pool"])
            provenance[str(path)] = report["events"]
        elif (path / "world.json").exists():
            source = read_world(path)
            for g in source["rounds"]:
                for row in load(path / f"p{g['generation']}.jsonl.gz"):
                    seen.add(identity(Claim.read(row["q"])))
            provenance[str(path)] = key([g["pool"] for g in source["rounds"]])
        elif (path / "draw.json").is_file():
            file = path / "stream.jsonl.gz"
            if checksum(file) != read(path / "draw.json")["stream"]:
                raise ValueError("altered exposure stream")
            seen.update(identity(Claim.read(r["q"])) for r in load(file))
            provenance[str(path)] = checksum(file)
        elif (path / "panel.jsonl.gz").is_file():
            file = path / "panel.jsonl.gz"
            if checksum(file) != read(path / "summary.json")["panel"]:
                raise ValueError("altered public panel")
            seen.update(identity(Claim.read(r["q"])) for r in load(file))
            provenance[str(path)] = checksum(file)
        else:
            raise ValueError(f"unrecognized exposure source {path}")
    return seen, provenance


def folders(roots):
    out = []
    for p in roots:
        if any(
            (p / f).exists() for f in ("report.json", "world.json", "panel.jsonl.gz", "draw.json")
        ):
            out.append(p)
        else:
            paths = sorted(
                d
                for d in p.iterdir()
                if d.is_dir() and ((d / "report.json").exists() or (d / "world.json").exists())
            )
            if not paths:
                raise ValueError(f"empty history {p}")
            out.extend(paths)
    return out


def filter_rows(a):
    guard(a.stream, a.out, *a.exclude)
    a.out.mkdir(parents=True, exist_ok=False)
    meta = read(a.stream / "draw.json")
    file = a.stream / "stream.jsonl.gz"
    if checksum(file) != meta["stream"]:
        raise ValueError("changed public stream")
    seen, provenance = exposure(folders(a.exclude))
    old = len(seen)
    selected = []
    counts = Counter()
    dropped = Counter()
    for row in load(file):
        check_time(a.out)
        mechanism = row["mechanism"]
        key0 = f"{mechanism}-{row['group']}"
        if counts[key0] >= a.take:
            continue
        q = Claim.read(row["q"])
        if q.identity() != row["id"]:
            raise ValueError("public target changed")
        k = undirected(q)
        if k in seen:
            dropped[mechanism] += 1
            continue
        seen.add(k)
        counts[key0] += 1
        selected.append(row)
    if not selected:
        raise ValueError("no fresh tasks")
    output = a.out / "panel.jsonl.gz"
    dump(output, selected)
    report = dict(
        origin=meta["origin"],
        stream=meta["stream"],
        panel=checksum(output),
        n=len(selected),
        seen=old,
        sources=provenance,
        counts=counts,
        dropped=dropped,
        take=a.take,
    )
    write(a.out / "summary.json", report)
    print("observed", old, "removed", dropped, "retained", counts, flush=True)


def witness(a):
    guard(a.base, a.initial, a.stream, a.out, EXE)
    info = read(a.stream / "draw.json")
    meta = read(a.out / "summary.json")
    file = a.stream / "witnesses.jsonl.gz"
    panel = a.out / "panel.jsonl.gz"
    if (
        info["witnesses"] != checksum(file)
        or meta["stream"] != info["stream"]
        or meta["panel"] != checksum(panel)
        or checksum(a.initial) != meta["origin"]
    ):
        raise ValueError("incorrect witness file")
    rows = [r for r in load(panel) if r["mechanism"] == "graph"]
    paths = {r["id"]: r["steps"] for r in load(file)}
    lib = Arena(a.base, a.initial)
    blocks = checked_blocks(
        lib, (("target." + r["id"], Claim.read(r["q"]), paths[r["id"]]) for r in rows)
    )
    certs = verify_blocks(lib, a.out, blocks)
    write(a.out / "witness.json", dict(panel=meta["panel"], proofs=certs, n=len(rows)))
    print("verified", len(rows))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    g = sub.add_parser("draw")
    f = sub.add_parser("filter")
    w = sub.add_parser("witness")
    for s in (g, w):
        s.add_argument("base", type=Path)
        s.add_argument("initial", type=Path)
    for s in (f, w):
        s.add_argument("stream", type=Path)
    for s in (g, f, w):
        s.add_argument("out", type=Path)
    g.add_argument(
        "--mechanisms",
        nargs="+",
        choices=("behavior", "mixed", "graph"),
        default=["behavior", "mixed", "graph"],
    )
    g.add_argument("--seed", type=int, required=True)
    g.add_argument("--shuffle-pairs", action="store_true")
    for k, v in dict(
        groups=6,
        samples=16000,
        width=12,
        variables=4,
        cost=19,
        pool=680,
        cap=32,
        rounds=4,
        mutations=4800,
        joins=2000,
        depth=3,
        nodes=24,
        work=16000,
        beam=16,
        workers=4,
    ).items():
        g.add_argument("--" + k, type=int, default=v)
    f.add_argument("--take", type=int, default=64)
    f.add_argument("--exclude", type=Path, nargs="*", default=[])
    a = p.parse_args()
    {"draw": generate, "filter": filter_rows, "witness": witness}[a.action](a)
