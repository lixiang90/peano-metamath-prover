"""Conjecture stronger claims by typed abstraction or deletion of hypotheses.

Solvers see only the public conjectures. A positive requires a new proof.
Neither the old solution nor an interpretation of an operator is a template.
"""

from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from time import perf_counter
import argparse

from .core import Arena, Claim, Game, tokens, rename
from .records import check_time, write, checksum, guard, dump
from .produce import one
from .pack import validated
from .novelty import index
from .syntax import diagnose


def objects(lib, q):
    """Each possible replacement has a unique grammar sort at every occurrence."""
    kinds = dict(q.types)
    uses = defaultdict(set)

    def visit(t, slot):
        uses[t].add(slot)
        if not isinstance(t, tuple):
            return
        op = t[0]
        typ = kinds.get(op, lib.types.get(op))
        if typ in lib.operators:
            uses[op].add(typ)
            args = lib.operators[typ][1]
        else:
            prod = lib.forms[op]
            args = tuple(prod.variable_types[v] for v in prod.pattern[1:])
        for child, place in zip(t[1:], args, strict=True):
            visit(child, place)

    visit(q.goal, "wff")
    for h in q.facts:
        visit(h, "wff")
    for t, slots in uses.items():
        if t == q.goal or len(slots) != 1:
            continue
        typ = next(iter(slots))
        if t in kinds:
            if (typ, kinds[t]) not in lib.casts:
                continue
            effect = "widen"
        elif typ in lib.operators:
            effect = "operator"
        else:
            effect = "abstract"
        yield effect, typ, t


def replace(t, old, new):
    if t == old:
        return new
    return tuple(replace(x, old, new) for x in t) if isinstance(t, tuple) else t


def lift(q, typ, t):
    # The new variable may receive the former subtree. A distinct pair is
    # required only if its pullback held on all symbols in the parent.
    var = "fresh"
    goal = replace(q.goal, t, var)
    facts = replace(q.facts, t, var)
    present = set(tokens((goal, *facts)))
    names = dict(q.types)
    inside = set(tokens(t)) & names.keys()
    d = set(q.distinct)
    for x in names:
        if x in present and all(tuple(sorted((v, x))) in d for v in inside):
            d.add(tuple(sorted((var, x))))
    out = Claim(goal, facts, (*q.types, (var, typ)), tuple(sorted(d)))
    if rename(goal, {var: t}) != q.goal or rename(facts, {var: t}) != q.facts:
        raise ValueError("bad pullback")
    return out.canonical()[0]


def mutate(lib, q, rng):
    if q.facts:
        drop = rng.randrange(len(q.facts))
        indices = tuple(i for i in range(len(q.facts)) if i != drop)
        c = Claim(q.goal, tuple(q.facts[i] for i in indices), q.types, q.distinct)
        return "weaken_premises", c.canonical()[0], indices
    choices = list(objects(lib, q))
    if not choices:
        return
    op, typ, t = rng.choice(choices)
    return op, lift(q, typ, t), ()


def build(a):
    start = perf_counter()
    guard(
        a.base,
        a.out,
        *a.graphs,
        *a.exclude,
        *([a.extra] if a.extra else []),
        *([a.index] if a.index else []),
    )
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    blocked = set(lib.direct_keys)
    if a.index:
        blocked.update(index(a.index)["whole"])
    for f in (*a.exclude, *a.graphs):
        blocked.update(r["id"] for r in validated(f))
    counts = Counter()
    guesses = {}
    origins = defaultdict(list)
    same = set()
    rng = Random(a.seed)
    checked = {}
    statuses = {}
    for f in a.graphs:
        for row in validated(f):
            if not row["eligible"]:
                continue
            if counts["parents"] % 500 == 0:
                check_time()
            counts["parents"] += 1
            parent = Claim.read(row["q"])
            for _ in range(a.repeat):
                counts["attempted"] += 1
                result = mutate(lib, parent, rng)
                if result is None:
                    counts["no_candidate"] += 1
                    continue
                kind, q, indices = result
                k = q.identity()
                counts["proposals"] += 1
                if k in blocked:
                    counts["known"] += 1
                    continue
                if k not in statuses:
                    status, ex = diagnose(q, lib, Random(int(k, 16)), conjecture=True, trials=12)
                    statuses[k] = (status, ex)
                status, ex = statuses[k]
                counts["status_" + status] += 1
                if status not in ("closed", "witness"):
                    continue
                if k not in checked:
                    checked[k] = bool(q.goal in q.facts or one(Game(lib, q)))
                if checked[k]:
                    counts["trivial"] += 1
                    continue
                if not indices and not parent.facts and Game(lib, q).complete(row["steps"]):
                    same.add(k)
                    counts["same_derivation"] += 1
                    continue
                if k in guesses and guesses[k] != q:
                    counts["different_scope"] += 1
                    continue
                guesses[k] = q
                origins[k].append(
                    dict(
                        name=row["name"],
                        seed=row["seed"],
                        folder=f.name,
                        parent=row["id"],
                        kind=kind,
                        indices=indices,
                    )
                )
    # Remove duplicates under a single abstract claim, ranking by the number
    # of independent source graphs and statements that it would strengthen.
    pool = []
    for k, q in guesses.items():
        if k in same:
            counts["other_parent_replays"] += 1
            continue
        locs = origins[k]
        support = len({r["seed"] for r in locs})
        sources = len({r["parent"] for r in locs})
        pool.append(
            dict(
                id=k,
                q=q.public(),
                support=support,
                sources=sources,
                status=statuses[k][0],
                words=q.words(),
                locs=locs,
                kind=locs[0]["kind"],
            )
        )
    rng.shuffle(pool)
    pool.sort(key=lambda r: (-r["support"], -r["sources"]))
    n = min(a.count, len(pool))
    picked = pool[:n]
    files = {}
    for name, data in [
        ("private", pool),
        ("questions", ({"id": r["id"], "q": r["q"]} for r in picked)),
        (
            "rejected",
            (
                {"id": k, "status": s, "values": values}
                for k, (s, values) in statuses.items()
                if s not in ("closed", "witness")
            ),
        ),
    ]:
        f = a.out / (name + ".jsonl.gz")
        dump(f, data)
        files[name] = checksum(f)
    audit = {
        r["id"]: dict(
            seed=r["locs"][0]["seed"],
            support=r["support"],
            sources=r["sources"],
            status=r["status"],
            kind=r["kind"],
            words=r["words"],
        )
        for r in picked
    }
    write(a.out / "audit.json", audit)
    info = dict(
        files=files,
        seed=a.seed,
        unique=len(pool),
        n=n,
        counts=counts,
        kinds=Counter(r["kind"] for r in picked),
        library=lib.base,
        support=Counter(r["support"] for r in picked),
        inputs={str(g): checksum(g / "summary.json") for g in a.graphs},
        seconds=round(perf_counter() - start, 2),
    )
    write(a.out / "summary.json", info)
    print(counts, flush=True)
    print(
        "pool",
        len(pool),
        "blind",
        n,
        info["kinds"],
        "multi",
        sum(r["support"] > 1 for r in picked),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("graphs", type=Path, nargs="+")
    p.add_argument("--extra", type=Path)
    p.add_argument("--index", type=Path)
    p.add_argument("--exclude", type=Path, nargs="*", default=[])
    p.add_argument("--seed", type=int, default=3259877)
    p.add_argument("--repeat", type=int, default=2)
    p.add_argument("--count", type=int, default=1024)
    build(p.parse_args())
