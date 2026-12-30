"""Use a mined partial algebra to propose relationships between random terms.

All equalities here are speculative hashes. No results from this file are
accepted unless replayed independently using only the previous library.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from functools import lru_cache
from itertools import product, combinations
from pathlib import Path
from random import Random

from .cascade import expose, attempt
from .core import Arena, Claim, Game, export, head, rename, resolve, size, tokens
from .finite import Agenda, bind_fixed
from .frame import constructors
from .interfaces import Tools
from .mutate import Proposal, Sampler
from .paths import Renderer
from .records import guard, check_time, checksum, dump, write
from .rotation import rotations


def partitions(n, k):
    if k == 0:
        if n == 0:
            yield ()
    elif k == 1:
        if n >= 1:
            yield (n,)
    else:
        for x in range(1, n - k + 2):
            for tail in partitions(n - x, k - 1):
                yield x, *tail


def universe(ops, maximum, limit=9000):
    """Enumerate a finite ground fragment ordered by cost, stopping at a cap."""
    pool = defaultdict(list)
    count = 0
    for n in range(1, maximum + 1):
        if count >= limit:
            return
        for op, k in ops:
            for sizes in partitions(n - 1, k):
                for args in product(*(pool[j] for j in sizes)):
                    term = (op, *args) if args else op
                    pool[n].append(term)
                    count += 1
                    yield term
                    if count >= limit:
                        return


class Sketch:
    """Congruence closure over just the observed terms and known rewrites."""

    def __init__(self, arena, renderer, terms, public):
        self.index = {}

        def add(t):
            if t in self.index:
                return
            if isinstance(t, tuple):
                for x in t[1:]:
                    add(x)
            self.index[t] = len(self.index)

        for t in terms:
            add(t)
        self.values = list(self.index)
        self.parent = list(range(len(self.index)))
        self.merges = 0
        self.applied = Counter()

        def order(t):
            return size(t), self.index[t]

        game = Game(arena, Claim("", (), tuple(public), ()))
        links = []
        compound = []
        for i, t in enumerate(self.values):
            if not i % 500:
                check_time()
            if isinstance(t, tuple):
                compound.append((i, t[0], tuple(self.index[c] for c in t[1:])))
            for rule, x, y, direct in (*renderer.specific[head(t)], *renderer.generic):
                env = {}
                if bind_fixed(game, x, t, env, rule.types) and game.legal(rule.distinct, env):
                    to = resolve(y, env)
                    if t != to:
                        if to in self.index:
                            if self.join(i, self.index[to]):
                                self.applied[rule.label] += 1
                        elif size(to) <= size(t) + 3:
                            links.append((i, to, rule.label))
        self.iterations = 0
        while True:
            check_time()
            self.iterations += 1
            before = self.merges
            self.table = {}
            for i, op, parts in compound:
                key = (op, *(self.root(p) for p in parts))
                j = self.table.setdefault(key, i)
                self.join(i, j)
            for i, t, label in links:
                j = self.lookup(t)
                if j is not None and self.join(i, j):
                    self.applied[label] += 1
            if before == self.merges:
                break
        best = {}
        for i, t in enumerate(self.values):
            key = self.root(i)
            if key not in best or order(t) < order(best[key]):
                best[key] = t
        self.best = sorted(best.values(), key=order)
        self.brief = dict(
            nodes=len(self.index),
            classes=len(best),
            rounds=self.iterations,
            rules=len(self.applied),
            direct=sum(self.applied.values()),
        )

    def root(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def join(self, i, j):
        i = self.root(i)
        j = self.root(j)
        if i == j:
            return False
        self.parent[max(i, j)] = min(i, j)
        self.merges += 1
        return True

    def lookup(self, t):
        if t in self.index:
            return self.root(self.index[t])
        if not isinstance(t, tuple):
            return None
        vals = tuple(self.lookup(x) for x in t[1:])
        return self.apply(t[0], vals)

    def apply(self, op, vals):
        num = self.table.get((op, *vals))
        return None if num is None else self.root(num)


def draws(ops, symbols, rng, n, width):
    by_size = defaultdict(list)
    valid = [1]
    by_size[1].extend((x, ()) for x in symbols)
    for i in range(1, width + 1):
        for op, k in ops:
            for sizes in partitions(i - 1, k):
                if all(s in valid for s in sizes):
                    by_size[i].append((op, sizes))
        if by_size[i] and i > 1:
            valid.append(i)

    def one(k):
        op, parts = rng.choice(by_size[k])
        return (op, *(one(i) for i in parts)) if parts else op

    for i in range(n):
        if not i % 1000:
            check_time()
        yield one(rng.choice(valid))


def enrich(ground, agenda, rel, h, typ, k):
    """Include intermediate terms outside the original syntax-size radius."""
    lib = agenda.tools.lib
    sample = ground.best[:k]
    terms = dict.fromkeys(ground.values)
    rules = 0
    trials = 0
    for n in dict.fromkeys(row[0] for row in agenda.anchor[h]):
        r = lib.compile(n, 0)
        if (
            r.hypotheses
            or r.distinct
            or set(r.types.values()) != {typ}
            or len(sample) ** len(r.types) > 2048
        ):
            continue
        rules += 1
        for replacements in product(sample, repeat=len(r.types)):
            subst = dict(zip(r.types, replacements, strict=True))
            for t in r.conclusion[1:]:
                terms.setdefault(resolve(t, subst), None)
            trials += 1
    extended = Sketch(lib, rel, terms, ())
    extended.brief.update(
        added=len(extended.index) - len(ground.index),
        instantiations=trials,
        schemas=rules,
        initial=ground.brief,
    )
    return extended


def add_intermediates(lib, renderer, pool, public, limit):
    """Densify only the speculative partition, never the proposal pool."""

    def visit(t):
        if t not in terms:
            if isinstance(t, tuple):
                for child in t[1:]:
                    visit(child)
            terms[t] = None

    terms = {}
    for t in pool:
        visit(t)
    extra = {}
    game = Game(lib, Claim("", (), tuple(public), ()))
    for i, t in enumerate(terms):
        if not i % 500:
            check_time()
        for rule, x, y, _ in (*renderer.specific[head(t)], *renderer.generic):
            if rule.hypotheses:
                continue
            env = {}
            if bind_fixed(game, x, t, env, rule.types) and game.legal(rule.distinct, env):
                target = resolve(y, env)
                if target not in terms and size(target) <= size(t):
                    extra.setdefault(target, None)
                    if len(extra) >= limit:
                        return tuple(extra)
    return tuple(extra)


def collide(agenda, h, typ, rng, a):
    lib = agenda.tools.lib
    rel = Renderer(agenda, h)
    if not rel.ready:
        return
    ops = [
        (op, len(args))
        for op, out, args in constructors(lib)
        if out == typ and all(t == typ for t in args)
    ]
    if not any(k == 0 for _, k in ops) or not any(k > 0 for _, k in ops):
        return
    ground = Sketch(lib, rel, universe(ops, a.ground), ())
    if getattr(a, "extend", 0):
        ground = enrich(ground, agenda, rel, h, typ, a.extend)
    atoms = [ground.lookup(t) for t in ground.best[: a.alphabet]]
    if len(atoms) < 2:
        return
    symbols = [f"arg{i}" for i in range(a.variables)]
    public = tuple((s, typ) for s in symbols)
    assignments = [tuple(rng.choice(atoms) for x in symbols) for i in range(a.probes)]
    columns = {x: tuple(row[i] for row in assignments) for i, x in enumerate(symbols)}

    @lru_cache(None)
    def probe(t):
        if t in columns:
            return columns[t]
        if not isinstance(t, tuple):
            return (ground.lookup(t),) * a.probes
        return tuple(ground.apply(t[0], v) for v in zip(*(probe(child) for child in t[1:])))

    pool = {}
    transform = getattr(a, "transform", None)
    for t in draws(ops, symbols, rng, a.samples, a.width):
        if transform is not None:
            t = transform(t, typ, symbols)
        if t in pool:
            continue
        p = probe(t)
        if p.count(None) <= len(p) // 3 and len(set(p) - {None}) >= (1 if a.flat else 2):
            pool[t] = p
    if getattr(a, "bridges", 0):
        extras = add_intermediates(lib, rel, pool, public, a.bridges)
        sketch = Sketch(lib, rel, (*pool, *extras), public)
        sketch.brief["extra_roots"] = len(extras)
    else:
        sketch = Sketch(lib, rel, pool, public)
    groups = defaultdict(dict)
    tie = {t: rng.random() for t in pool}
    for t in sorted(pool, key=lambda x: (size(x), tie[x])):
        groups[pool[t]].setdefault(sketch.lookup(t), t)
    pairs = []
    for terms in groups.values():
        for x, y in combinations(list(terms.values())[: a.fanout], 2):
            pairs.append((size(x) + size(y), rng.random(), x, y))
    pairs.sort()
    details = dict(
        relation=h,
        typ=typ,
        ground=ground.brief,
        symbolic=sketch.brief,
        random=a.samples,
        retained=len(pool),
        buckets=len(groups),
        collisions=len(pairs),
        representatives=ground.best[: a.alphabet],
    )
    yield details, public, pairs


def init(base, extra):
    global AG
    guard(base, extra)
    AG = Agenda(Tools(Arena(base, extra)))


def sample(agenda, a, seed):
    sampler = Sampler(agenda.tools, seed)
    rng = Random(seed)
    seen = set()
    report = []
    cases = []
    for h, typ in agenda.relations.items():
        for details, public, pairs in collide(agenda, h, typ, rng, a):
            report.append(details)
            jobs = [(name, slot, b) for name, slot, b, t, casts in sampler.jobs if typ in casts]
            if not jobs:
                continue
            choices = [v for v, t in public]
            if getattr(a, "shuffle_pairs", False):
                Random(700_000_000 + seed).shuffle(pairs)
            for j, (cost, _, x, y) in enumerate(pairs):
                check_time()
                if rng.randrange(2):
                    x, y = y, x
                form = (h, x, y)
                fields = [v for v in choices if v in set(tokens(form))]
                if not fields:
                    continue
                source, slot, b = rng.choice(jobs)
                value = rename(form, {rng.choice(fields): b})
                item = Proposal(source, slot, b, value, public, "", "behavior")
                task = expose(agenda, item)
                if not task:
                    continue
                q = task[0]
                k = q.identity()
                if k in seen:
                    continue
                seen.add(k)
                cases.append(dict(seed=seed, index=j, id=k, q=q.public(), source=asdict(item)))
                if len(cases) >= a.limit:
                    break
    return report, cases


def branch(job):
    a, seed = job
    report, cases = sample(AG, a, seed)
    lib = AG.tools.lib
    from .core import freeze

    for record in cases:
        item = Proposal(**{k: freeze(v) for k, v in record["source"].items()})
        record["trials"] = []
        for choice in rotations(item, lib):
            check_time()
            job = expose(AG, choice)
            if not job or job[0] != Claim.read(record["q"]):
                continue
            outcome = attempt(AG, job, choice, a.cap, a.rounds, "walk")
            record["trials"].append(
                dict(source=asdict(choice), expose=job[2], raw=job[1].public(), **outcome)
            )
            if outcome["steps"]:
                break
        if not record["trials"]:
            raise ValueError("unreplayable proposal")
    return seed, report, cases


def run(a):
    guard(a.base, a.extra, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    jobs = [(a, s) for s in range(a.seed, a.seed + a.graphs)]
    data = {}
    reports = {}
    with ProcessPoolExecutor(a.workers, initializer=init, initargs=(a.base, a.extra)) as pool:
        for seed, report, cases in pool.map(branch, jobs):
            reports[seed] = dict(tables=report, exposed=len(cases))
            for c in cases:
                data.setdefault(c["id"], c)
            print(seed, report, len(cases), len(data), flush=True)
    lib = Arena(a.base, a.extra)
    selected = []
    triples = []
    stats = Counter()
    for k, c in data.items():
        hit = c["trials"][-1]
        stats[hit["mode"]] += 1
        if not hit["steps"]:
            continue
        q = Claim.read(c["q"])
        label = ("repeat." if "closed." + k in lib.raw.assertions else "closed.") + k
        triples.append((label, q, hit["steps"]))
        if hit["mode"] == "structural":
            selected.append(
                dict(id=k, q=c["q"], label=label, index=c["index"], seed=c["seed"], short=[], **hit)
            )
    dump(a.out / "ledger.jsonl.gz", data.values())
    dump(a.out / "selected.jsonl.gz", selected)
    cert = export(lib, a.out / "found.mm", triples)
    opts = {k: v for k, v in vars(a).items() if not isinstance(v, Path)}
    write(
        a.out / "summary.json",
        dict(
            stats=stats,
            n=len(data),
            library=lib.base,
            hist=reports,
            preference="walk",
            ledger=checksum(a.out / "ledger.jsonl.gz"),
            selected=checksum(a.out / "selected.jsonl.gz"),
            certificate=cert,
            **opts,
        ),
    )
    print(stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "extra", "out"):
        p.add_argument(k, type=Path)
    for k, v in dict(
        seed=3353000,
        graphs=4,
        workers=4,
        cap=40,
        rounds=5,
        samples=35000,
        width=9,
        ground=9,
        variables=3,
        alphabet=3,
        probes=26,
        limit=160,
        fanout=8,
        extend=0,
        bridges=0,
    ).items():
        p.add_argument("--" + k, type=int, default=v)
    p.add_argument("--flat", action="store_true", help="include constant behavior signatures")
    run(p.parse_args())
