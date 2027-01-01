"""Prospective exclusions using only past machine statements, never old outcomes.

Reject a proposal when a prior machine claim admits its typed instantiation, even
with assumption reuse. Keep the shortest acyclic proof in the available catalogs.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from evolution.ledger import key, checksum, read, write, stop
from evolution.proof import Derivation
from evolution.known import Inventory
from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    raw,
    require,
    seal,
    surface,
)
from .diagnostics import ancestor_repeat
from .generate import validate
from .inside_dev import inventory
from .lock import load_lock
from .stress import history
from .topology import skeleton


def proposals(books, n):
    for name, path in books.items():
        store = read(path / "banks" / (n + ".json.gz"))
        for i, item in enumerate(store["bank"]):
            yield name, i, item


def independent(g, source, former, previous, training, stats):
    best = {}
    owners = {}
    banned = set()
    for j, (label, i, item) in enumerate(source):
        if not j % 256:
            stop()
        stats["observed"] += 1
        d = Derivation.read(item["derivation"])
        tag = d.q.tag()
        if tag != item["tag"]:
            raise ValueError("claim identity changed")
        if d.q.exact() in banned:
            continue
        if not all(-1 - k in d.path for k in range(len(d.q.premises))):
            stats["unused"] += 1
            continue
        if ancestor_repeat(g, d):
            stats["cycle"] += 1
            continue
        if tag not in best or d.q != best[tag][1].q:
            found = False
            for kind, inv in (("installed", former), ("training", training), ("history", previous)):
                if inv.prior(d.q) is not None:
                    stats[kind] += 1
                    banned.add(d.q.exact())
                    found = True
                    break
            if found:
                continue
        owners.setdefault(tag, []).append((label, i))
        rank = (len(d.q.dv), sum(i >= 0 for i in d.path), len(d.path), d.path, j)
        if tag not in best or rank < best[tag][0]:
            best[tag] = (rank, d, item, label, i)
    arities = [len(bp.statement.premises) for bp in g.blueprints]
    for tag, (_, d, item, label, i) in sorted(best.items()):
        code, shape = skeleton(arities, d.path)
        stats.update(
            accepted=1,
            closed=int(not d.q.premises),
            joining=int(shape["join"] > 0),
            balanced_proof=int(shape["balanced"] > 0),
            combined=int(len(owners[tag]) > 1),
        )
        yield {
            **item,
            "sources": owners[tag],
            "origin": [label, i],
            "topology": shape,
            "skeleton": key(code),
        }


def worker(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    cfg = plan["config"]
    g = load_base(a.root, n)
    if (
        g.info["sha"] != plan["origins"][n]
        or checksum(a.training / n / "questions.json.gz") != plan["memory"][n]
    ):
        raise ValueError("changed collection")
    archive = history(g, a.archive / n, plan["history"][n])
    training = Inventory(g, questions(a.training, n))
    old, early, more, ids = inventory(g, a.books["successor"], n, cfg["prior"], cfg["prefix"])
    former = Inventory(g, raw(g) + [d.q for d in old + early + more])
    stats = Counter()
    rows = list(independent(g, proposals(a.books, n), former, archive, training, stats))
    if len(rows) < 64:
        raise ValueError("no room for a fresh library")
    write(folder / "catalog.json.gz", rows)
    write(folder / "baseline.json.gz", [d.public() for d in old])
    write(folder / "library.json.gz", [r["derivation"] for r in rows])
    write(folder / "surface.json.gz", [surface(g, Derivation.read(r["derivation"]).q) for r in rows])
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=stats,
        previous=ids,
        history=len(archive.rows),
        training=len(training.rows),
        cpu=process_time() - cpu,
        seconds=perf_counter() - tic,
    )
    seal(folder, note, ["catalog.json.gz", "baseline.json.gz", "library.json.gz", "surface.json.gz"])
    return n, len(rows), stats["joining"], stats["history"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("training", type=Path)
    p.add_argument("archive", type=Path)
    p.add_argument("--evidence", type=Path, default=HERE / "evidence")
    a = p.parse_args()
    cfg = read(a.config)
    a.books = {n: a.evidence / n for n in cfg["books"]}
    for path in a.books.values():
        load_lock(path)
    plan = dict(
        config=cfg,
        origins=origins(a),
        books={k: checksum(d / "lock.json") for k, d in a.books.items()},
        history={n: checksum(a.archive / n / "claims.json") for n in a.systems},
        memory={n: validate(a.training, n, False)["questions.json.gz"] for n in a.systems},
    )
    a.training = a.training / "public"
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        worker,
        jobs,
        [
            *bases(a),
            a.archive,
            a.training,
            a.out,
            *(v / "banks" for v in a.books.values()),
            a.books["successor"] / "admit",
        ],
        a.workers,
    )
    finish(a.out, a.systems)
    print(sum((Counter(require(a.out, n)["counts"]) for n in a.systems), Counter()))
