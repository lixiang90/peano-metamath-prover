"""Retrieve previously proved abstractions at the actual frontiers of failed searches.

The counterfactual closure score is an inexpensive proposal heuristic. Admission
to the library still requires new, full searches on two different sets of graphs.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from math import log1p
from pathlib import Path
from random import Random
from time import perf_counter

from .core import Arena, Claim, Game, export, label_for, resolve
from .records import check_time, checksum, read, write, dump, load, guard
from .pack import validated
from .evaluate import panel
from .search import run
from .mine import candidates
from .novelty import internal
from .produce import one
from .official import confirmed


def catalog(lib, out, items, **kw):
    cert = export(
        lib, out / "candidates.mm", ((r["label"], Claim.read(r["q"]), r["steps"]) for r in items)
    )
    file = out / "candidates.jsonl.gz"
    dump(file, items)
    write(out / "summary.json", dict(count=len(items), certificate=cert, sha=checksum(file), **kw))


def collect(a):
    start = perf_counter()
    guard(a.base, a.out, *a.graphs, *([a.previous] if a.previous else []))
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.previous)
    tested = set()
    accepted = {}
    origin = defaultdict(set)

    @lru_cache(maxsize=65536)
    def eligible(q):
        if q.facts or q.words() > a.words or q.identity() in lib.direct_keys:
            return False
        return not one(Game(lib, q))

    for f in a.graphs:
        for r in validated(f):
            if not r["eligible"] or r["q"][1]:
                continue
            if len(tested) % 500 == 0:
                check_time()
            pair = (r["id"], tuple(r["steps"]))
            if pair in tested:
                continue
            tested.add(pair)
            for pos, q, n in internal(lib, Claim.read(r["q"]), r["steps"]):
                if n <= 1 or n > a.height or not eligible(q):
                    continue
                k = q.identity()
                path = r["steps"][pos : pos + n]
                if k not in accepted or len(path) < len(accepted[k]["steps"]):
                    if not Game(lib, q).complete(path):
                        continue
                    accepted[k] = dict(
                        id=k, label="lemma." + k, q=q.public(), steps=path, words=q.words()
                    )
                origin[k].add((r["seed"], r["id"]))
    rows = []
    for k, d in accepted.items():
        parents = sorted({s for s, ident in origin[k]})
        sources = sorted({ident for s, ident in origin[k]})
        rows.append(
            d
            | dict(
                parents=parents,
                sources=sources,
                order=(1 + log1p(len(parents))) / (1 + 0.05 * d["words"]),
            )
        )
    # Keep both recurring facts and rare short discoveries.
    rng = Random(a.seed)
    rng.shuffle(rows)
    rows.sort(key=lambda r: -r["order"])
    if len(rows) > a.max_pool:
        m = a.max_pool * 3 // 4
        rows = rows[:m] + rng.sample(rows[m:], a.max_pool - m)
    catalog(
        lib,
        a.out,
        rows,
        available=len(accepted),
        traces=len(tested),
        config=dict(words=a.words, max_nodes=a.height, seed=a.seed),
        inputs={str(f): checksum(f / "summary.json") for f in a.graphs},
        seconds=round(perf_counter() - start, 2),
    )
    print("traces", len(tested), "available", len(accepted), "pool", len(rows), flush=True)


def constraints(term, free, addr=()):
    if isinstance(term, tuple):
        for i, t in enumerate(term):
            yield from constraints(t, free, addr + (i,))
    elif not isinstance(term, int) and term not in free:
        yield addr, term


class Index:
    """Intersect rigid symbols at matching syntax addresses using integer bit sets."""

    def __init__(self, lib, labels):
        self.labels = labels
        self.fixed = defaultdict(int)
        self.hit = defaultdict(int)
        self.full = (1 << len(labels)) - 1
        for j, name in enumerate(labels):
            q = lib.rules_as_claims[name]
            if q.facts:
                raise ValueError("expected a closed macro")
            for pos, t in constraints(q.goal, dict(q.types)):
                self.fixed[pos] |= 1 << j
                self.hit[pos, t] |= 1 << j

    def matches(self, goal):
        allowed = self.full
        for pos, t in constraints(goal, ()):
            allowed &= ~self.fixed.get(pos, 0) | self.hit.get((pos, t), 0)
            if not allowed:
                return
        while allowed:
            low = allowed & -allowed
            allowed ^= low
            yield low.bit_length() - 1


class Visit(Game):
    def __init__(self, lib, q):
        super().__init__(lib, q)
        self.states = []

    def actions(self, state):
        # Read-only instrumentation during search in the old library.
        self.states.append(state)
        return super().actions(state)


def start(base, previous, candidate):
    global OLD, LIB, IDX
    guard(base, candidate, *([previous] if previous else []))
    OLD = Arena(base, previous)
    LIB = Arena(base, candidate)
    if not LIB.text.startswith(OLD.text):
        raise ValueError("wrong snapshot")
    IDX = Index(LIB, LIB.lemmas[len(OLD.lemmas) :])


def attempt(job):
    ident, q, k, cap = job
    game = Visit(OLD, q)
    r = run(game, limit=k)
    proof = Game(LIB, q)
    stats = Counter()
    rescued = {}
    stats["before"] += int(r.won)
    rng = Random(int(ident, 16))
    if r.won:
        return ident, r.path, stats, rescued
    for j, s in enumerate(game.states):
        if not s.path or len(s.goals) != 1:
            continue
        g = resolve(s.goals[0], s.env)
        if isinstance(g, int) or g == q.goal:
            continue
        stats["frontiers"] += 1
        choices = list(IDX.matches(g))
        if len(choices) > cap:
            choices = rng.sample(choices, cap)
            stats["sampled"] += 1
        for i in choices:
            if i in rescued:
                continue
            stats["tested"] += 1
            a = IDX.labels[i]
            result = proof.apply(s, a)
            if not proof.closed(result):
                continue
            # Direct answers are never evidence for use as a bridge.
            if proof.closed(proof.apply(proof.root, a)):
                stats["direct"] += 1
                continue
            if not proof.complete(result.path):
                raise ValueError("failed to reconstruct a closure")
            rescued[i] = (j + 1, result.path)
    return ident, r.path, stats, rescued


def score(a):
    started = perf_counter()
    guard(a.out, a.base, a.library, a.panel, *([a.previous] if a.previous else []))
    a.out.mkdir(parents=True, exist_ok=False)
    pool = candidates(a.library)
    src = a.library / "candidates.mm"
    lib = Arena(a.base, src)
    old = Arena(a.base, a.previous)
    if tuple(row["label"] for row in pool) != lib.lemmas[len(old.lemmas) :]:
        raise ValueError("misaligned index")
    queries = dict(panel(a.panel / "questions.jsonl.gz"))
    read(a.panel / "audit.json")
    if any(q.facts for q in queries.values()):
        raise ValueError("closed search intervention only")
    counts = Counter()
    ledger = []
    credit = defaultdict(list)
    certs = {}
    with ProcessPoolExecutor(
        a.workers, initializer=start, initargs=(a.base, a.previous, src)
    ) as workers:
        jobs = [(key, q, a.limit, a.width) for key, q in queries.items()]
        for k, baseline, c, wins in workers.map(attempt, jobs, chunksize=8):
            q = queries[k]
            counts.update(c)
            cases = []
            counts["rescuable"] += bool(wins)
            for index, (position, path) in wins.items():
                label = label_for(q, path)
                certs[label] = (label, q, path)
                cases.append((index, position, label))
                credit[index].append(k)
            ref = label_for(q, baseline) if baseline else None
            if ref:
                certs[ref] = (ref, q, baseline)
            ledger.append(dict(id=k, before=ref, rescues=cases))
            if len(ledger) % 256 == 0:
                check_time()
                print("probed", len(ledger), len(credit), len(certs), flush=True)
    cert = export(lib, a.out / "solutions.mm", certs.values())
    file = a.out / "frontiers.jsonl.gz"
    dump(file, ledger)
    write(
        a.out / "trial.json",
        dict(
            counts=counts,
            attempts=len(ledger),
            candidates=len(credit),
            hypotheses=len(pool),
            certificate=cert,
            sha=checksum(file),
            panel=checksum(a.panel / "questions.jsonl.gz"),
            library=checksum(src),
            limit=a.limit,
            seconds=round(perf_counter() - started, 2),
        ),
    )
    print(counts, "candidates", len(credit), flush=True)


def select(a):
    guard(a.base, a.out, a.library, a.panel, *([a.previous] if a.previous else []))
    info = read(a.out / "trial.json")
    file = a.out / "frontiers.jsonl.gz"
    if (
        checksum(file) != info["sha"]
        or confirmed(a.out / "solutions.mm")["sha256"] != info["certificate"]["sha256"]
        or checksum(a.panel / "questions.jsonl.gz") != info["panel"]
        or checksum(a.library / "candidates.mm") != info["library"]
    ):
        raise ValueError("uncertified screening")
    pool = candidates(a.library)
    audit = read(a.panel / "audit.json")
    cover = defaultdict(set)
    for row in load(file):
        for j, pos, label in row["rescues"]:
            cover[j].add(row["id"])
    selects = []
    hit = Counter()
    for _ in range(min(a.keep, len(cover))):

        def gain(j):
            return (
                sum(1 / (1 + hit[k]) for k in sorted(cover[j])),
                len({audit[k]["seed"] for k in cover[j]}),
                -pool[j]["words"],
                -j,
            )

        j = max(cover, key=gain)
        impact = gain(j)
        useful = cover.pop(j)
        selects.append(pool[j] | dict(rescued=sorted(useful), graphs=impact[1], score=impact[0]))
        hit.update(useful)
    lib = Arena(a.base, a.previous)
    catalog(lib, a.out, selects, trial=checksum(a.out / "trial.json"))
    print("selected", len(selects), "possible recoveries", len(hit), flush=True)
    for r in selects[:4]:
        print(len(r["rescued"]), r["graphs"], Claim.read(r["q"]).describe(), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("op", choices=["collect", "score", "select"])
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--previous", type=Path)
    p.add_argument("--graphs", nargs="*", type=Path, default=[])
    p.add_argument("--panel", type=Path)
    p.add_argument("--library", type=Path)
    p.add_argument("--words", type=int, default=42)
    p.add_argument("--height", type=int, default=18)
    p.add_argument("--seed", type=int, default=3258899)
    p.add_argument("--max-pool", type=int, default=2400)
    p.add_argument("--keep", type=int, default=48)
    p.add_argument("--width", type=int, default=28)
    p.add_argument("--limit", type=int, default=16)
    p.add_argument("--workers", type=int, default=5)
    a = p.parse_args()
    {"collect": collect, "score": score, "select": select}[a.op](a)
