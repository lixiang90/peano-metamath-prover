"""Distill generalized proof rules from two independent sources on the same discovery tasks.

The graph channel only sees random constructions. Public search and individual
continuations are recorded before this step without seeing those constructions.
This stage merges by conclusion, never by an action's mathematical name.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.proof import Derivation, replay, rules
from evolution.synthesis import action_count
from evolution.terms import alpha_shape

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
from .cuts import abstract, apart, random_cuts, tree
from .evidence import layout
from .generate import validate
from .lock import load_lock
from .panel import load_shelves
from .tail import flatten


def preorder(subtree):
    op, children = subtree
    return (op, *(v for child in children for v in preorder(child)))


def subtree(arities, path, address):
    node = tree(arities, path)
    for child in address:
        node = node[1][child]
    return preorder(node)


def portions(arities, path, cfg, rng):
    parts = {}
    stack = [tree(arities, path)]
    while stack:
        node = stack.pop()
        if node[0] < 0:
            continue
        program = preorder(node)
        if 2 <= action_count(program) <= cfg["calls"]:
            parts[program] = True
        stack.extend(node[1])
    for p in random_cuts(arities, path, rng, cfg["samples"], cfg["calls"]):
        parts.setdefault(p, False)
    for x in tuple(parts):
        parts.setdefault(apart(x), parts[x])
    return parts


def records(g, qs, arities, parents, history, baseline, old_len, cfg, n):
    db = rules(g, baseline)
    for j, (q, known, case) in enumerate(zip(qs, parents, history, strict=True)):
        if not j % 64:
            stop()
        paths = [("graph", known, None, False, False)]
        if case["short"][0]:
            paths.append(("solver", case["short"][0], None, False, False))
        for pivot in case["pivots"]:
            path = pivot["response"][0]
            if not path:
                continue
            body = subtree(arities, path, pivot["address"])
            if list(flatten(g, baseline, q, body).path) != pivot["body"]:
                raise ValueError("changed pivot")
            enabled = "without" in pivot and not pivot["without"][0]
            paths.append(("recovery", path, body, pivot["flexible"], enabled))
        for code, path, body, flex, enabled in paths:
            d = Derivation(q, tuple(path))
            replay(g, g.blueprints if code == "graph" else db, d)
            rng = Random(seed_of("cuts", cfg["seed"], n, j, code, path))
            parts = portions(arities, tuple(path), cfg, rng)
            for program, complete in parts.items():
                labels = {code}
                inherited = any(t >= len(g.blueprints) + old_len for t in program)
                if body is not None and program in (body, apart(body)):
                    labels.add("body")
                    if flex:
                        labels.add("latent")
                if inherited:
                    labels.add("chain")
                    if enabled:
                        labels.add("enabled")
                yield j, program, complete, labels


def distill(g, qs, bank, baseline, old_len, history, parents, layout_, cfg, n):
    clauses = raw(g) + [d.q for d in baseline]
    arities = [len(q.premises) for q in clauses]
    prior = [Derivation.read(r["derivation"]).q for r in bank]
    archive = Inventory(g, clauses + prior)
    seen = {q.tag() for q in [*clauses, *prior]}
    db = rules(g, baseline)
    cache = {}
    items = {}
    counts = Counter()
    for j, program, complete, labels in records(
        g, qs, arities, parents, history, baseline, old_len, cfg, n
    ):
        counts["observed"] += 1
        if program not in cache:
            d = abstract(g, clauses, program, cfg["open"], cfg["words"])
            cache[program] = None
            if d is None:
                continue
            flat = flatten(g, baseline, d.q, d.path)
            if action_count(flat.path) > cfg["expanded"]:
                counts["overlength"] += 1
                continue
            tag = d.q.tag()
            if tag in seen or archive.prior(d.q) is not None:
                counts["covered"] += 1
                continue
            replay(g, db, d)
            replay(g, g.blueprints, flat)
            cache[program] = tag, flat, d.path
        value = cache[program]
        if value is None:
            continue
        tag, flat, compressed = value
        item = items.setdefault(
            tag,
            dict(
                proof=flat,
                short=compressed,
                counts=defaultdict(set),
                batches=set(),
                modes=set(),
                full=set(),
                partial=set(),
                parents=set(),
                first={},
            ),
        )
        for label in sorted(labels):
            item["counts"][label].add(j)
            item["first"].setdefault(label, j)
        item["parents"].add(j)
        item["batches"].add(layout_[j][0])
        item["modes"].add(layout_[j][1])
        item["full" if complete else "partial"].add(j)

        def rank(rep, body):
            return (len(rep.q.dv), action_count(rep.path), len(rep.path), rep.path, body)

        if rank(flat, compressed) < rank(item["proof"], item["short"]):
            item.update(proof=flat, short=compressed)
        if "chain" in labels and ("line" not in item or ("enabled" in labels and not item["line"][2])):
            item["line"] = (j, Derivation(flat.q, compressed).public(), int("enabled" in labels))
    counts.update(programs=len(cache), uncovered=len(items))
    # Retain the highest independent support within each channel separately.
    # A random tie breaker depends only on the candidate and the experiment seed.
    keep = defaultdict(list)
    for label, cap in cfg["keep"].items():
        scores = []
        for tag, row in items.items():
            support = row["counts"].get(label)
            if support:
                num = len({layout_[j][0] for j in support})
                scores.append((-num, -len(support), seed_of(cfg["seed"], label, tag), tag))
        counts["available_" + label] = len(scores)
        for *_, tag in sorted(scores)[:cap]:
            keep[tag].append(label)
    return items, keep, counts


def mine(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    cfg = plan["config"]
    g = load_base(a.root, n)
    folder = a.out / n
    if (
        plan["origins"][n] != g.info["sha"]
        or require(a.continue_from, n)["plan"] != plan["continuations"]
    ):
        raise ValueError("mixed theory or continuation")
    prior = read(a.continue_from / "plan.json")
    old, committed, _, indices = load_shelves(a.lock, n, [prior["config"]["background"]])
    if indices != require(a.continue_from, n)["indices"]:
        raise ValueError("changed background")
    if (
        validate(a.source, n)["base"] != g.info["sha"]
        or validate(a.source, n, False)["questions.json.gz"] != prior["questions"][n]
    ):
        raise ValueError("swapped parent data")
    qs = questions(a.source / "public", n)
    public = questions(a.training / "public", n)
    if checksum(a.training / "public" / n / "questions.json.gz") != plan["training"][n]:
        raise ValueError("different history")
    original = read(a.lock / "banks" / (n + ".json.gz"))["bank"]
    history = read(a.continue_from / n / "history.json.gz")
    parents = read(a.source / "hidden" / n / "witnesses.json.gz")
    where = layout(read(a.source / "hidden" / n / "sampling.json.gz"))
    previous = read(a.tags / n / "public.json.gz")
    if checksum(a.tags / n / "public.json.gz") != plan["tags"][n]:
        raise ValueError("changed tag filters")
    known = set(previous["statements"])
    shapes = set(previous["shapes"])
    baseline = old + committed
    items, keep, stats = distill(g, qs, original, baseline, len(old), history, parents, where, cfg, n)
    tags = {q.tag() for q in public}
    memory = Inventory(g, public)
    stock = []
    paid = Inventory(g, [d.q for d in baseline])
    for k, entry in enumerate(original):
        d = Derivation.read(entry["derivation"])
        if paid.prior(d.q) is None:
            stock.append(dict(**entry, cohort=["reserve"], support={}, original=k))
    stats["reserve"] = len(stock)
    for tag, reasons in sorted(keep.items()):
        row = items[tag]
        d = row["proof"]
        q = d.q
        support = {k: len(v) for k, v in row["counts"].items()}
        shape = alpha_shape(q, g.outputs)
        instance = memory.prior(q)
        fresh = instance is None and tag not in known and tag not in tags
        stats.update(added=1, fresh=int(fresh), closed=int(not q.premises), lineage=int("line" in row))
        r = dict(
            tag=tag,
            derivation=d.public(),
            shape=shape,
            previous=tag in known,
            production=tag in tags,
            old_shape=shape in shapes,
            instance=instance,
            fresh=fresh,
            graphs=len(row["batches"]),
            roots=len(row["parents"]),
            balanced=len(row["full"]),
            random=len(row["partial"]),
            requests=support.get("recovery", 0),
            claims=support.get("body", 0),
            intersection=int(support.get("recovery", 0) > 1),
            support=support,
            cohort=reasons,
            examples=row["first"],
            lineage=row.get("line"),
            compact=row["short"],
            modes=len(row["modes"]),
        )
        stock.append(r)
    stock.sort(key=lambda r: r["tag"])
    if len({v["tag"] for v in stock}) != len(stock):
        raise ValueError("duplicated reserve")
    write(folder / "catalog.json.gz", stock)
    write(folder / "baseline.json.gz", [v.public() for v in baseline])
    write(folder / "library.json.gz", [v["derivation"] for v in stock])
    signatures = {surface(g, row["proof"].q) for row in items.values()}
    write(folder / "surface.json.gz", sorted(signatures))
    info = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=stats,
        old=len(old),
        previous=indices,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, info, ["catalog.json.gz", "baseline.json.gz", "library.json.gz", "surface.json.gz"])
    return (
        n,
        len(stock),
        stats["added"],
        stats["available_body"],
        stats["lineage"],
        round(info["seconds"], 1),
    )


def main():
    p = cli(ArgumentParser(description=__doc__))
    for k in ["source", "continue_from", "training", "tags"]:
        p.add_argument(k, type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    a = p.parse_args()
    load_lock(a.lock)
    run = read(a.continue_from / "plan.json")
    if run["lock"] != checksum(a.lock / "lock.json") or run["limit"] is not None:
        raise ValueError("partial or mixed continuations")
    plan = dict(
        config=read(a.config),
        origins=origins(a),
        continuations=key(run),
        lock=run["lock"],
        training={n: validate(a.training, n, False)["questions.json.gz"] for n in a.systems},
        tags={n: checksum(a.tags / n / "public.json.gz") for n in a.systems},
    )
    declare(a.out, plan)
    paths = [
        *bases(a),
        a.out,
        a.source,
        a.continue_from,
        a.lock / "banks",
        a.lock / "admit",
        a.training / "public",
        a.tags,
    ]
    parallel(mine, [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)], paths, a.workers)
    finish(a.out, a.systems)
