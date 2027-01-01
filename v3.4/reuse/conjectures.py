"""Propose consequences shared across failed searches without reading witnesses."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations
from math import log1p
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.analogy import common, shared
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.match import Table, subsumes
from evolution.terms import Clause, kind, normalize, size

from .common import (
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    require,
    seal,
    surface,
)


def restrict(q, indices):
    """A proposed restriction forgets assumptions. It must be proved again."""
    return normalize(q.goal, tuple(q.premises[i] for i in indices), q.sorts, q.dv)[0]


def paired(g, a, b, rng):
    """Align premises by shared syntax. Randomize the subset and tie order.

    Both requests may carry irrelevant assumptions. Keep a random partial
    alignment before first-order anti-unification, which must subsume both.
    """
    pairs = []
    for i, x in enumerate(a.premises):
        for j, y in enumerate(b.premises):
            if kind(x, a.sorts, g.outputs) == kind(y, b.sorts, g.outputs):
                pairs.append((shared(x, y) + rng.random(), i, j))
    left, right = [], []
    for _, i, j in sorted(pairs, reverse=True):
        if i in left or j in right:
            continue
        if rng.random() < 0.77:
            left.append(i)
            right.append(j)
    # The anti-unifier uses local sorts of the unprojected terms.
    x = Clause(a.goal, tuple(a.premises[i] for i in left), a.sorts, a.dv)
    y = Clause(b.goal, tuple(b.premises[i] for i in right), b.sorts, b.dv)
    q = common(g, x, y)
    if q is not None:
        for parent in (a, b):
            if subsumes(q, parent, g.outputs) is None:
                raise ValueError("projected anti-unification lost a parent")
    return q


def examples(g, requests, ledger, cfg, rng):
    sources = defaultdict(list)
    for i, (answer, events) in enumerate(ledger):
        if answer[0] and events:
            raise ValueError("not a failure")
        for j, pos, depth, pending_count, moves, holes in events:
            sources[j].append((i, depth, pending_count, holes))
    if len(sources) != len(requests):
        raise ValueError("missing parent")
    stats = Counter(observed=len(requests))
    original = Table(g)
    groups = defaultdict(list)
    pool = {}
    rejected = set()

    def offer(q, j, k, how):
        if q is None or q.goal in q.premises or q in rejected:
            return
        if q not in pool:
            if q.words() > cfg["max_words"] or original.direct(q) is not None:
                rejected.add(q)
                return
            pool[q] = [set(), set(), set(), 0, 0]
        parents, targets, methods, clean, few = pool[q]
        methods.add(how)
        for r in (j,) if k is None else (j, k):
            if r in parents:
                continue
            parents.add(r)
            for i, _, count, holes in sources[r]:
                targets.add(i)
                clean += int(holes == 0)
                few += int(count == 1)
        pool[q][3:] = [clean, few]

    for j, q in enumerate(requests):
        if not j % 128:
            stop()
        # Use every input with some probability, including closed demands.
        for k in range(len(q.premises) + 1):
            items = list(combinations(range(len(q.premises)), k))
            keep = rng.sample(items, min(len(items), cfg["per_size"]))
            for indices in keep:
                offer(restrict(q, indices), j, None, "project" if k < len(q.premises) else "observed")
        root = q.goal[0] if isinstance(q.goal, tuple) else -1
        groups[kind(q.goal, q.sorts, g.outputs), root].append(j)
    for group in groups.values():
        if len(group) < 2:
            continue
        for j in group:
            if not j % 128:
                stop()
            q = requests[j]
            for _ in range(cfg["partners"]):
                options = rng.sample(group, min(len(group), cfg["sample"]))
                other = [k for k in options if k != j and sources[j][0][0] != sources[k][0][0]]
                if other:
                    k = max(other, key=lambda i: shared(q.goal, requests[i].goal))
                    proposal = paired(g, q, requests[k], rng)
                    offer(proposal, j, k, "intersection")
    stats.update(generated=len(pool), rejected=len(rejected))
    buckets = defaultdict(list)
    for q, (parents, targets, methods, grounded, single) in pool.items():
        hits = len(targets)
        recurrent = hits > 1
        stats.update(repeated=int(recurrent), paired=int("intersection" in methods))
        channel = "intersection" if "intersection" in methods else ("repeat" if recurrent else "single")
        # A randomized priority favors independent roots, not statement truth.
        strength = (log1p(hits) + 0.55 * log1p(grounded) + 0.28 * log1p(single)) / (1 + log1p(q.words()))
        weight = (0.2 + strength) * (1 + log1p(size(q.goal)) * 0.1)
        rank = rng.expovariate(weight)
        buckets[channel].append((rank, q, sorted(parents), sorted(methods), hits))
    chosen = []
    for channel, count in cfg["quota"].items():
        values = sorted(buckets[channel], key=lambda t: t[0])
        stats["pool_" + channel] += len(values)
        for _, q, parents, methods, hits in values[:count]:
            g.validate(q)
            chosen.append(
                dict(
                    q=q.public(),
                    channel=channel,
                    parents=parents,
                    methods=methods,
                    targets=hits,
                )
            )
        stats["kept_" + channel] += min(len(values), count)
    stats["attempts"] = len(chosen)
    return chosen, stats


def make(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    src = a.source / n
    cfg = plan["config"]
    g = load_base(a.root, n)
    if (
        require(a.source, n)["base"] != g.info["sha"]
        or checksum(a.source / "complete.json") != plan["source"]
    ):
        raise ValueError("wrong obstacle log")
    requests = [Clause.read(r) for r in read(src / "requests.json.gz")]
    selected, stats = examples(
        g, requests, read(src / "ledger.json.gz"), cfg, Random(seed_of("pair", n, cfg["seed"]))
    )
    write(folder / "conjectures.json.gz", selected)
    write(folder / "surface.json.gz", sorted({surface(g, Clause.read(d["q"])) for d in selected}))
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=stats,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["conjectures.json.gz", "surface.json.gz"])
    return n, stats["generated"], stats["paired"], stats["attempts"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("source", type=Path)
    a = p.parse_args()
    plan = dict(config=read(a.config), origins=origins(a), source=checksum(a.source / "complete.json"))
    declare(a.out, plan)
    parallel(
        make,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [*bases(a), a.source, a.out],
        a.workers,
    )
    finish(a.out, a.systems)
