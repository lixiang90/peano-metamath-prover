"""Compare proof distributions after removing names and inlining learned rules."""

from collections import Counter
from pathlib import Path
from statistics import median
import argparse

from .core import Arena, Claim, Game, key
from .memory import lineage, unfold
from .graph import height
from .partition import stratify
from .produce import structural, effective
from .pack import validated
from .records import checksum, guard, read, write, dump, check_time


def shape(path, arities):
    return key([-1 if s.startswith("@") else arities[s] for s in path])


def signature(q):
    types = dict(q.types)

    def rec(t):
        if isinstance(t, tuple):
            return tuple(rec(x) for x in t)
        return types.get(t, t)

    return key([rec(q.goal), sorted((rec(h) for h in q.facts), key=str)])


def describe(rows):
    return dict(
        n=len(rows),
        parents=len({r["seed"] for r in rows}),
        activated=sum(r["reused"] for r in rows),
        steps=median(r["steps"] for r in rows),
        depth=median(r["depth"] for r in rows),
        words=median(r["words"] for r in rows),
        stored_depth=median(r["layer"] for r in rows),
        long=sum(r["depth"] >= 6 for r in rows),
        compact=sum(r["words"] <= 20 and r["depth"] >= 6 for r in rows),
        rules=len({n for r in rows for n in r["labels"]}),
        distinct_edges=len({e for r in rows for e in r["edges"]}),
        forks=sum(r["forks"] > 0 for r in rows),
        non_wrapped=sum(not r["wrapped"] for r in rows),
        **{
            n: effective(r[n] for r in rows)
            for n in ("shape", "stored", "plan", "surface", "root", "middle")
        },
    )


def material(lib, base, f, closed, exclude):
    memory = lineage(lib)
    labels = set(memory)
    rows = []
    losses = Counter()
    for r in validated(f):
        losses["all"] += 1
        if not r["eligible"] or closed and r["q"][1]:
            continue
        if r["id"] in exclude:
            losses["in_origin"] += 1
            continue
        p = r["steps"]
        q = Claim.read(r["q"])
        flat = unfold(lib, p, memory) if memory else p
        # This is a reconstruction audit, not the independent formal checker.
        if not Game(base, q).complete(flat):
            losses["did_not_replay"] += 1
            continue
        if len(rows) % 500 == 0:
            check_time()
        _, forks, edges = structural(base, flat)
        refs = {s for s in flat if not s.startswith("@")}
        if labels & refs:
            raise ValueError("not fully inlined")
        # A derivation consisting of independent clauses packed under one
        # connective can be long without making either child any harder.
        wrapped = False
        if not q.facts and isinstance(q.goal, tuple) and len(q.goal) == 3:
            from .novelty import internal

            contents = {str(x.goal) for pos, x, n in internal(base, q, flat) if pos}
            wrapped = all(
                str(Claim(t, (), q.types).canonical()[0].goal) in contents for t in q.goal[1:]
            )
        rows.append(
            dict(
                id=r["id"],
                seed=r["seed"],
                words=q.words(),
                steps=len(flat),
                depth=height(flat, base.arities),
                layer=r["depth"],
                reused=bool(labels.intersection(p)),
                shape=shape(flat, base.arities),
                stored=shape(p, lib.arities),
                forks=forks,
                wrapped=wrapped,
                plan=key(["@" if x.startswith("@") else x for x in flat]),
                surface=signature(q),
                root=flat[0],
                middle=key(flat[: min(3, len(flat))]),
                labels=sorted(refs),
                edges=list(map(tuple, edges)),
            )
        )
    return rows, losses


def study(a):
    guard(a.base, a.out, *a.original, *a.later, *a.exclude, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    base = Arena(a.base)
    lib = Arena(a.base, a.extra)
    seen = {r["id"] for f in a.exclude for r in validated(f)}
    ds = {}
    report = {}
    for f in (*a.original, *a.later):
        pool, loss = material(lib if f in a.later else base, base, f, not a.all, seen)
        ds[f.name] = pool
        file = a.out / (f.name + ".jsonl.gz")
        dump(file, pool)
        report[f.name] = dict(
            full=describe(pool),
            loss=loss,
            sha=checksum(file),
            raw=read(f / "summary.json").get("raw"),
        )
        print(f.name, len(pool), report[f.name]["full"]["shape"], loss, flush=True)
    n = min(len(p) for p in ds.values())
    for name, pool in ds.items():
        cuts = [describe(stratify(pool, 321901 + i, n)) for i in range(20)]
        report[name]["balanced"] = dict(
            n=n,
            draws=len(cuts),
            **{
                k: median(x[k] for x in cuts)
                for k in (
                    "depth",
                    "steps",
                    "compact",
                    "words",
                    "rules",
                    "distinct_edges",
                    "activated",
                )
            },
            **{
                k: {
                    stat: median(x[k][stat] for x in cuts)
                    for stat in ("effective", "max_share", "unique")
                }
                for k in ("shape", "stored", "plan", "surface", "root", "middle")
            },
        )
        print(
            name,
            "equal n",
            n,
            "effective",
            report[name]["balanced"]["shape"]["effective"],
            flush=True,
        )
    write(a.out / "summary.json", report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--original", nargs="*", type=Path, default=[])
    p.add_argument("--later", nargs="*", type=Path, default=[])
    p.add_argument("--exclude", nargs="*", type=Path, default=[])
    p.add_argument("--extra", type=Path)
    p.add_argument("--all", action="store_true")
    study(p.parse_args())
