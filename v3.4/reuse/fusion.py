"""Grow new theorems from actually useful parents, without looking at measurement streams.

Three stochastic sources share the primitive proof calculus. One takes neighborhoods
of observed interventions. One builds random neighbors of the same parents. The
third also composes two parents that came from independent successful applications.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, write, stop, seed_of
from evolution.match import Heads, choose, subsumes
from evolution.proof import Derivation, replay, rules
from evolution.synthesis import atom, connect, action_count, Limits
from evolution.terms import alpha_shape
from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    parallel,
    pending,
    questions,
    raw,
    require,
    seal,
    surface,
)
from .generate import validate
from .common import origins
from .cuts import abstract
from .diagnostics import ancestor_repeat
from .distill import portions
from .evidence import layout, Use, unrelated
from .joint import outside
from .lock import load_lock
from .stress import history
from .tail import flatten
from .topology import skeleton


def preserved(g, old, entries, path, j):
    """Inline old macros, leaving the new action visible and the premise IDs intact."""
    first = len(g.blueprints)
    boundary = first + len(old)
    stack = []
    for i in reversed(path):
        if i < 0:
            stack.append((i,))
        else:
            if i < first:
                arity = len(g.blueprints[i].statement.premises)
            elif i < boundary:
                arity = len(old[i - first].q.premises)
            elif i == boundary + j:
                arity = len(entries[j].q.premises)
            else:
                raise ValueError("not a singleton intervention")
            args = [stack.pop() for _ in range(arity)]
            if first <= i < boundary:
                d = old[i - first]
                stack.append(
                    tuple(v for token in d.path for v in ((token,) if token >= 0 else args[-1 - token]))
                )
            else:
                stack.append((i, *(v for a in args for v in a)))
    if len(stack) != 1 or boundary + j not in stack[0]:
        raise ValueError("inert inheritance")
    return stack[0]


def seeds(g, old, options, qs, layout_, logs):
    boundary = len(g.blueprints) + len(old)
    occurrences = defaultdict(list)
    book = old + options
    db = rules(g, book)
    for i, (q, source, row) in enumerate(zip(qs, layout_, logs, strict=True)):
        contact, baseline, _, calls, deep = row
        for j, resp, verdict, effective in calls:
            if not effective or not verdict[1]:
                continue
            if contact is not None or baseline[0][0] or not deep:
                raise ValueError("wrong acquisition state")
            path = tuple(resp[0])
            replay(g, db, Derivation(q, path))
            context = outside(g, book, path, [boundary + j])
            if context is None:
                raise ValueError("missing citation")
            flat = flatten(g, book, q, path)
            if any(-1 - k not in flat.path for k in range(len(q.premises))):
                raise ValueError("not a strict proof")
            loop = ancestor_repeat(g, flat)
            if loop != verdict[2]:
                raise ValueError("changed proof")
            occurrences[j].append((Use(i, *source, context), path, not loop))
    return occurrences


class Neighbor:
    """Only typed compatibility, stochastic direction and shared variable constraints."""

    def __init__(self, g, clauses, indices):
        self.entries = Heads(g.outputs, 3)
        self.exits = Heads(g.outputs, 3)
        self.input = []
        self.output = {}
        for i in indices:
            q = clauses[i]
            self.output[i] = atom(q, i)
            self.exits.add(i, q.goal, q.sorts)
            for k, t in enumerate(q.premises):
                self.entries.add(len(self.input), t, q.sorts)
                self.input.append((i, k))

    def extend(self, g, d, rng, limits):
        q = d.q
        if not q.premises or rng.random() < 0.55:
            choices = self.entries.mask(q.goal, q.sorts)
            if not choices:
                return None
            outer, k = self.input[choose(rng, choices)]
            return connect(g.outputs, self.output[outer], k, d, rng, limits)
        k = rng.randrange(len(q.premises))
        options = self.exits.mask(q.premises[k], q.sorts)
        if not options:
            return None
        child = self.output[choose(rng, options)]
        return connect(g.outputs, d, k, child, rng, limits)


def crossing(g, qs, parents, events, x, y):
    """Provenance must be a genuine pair of independent, non-interchangeable parents."""
    if x == y:
        return None
    a, b = parents[x].q, parents[y].q
    if subsumes(a, b, g.outputs) is not None or subsumes(b, a, g.outputs) is not None:
        return None
    for u, _, natural in events[x]:
        if not natural:
            continue
        for v, _, clean in events[y]:
            if clean and unrelated(g, qs, u, v):
                return [u.target, v.target]
    return None


def derive(g, cfg, n, old, parents, qs, uses, guards):
    library = old + parents
    clauses = raw(g) + [d.q for d in library]
    first = len(g.blueprints)
    offset = first + len(old)
    arities = [len(q.premises) for q in clauses]
    db = rules(g, library)
    stats = Counter()
    pool = {}
    rejected = set()
    links = {}

    @lru_cache(maxsize=90000)
    def compatible(x, y):
        return crossing(g, qs, parents, uses, x, y)

    def enter(code, d):
        stats[code + "_generated"] += 1
        if d is None or len(d.q.premises) > cfg["open"] or d.q.words() > cfg["words"]:
            return
        ids = tuple(sorted({i - offset for i in d.path if i >= offset}))
        if len(ids) != (2 if code == "fusion" else 1):
            return
        if len(ids) == 2:
            origin = compatible(*ids)
            if origin is None:
                return
        else:
            x = ids[0]
            origin = [next((u.target for u, _, ok in uses[x] if ok), uses[x][0][0].target)]
        identity = d.q.exact()
        if identity in rejected:
            return
        tag = d.q.tag()
        stats[code + "_formed"] += 1
        if tag not in pool or pool[tag]["d"].q != d.q:
            for guard, archive in guards:
                if archive.prior(d.q) is not None:
                    rejected.add(identity)
                    stats["subsumed_" + guard] += 1
                    return
        primitive = flatten(g, library, d.q, d.path)
        k = action_count(primitive.path)
        if k > cfg["limit"] or any(-1 - i not in primitive.path for i in range(len(d.q.premises))):
            return
        if ancestor_repeat(g, primitive):
            stats["circular"] += 1
            return
        replay(g, db, d)
        # An alternative derivation is never evidence of two-parent composition.
        # The exact path supplying each candidate is saved and rechecked.
        quality = (len(d.q.dv), k, action_count(d.path), d.path)
        if tag not in pool:
            pool[tag] = dict(
                d=primitive, quality=quality, macro=d.path, line=ids, seed=origin, code=code
            )
            links[tag] = Counter()
        elif quality < pool[tag]["quality"]:
            pool[tag].update(
                d=primitive, quality=quality, macro=d.path, line=ids, seed=origin, code=code
            )
        links[tag][code] += 1
        stats[code + "_success"] += 1

    # Local context cuts retain the actual generating episode separately.
    episodes = [(j, u.target, path, ok) for j, hits in sorted(uses.items()) for u, path, ok in hits]
    rng = Random(seed_of("neighborhood", n, cfg["seed"]))
    parents_with_use = sorted(j for j in uses if any(ok for _, _, ok in uses[j]))
    if len(parents_with_use) < 2:
        raise ValueError("not enough precursors")
    each = defaultdict(set)
    for pos, (j, target, path, valid) in enumerate(episodes):
        if pos % 32 == 0:
            stop()
        if not valid:
            continue
        expanded = preserved(g, old, parents, path, j)
        if expanded not in each[j]:
            each[j].add(expanded)
            for version in dict.fromkeys([path, expanded]):
                for snippet in portions(
                    arities, version, {"samples": cfg["draws"], "calls": cfg["max_steps"]}, rng
                ):
                    if offset + j not in snippet:
                        continue
                    d = abstract(g, clauses, snippet, cfg["open"], cfg["words"])
                    enter("context", d)
                    if d is not None and d.q.tag() in pool:
                        row = pool[d.q.tag()]
                        if row["macro"] == d.path and row["code"] == "context":
                            row["seed"] = [target]
    stats.update(
        parents=len(parents_with_use), eligible_uses=sum(v for *_, v in episodes), uses=len(episodes)
    )
    common = Neighbor(g, clauses, range(offset))
    primitive = Neighbor(g, clauses, range(first))
    selected = Neighbor(g, clauses, [offset + j for j in parents_with_use])
    limits = Limits(cfg["open"], cfg["words"], cfg["max_steps"], cfg["coalesce"])
    for code in ("neighbor", "fusion"):
        rng = Random(seed_of("derive", cfg["seed"], n, code))
        for step in range(cfg["attempts"]):
            if not step % 256:
                stop()
            x = rng.choice(parents_with_use)
            start = selected.output[offset + x]
            length = rng.randint(1, cfg["max_steps"] - 1)
            at = rng.randrange(length) if code == "fusion" else -1
            live = start
            for depth in range(length):
                source = selected if depth == at else primitive if rng.random() < 0.5 else common
                made = source.extend(g, live, rng, limits)
                if made is None:
                    if depth < at:
                        continue
                    break
                live = made
                if depth >= at:
                    enter(code, live)
    return pool, links, stats


def catalog(g, n, cfg, pool, links, uses, shapes, stats):
    bins = defaultdict(list)
    for tag, record in pool.items():
        bins[record["code"]].append(tag)
    arities = [len(q.premises) for q in raw(g)]
    stock = []
    for method, tags in sorted(bins.items()):
        rng = Random(seed_of("retain", cfg["seed"], n, method))
        stats[method + "_available"] = len(tags)
        sample = rng.sample(sorted(tags), min(len(tags), cfg["quota"]))
        for tag in sample:
            data = pool[tag]
            d = data["d"]
            code, top = skeleton(arities, d.path)
            hits = [u for j in data["line"] for u, _, ok in uses[j] if ok]
            shape = alpha_shape(d.q, g.outputs)
            stats[method + "_selected"] += 1
            stats["joining"] += int(bool(top["join"]))
            stats["closed"] += int(not d.q.premises)
            stock.append(
                dict(
                    tag=tag,
                    method=method,
                    cohort=[method],
                    derivation=d.public(),
                    compact=data["macro"],
                    parents=data["line"],
                    acquired=data["seed"],
                    support=links[tag],
                    shape=shape,
                    skeleton=key(code),
                    topology=top,
                    graphs=len({u.batch for u in hits}),
                    roots=len({u.target for u in hits}),
                    balanced=0,
                    random=links[tag]["fusion"] + links[tag]["neighbor"],
                    requests=links[tag]["context"],
                    intersection=int(len(links[tag]) > 1),
                    claims=sum(links[tag].values()),
                    sources=sorted(links[tag]),
                    previous=False,
                    production=False,
                    old_shape=shape in shapes,
                    instance=None,
                    fresh=True,
                )
            )
    return sorted(stock, key=lambda r: r["tag"])


def ancestor_data(folder, n):
    bank = read(folder / "banks" / (n + ".json.gz"))
    return (
        [Derivation.read(d) for d in bank["prior"]],
        [Derivation.read(v["derivation"]) for v in bank["bank"]],
    )


def worker(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    folder = a.out / n
    cfg = plan["config"]
    if (
        g.info["sha"] != plan["origins"][n]
        or require(a.needs, n)["base"] != g.info["sha"]
        or checksum(a.source / "public" / n / "questions.json.gz") != plan["questions"][n]
        or checksum(a.source / "hidden" / n / "sampling.json.gz") != plan["schedule"][n]
        or checksum(a.training / n / "questions.json.gz") != plan["memory"][n]
    ):
        raise ValueError("wrong acquisition observations")
    old, parents = ancestor_data(a.lock, n)
    qs = questions(a.source / "public", n)
    schedule = layout(read(a.source / "hidden" / n / "sampling.json.gz"))
    uses = seeds(g, old, parents, qs, schedule, read(a.needs / n / "logs.json.gz"))
    training = questions(a.training, n)
    former = set(raw(g) + [d.q for d in old + parents])
    for book in a.books.values():
        data = read(book / "banks" / (n + ".json.gz"))
        former.update(Derivation.read(d).q for d in data["prior"])
        former.update(Derivation.read(item["derivation"]).q for item in data["bank"])
    guards = [
        ("prior", Inventory(g, sorted(former, key=lambda q: q.exact()))),
        ("training", Inventory(g, training + qs)),
        ("history", history(g, a.archive / n, plan["history"][n])),
    ]
    pool, links, stats = derive(g, cfg, n, old, parents, qs, uses, guards)
    rows = catalog(g, n, cfg, pool, links, uses, {alpha_shape(q, g.outputs) for q in training}, stats)
    # Keep enough evidence to reconstruct exactly why a parent was eligible.
    chosen = {j for r in rows for j in r["parents"]}
    examples = {
        str(j): [
            [u.target, u.batch, u.mode, list(u.context), list(path)] for u, path, ok in uses[j] if ok
        ]
        for j in sorted(chosen)
    }
    write(folder / "catalog.json.gz", rows)
    write(folder / "parents.json.gz", examples)
    write(folder / "baseline.json.gz", [d.public() for d in old])
    write(folder / "library.json.gz", [r["derivation"] for r in rows])
    write(folder / "surface.json.gz", sorted({surface(g, row["d"].q) for row in pool.values()}))
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=stats,
        prior=len(former),
        training=len(training),
        probes=len(qs),
        history=len(guards[-1][1].rows),
        cpu=process_time() - cpu,
        seconds=perf_counter() - tic,
    )
    seal(
        folder,
        note,
        ["catalog.json.gz", "parents.json.gz", "baseline.json.gz", "library.json.gz", "surface.json.gz"],
    )
    return (
        n,
        len(rows),
        *[stats[k + "_available"] for k in ("context", "neighbor", "fusion")],
        round(note["seconds"], 1),
    )


def main():
    p = cli(ArgumentParser(description=__doc__))
    for name in ("needs", "source", "training", "archive"):
        p.add_argument(name, type=Path)
    p.add_argument("--evidence", type=Path, default=HERE / "evidence")
    p.add_argument("--attempts", type=int)
    p.add_argument(
        "--ancestor", type=Path, help="the development lock bound to this specific acquisition run"
    )
    a = p.parse_args()
    cfg = read(a.config)
    if a.attempts is not None:
        cfg["attempts"] = a.attempts
    a.lock = a.ancestor or a.evidence / "future"
    frozen = load_lock(a.lock)
    a.books = {k: a.evidence / k for k in cfg["earlier"]}
    for path in a.books.values():
        load_lock(path)
    run = read(a.needs / "plan.json")
    if (
        frozen["training"]["observed"] != checksum(a.needs / "complete.json")
        or frozen["training"]["book"] != run["book"]
        or run["config"]["source"] != "encounters"
        or read(a.source / "plan.json")["config"]["stage"] != "encounters"
        or run["limit"] is not None
    ):
        raise ValueError("not the frozen development stream")
    plan = dict(
        config=cfg,
        origins=origins(a),
        ancestor=checksum(a.lock / "lock.json"),
        books={k: checksum(v / "lock.json") for k, v in a.books.items()},
        questions=run["questions"],
        observed=checksum(a.needs / "complete.json"),
        schedule={n: validate(a.source, n)["sampling.json.gz"] for n in a.systems},
        history={n: checksum(a.archive / n / "claims.json") for n in a.systems},
        memory={n: validate(a.training, n, False)["questions.json.gz"] for n in a.systems},
    )
    for field in ("schedule", "memory", "history"):
        src = frozen["training" if field == "schedule" else "inputs"][field]
        if any(plan[field][n] != src[n] for n in a.systems):
            raise ValueError("changed archive")
    a.training = a.training / "public"
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    paths = [a.source / "hidden" / n / "sampling.json.gz" for n in a.systems]
    parallel(
        worker,
        jobs,
        [
            *bases(a),
            *paths,
            a.source / "public",
            a.training,
            a.needs,
            a.archive,
            a.lock / "banks",
            *(f / "banks" for f in a.books.values()),
            a.out,
        ],
        a.workers,
    )
    finish(a.out, a.systems)
    print(sum((Counter(require(a.out, n)["counts"]) for n in a.systems), Counter()))
