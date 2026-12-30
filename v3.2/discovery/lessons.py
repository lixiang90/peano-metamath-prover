"""Verified multi-decision traces, common-schema rehearsal and interleaving."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from time import perf_counter
import numpy as np

from .core import Arena, Claim, Game, label_for
from .features import Codec, SLOTS, allocate, insert
from .pack import validated
from .records import check_time, checksum, dump, guard, load, read, write
from .official import confirmed
from .search import legal


def init(base, extra):
    global LIB, CODEC
    guard(base, *([extra] if extra else []))
    LIB = Arena(base, extra)
    CODEC = Codec(LIB)


def trace(job):
    ident, fields, path, n, seed = job
    game = Game(LIB, Claim.read(fields))
    rng = Random(int(ident, 16) + seed)
    points = [i for i, s in enumerate(path) if not s.startswith("@")]
    if len(points) > n:
        points = [points[0], *rng.sample(points[1:], n - 1)]
    choices = []
    stats = Counter()
    s = game.root
    for i, step in enumerate(path):
        if i in points:
            opts, _, cut = legal(game, s, shortcuts=True)
            if cut or len(opts) < 2 or not any(o.step == step for o in opts):
                stats["forced_or_elided"] += 1
            else:
                rng.shuffle(opts)
                if len(opts) > SLOTS:
                    right = [o for o in opts if o.step == step]
                    opts = right + [o for o in opts if o.step != step][: SLOTS - 1]
                    rng.shuffle(opts)
                    stats["clipped_actions"] += 1
                action = next(j for j, o in enumerate(opts) if o.step == step)
                entry = CODEC.features(game, s, opts)
                choices.append((entry, action, i))
        s = game.apply(s, step)
        if s is None:
            raise ValueError("non-replayable training trajectory")
    if not game.closed(s):
        raise ValueError("open goals")
    return choices, stats


def empty(count):
    b = allocate(count)
    b["pi"] = np.zeros((count, SLOTS), np.float32)
    b["v"] = np.full((count, SLOTS), -1, np.float32)
    b["cost"] = np.full((count, SLOTS), -1, np.float32)
    b["parent"] = np.zeros(count, np.int32)
    b["idh"] = np.zeros(count, dtype="S32")
    return b


def save_table(lib, codec, b, n, out, info):
    if not n:
        raise ValueError("empty observations")
    table = out / "table.npz"
    np.savez_compressed(table, **{k: v[:n] for k, v in b.items()}, schema=codec.schema)
    meta = dict(
        rows=n,
        library=lib.base,
        codec=codec.fingerprint,
        vocab=codec.vocab,
        labels=list(lib.labels),
        sha=checksum(table),
        **info,
    )
    write(out / "table.json", meta)
    print("states", n, "questions", len(set(b["idh"][:n])), "elapsed", info["seconds"], flush=True)


def verified_successes(paths, lib):
    result = {}
    for folder in paths:
        meta = read(folder / "summary.json")
        if (
            meta["library"] != lib.base
            or meta["certificate"]["sha256"] != confirmed(folder / "solutions.mm")["sha256"]
        ):
            raise ValueError("wrong proof library")
        for name, info in meta["results"].items():
            file = folder / (name + ".jsonl.gz")
            if checksum(file) != info["sha"]:
                raise ValueError("bad trajectory ledger")
            for r in load(file):
                if r["won"]:
                    result.setdefault(r["id"], []).append((r["label"], r["path"]))
    return result


def make(a):
    start = perf_counter()
    guard(a.base, a.out, *a.graphs, *a.exclude, *a.experience, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    codec = Codec(lib)
    blocked = {r["id"] for f in a.exclude for r in validated(f)}
    seen = set()
    exp = verified_successes(a.experience, lib)
    paths = []
    counts = Counter()
    for f in a.graphs:
        for r in validated(f):
            k = r["id"]
            if not r["eligible"] or k in seen or k in blocked:
                continue
            seen.add(k)
            original = r["steps"]
            choices = [p for lab, p in exp.get(k, ()) if lab == label_for(Claim.read(r["q"]), p)]
            if a.independent and not choices:
                counts["no_solve"] += 1
                continue
            if choices:
                counts["reproved"] += 1
            path = min(choices + ([] if a.independent else [original]), key=len)
            counts["shorter"] += int(len(path) < len(original))
            counts["alternate"] += int(path != original)
            paths.append((k, r["q"], path, r["seed"], r["name"]))
    Random(a.seed).shuffle(paths)
    if a.questions:
        paths = paths[: a.questions]
    n = min(a.count or len(paths) * a.points, len(paths) * a.points)
    table = empty(n)
    jobs = [(k, q, p, a.points, a.seed) for k, q, p, _, _ in paths]
    report = []
    i = 0
    print("verified cases", len(paths), "to sample", n, flush=True)
    with ProcessPoolExecutor(a.workers, initializer=init, initargs=(a.base, a.extra)) as pool:
        for index, (entries, stats) in enumerate(pool.map(trace, jobs, chunksize=16)):
            if index % 1000 == 0:
                check_time(a.out)
            if i >= n:
                continue
            counts.update(stats)
            ident, q, p, parent, source = paths[index]
            take = []
            for entry, action, position in entries:
                if i >= n:
                    break
                insert(table, i, entry)
                table["idh"][i] = ident.encode()
                table["parent"][i] = parent
                table["pi"][i, action] = 1.0
                counts["root"] += position == 0
                counts["symbols"] += len(entry[0])
                counts["elided"] += int(entry[2])
                take.append((i, position))
                i += 1
            if take:
                report.append(dict(id=ident, seed=parent, name=source, steps=p, positions=take))
    prov = a.out / "selected.jsonl.gz"
    dump(prov, report)
    save_table(
        lib,
        codec,
        table,
        i,
        a.out,
        dict(
            stats=counts,
            provenance=checksum(prov),
            config={
                k: ([str(x) for x in v] if isinstance(v, list) else str(v))
                for k, v in vars(a).items()
            },
            inputs={
                str(f): checksum(f / "summary.json") for f in (*a.graphs, *a.exclude, *a.experience)
            },
            seconds=round(perf_counter() - start, 2),
        ),
    )


def blend(a):
    start = perf_counter()
    guard(a.base, a.out, *a.tables, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    codec = Codec(lib)
    if len(a.tables) != len(a.counts):
        raise ValueError("provide a sample size for each table")
    n = sum(a.counts)
    b = empty(n)
    rng = np.random.default_rng(a.seed)
    indices = rng.permutation(n)
    i = 0
    info = []
    for f, count in zip(a.tables, a.counts, strict=True):
        meta = read(f / "table.json")
        if meta["codec"] != codec.fingerprint or checksum(f / "table.npz") != meta["sha"]:
            raise ValueError("incompatible features")
        labels = meta.get("labels") or Arena(a.base).labels
        mapping = np.array([0, *(codec.labels[s] for s in labels)], np.int16)
        with np.load(f / "table.npz") as old:
            if not np.array_equal(codec.schema[mapping], old["schema"]):
                raise ValueError("source schema mismatch")
            dest = indices[i : i + count]
            take = rng.choice(meta["rows"], count, replace=count > meta["rows"])
            for k in b:
                data = old[k][take]
                b[k][dest] = mapping[data] if k == "a" else data
        info.append(dict(table=str(f), sha=meta["sha"], sample=count, distinct=len(set(take))))
        i += count
    save_table(
        lib,
        codec,
        b,
        n,
        a.out,
        dict(
            inputs=info,
            seed=a.seed,
            stats=dict(
                unique_cases=len(set(b["idh"])), symbols=int(np.count_nonzero(b["x"][:, :, 0]))
            ),
            seconds=round(perf_counter() - start, 2),
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--extra", type=Path)
    p.add_argument("--graphs", type=Path, nargs="*", default=[])
    p.add_argument("--exclude", type=Path, nargs="*", default=[])
    p.add_argument("--experience", type=Path, nargs="*", default=[])
    p.add_argument("--independent", action="store_true")
    p.add_argument("--tables", type=Path, nargs="*", default=[])
    p.add_argument("--counts", type=int, nargs="*", default=[])
    p.add_argument("--questions", type=int, default=0)
    p.add_argument("--points", type=int, default=4)
    p.add_argument("--count", type=int, default=0)
    p.add_argument("--seed", type=int, default=3240088)
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    (blend if a.tables else make)(a)
