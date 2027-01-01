"""Merge only independently certified inference rules. Record prior coverage explicitly."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from evolution.match import Table
from evolution.proof import Derivation, replay
from evolution.synthesis import action_count
from evolution.terms import alpha_shape

from .common import (
    bases,
    cli,
    declare,
    finish,
    historical,
    load_base,
    old_book,
    origins,
    parallel,
    pending,
    questions,
    require,
    seal,
    surface,
)
from .generate import validate


def unique(g, source):
    pool = {}
    for label, rows in source:
        for v in rows:
            d = Derivation.read(v["derivation"])
            tag = d.q.tag()
            if tag != v["tag"]:
                raise ValueError("mislabeled claim")
            replay(g, g.blueprints, d)
            if any(-1 - j not in d.path for j in range(len(d.q.premises))):
                raise ValueError("unread condition")
            item = pool.setdefault(
                tag,
                dict(
                    tag=tag,
                    proof=d,
                    graphs=0,
                    roots=0,
                    balanced=0,
                    random=0,
                    requests=0,
                    intersection=0,
                    claims=0,
                ),
            )
            x = item["proof"]

            def score(p):
                return (len(p.q.dv), action_count(p.path), len(p.path), p.path)

            if score(d) < score(x):
                item["proof"] = d
            if label == "cut":
                for h in ["graphs", "roots", "balanced", "random"]:
                    item[h] = v[h]
            elif label == "request":
                item.update(
                    requests=len(v["parents"]),
                    intersection=int("intersection" in v["channels"]),
                    claims=v["claims"],
                )
            else:
                raise ValueError("unexpected candidate source")
    return pool


def merge(job):
    a, n, plan = job
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    prior = historical(g, a.root, n)
    if not prior or checksum(old_book(a.root, n)) != plan["historical"][n]:
        raise ValueError("wrong historical pool")
    table = Table(g, [d.q for d in prior])
    raw = Table(g)
    exposed = read(a.tags / n / "public.json.gz")
    if checksum(a.tags / n / "public.json.gz") != plan["previous"][n]:
        raise ValueError("different exclusions")
    keys = set(exposed["statements"])
    shapes = set(exposed["shapes"])
    base = validate(a.produce, n, hidden=False)
    if base["base"] != g.info["sha"] or base["questions.json.gz"] != plan["training"][n]:
        raise ValueError("production origin changed")
    train = questions(a.produce / "public", n)
    memory = Inventory(g, train)
    presented = {q.tag() for q in train}
    stock = []
    for label, src in [("cut", a.cuts), ("request", a.proof)]:
        if require(src, n)["base"] != g.info["sha"] or checksum(src / "complete.json") != plan[label]:
            raise ValueError("wrong input")
        stock.append((label, read(src / n / "catalog.json.gz")))
    raw_pool = unique(g, stock)
    stats = Counter(derived=len(raw_pool), historical=len(prior))
    usable = []
    for i, (tag, record) in enumerate(sorted(raw_pool.items())):
        if not i % 128:
            stop(a.out)
        d = record.pop("proof")
        q = d.q
        if raw.direct(q) is not None:
            raise ValueError("trivial proof")
        if table.direct(q) is not None:
            stats["direct_old"] += 1
            continue
        shape = alpha_shape(q, g.outputs)
        instance = memory.prior(q)
        known = tag in keys
        exact = tag in presented
        # Same display with different disjointness conditions is not fresh.
        stats["same_surface_stricter_history"] += int(exact and instance is None)
        fresh = instance is None and not known and not exact
        stats.update(
            selected=1,
            closed=int(not q.premises),
            production=int(exact),
            prior=int(known),
            covered=int(instance is not None),
            fresh=int(fresh),
            shape_fresh=int(shape not in shapes),
            demand_only=int(not record["roots"]),
            cut_only=int(not record["requests"]),
            overlap=int(bool(record["roots"] and record["requests"])),
        )
        record.update(
            derivation=d.public(),
            shape=shape,
            previous=known,
            production=exact,
            old_shape=shape in shapes,
            instance=instance,
            fresh=fresh,
        )
        usable.append(record)
    write(folder / "catalog.json.gz", usable)
    write(folder / "library.json.gz", [r["derivation"] for r in usable])
    write(folder / "baseline.json.gz", [d.public() for d in prior])
    write(folder / "surface.json.gz", sorted({surface(g, d.q) for d in prior}))
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=stats,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["catalog.json.gz", "library.json.gz", "baseline.json.gz", "surface.json.gz"])
    return n, stats["selected"], stats["fresh"], stats["demand_only"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for name in ("produce", "cuts", "proof", "tags"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    plan = dict(
        origins=origins(a),
        historical={n: checksum(old_book(a.root, n)) for n in a.systems},
        previous={n: checksum(a.tags / n / "public.json.gz") for n in a.systems},
        training={n: validate(a.produce, n, hidden=False)["questions.json.gz"] for n in a.systems},
        cut=checksum(a.cuts / "complete.json"),
        request=checksum(a.proof / "complete.json"),
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        merge,
        jobs,
        [
            *bases(a),
            a.produce / "plan.json",
            a.produce / "public",
            a.cuts,
            a.proof,
            a.tags,
            a.out,
            *(old_book(a.root, n) for n in a.systems),
        ],
        a.workers,
    )
    finish(a.out, a.systems)
