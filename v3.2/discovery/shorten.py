"""Min-plus dynamic programming over shared, fully instantiated machine proofs.

Only claims with no open premises enter this pass. Branches from different
parent graphs meet only inside the training partition. No search results from
a development, probe or test panel are imported.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
from time import perf_counter

from .core import Arena, Claim, Game, export
from .graph import height
from .novelty import internal
from .pack import validated
from .produce import describe, one, structural
from .records import check_time, write, dump, checksum, guard


def collect(lib, rows):
    derivations = defaultdict(set)
    roots = {}
    coordinates = defaultdict(list)
    fallback = {}
    for j, row in enumerate(rows):
        if j % 250 == 0:
            check_time()
        q = Claim.read(row["q"])
        if q.facts:
            raise ValueError("use the closed segment only")
        path = tuple(row["steps"])
        stack = []
        for pos, claim, n in internal(lib, q, path):
            # Include $d and variable sorts. No premise reordering is needed.
            ident = claim
            label = path[pos]
            sub = tuple(stack.pop() for _ in range(lib.arities[label]))
            derivations[ident].add((label, sub))
            stack.append(ident)
            if ident not in fallback or n < len(fallback[ident]):
                fallback[ident] = path[pos : pos + n]
            coordinates[ident].append((row["seed"], row["name"], pos))
        if len(stack) != 1:
            raise ValueError("invalid tree")
        roots[row["id"]] = stack[0]
    return roots, derivations, coordinates, fallback


def relax(lib, arcs, fallback):
    best = fallback.copy()
    summary = Counter()
    for i, c in enumerate(arcs):
        if i % 500 == 0:
            check_time()
        if len(best[c]) > 1:
            direct = one(Game(lib, c))
            if direct:
                best[c] = tuple(direct)
                summary["direct_subnodes"] += 1
    changed = True
    while changed:
        changed = False
        summary["iterations"] += 1
        for c, options in arcs.items():
            if len(best[c]) <= 1:
                continue
            for label, children in sorted(
                options, key=lambda p: (p[0], tuple(str(t) for t in p[1]))
            ):
                if 1 + sum(len(best[k]) for k in children) >= len(best[c]):
                    continue
                path = (label, *(x for child in children for x in best[child]))
                if not Game(lib, c).complete(path):
                    summary["rejected"] += 1
                    continue
                best[c] = path
                summary["shortcut"] += 1
                changed = True
    return best, summary


def main(a):
    start = perf_counter()
    guard(a.base, a.out, *a.graphs, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    rows = {}
    for f in a.graphs:
        for r in validated(f):
            if r["eligible"] and not r["q"][1]:
                rows.setdefault(r["id"], r)
    print("training roots", len(rows), flush=True)
    roots, arcs, origin, fallback = collect(lib, list(rows.values()))
    print("subgoals", len(arcs), flush=True)
    best, counts = relax(lib, arcs, fallback)
    selected = []
    for k, r in rows.items():
        q = Claim.read(r["q"])
        x = roots[k]
        path = best[x]
        old = r["steps"]
        if len(path) > len(old) or not Game(lib, q).complete(path):
            path = tuple(old)
            counts["fallback"] += 1
        shape, forks, edges = structural(lib, path)
        updated = r | dict(
            name="reduced." + k,
            steps=path,
            depth=height(path, lib.arities),
            shape=shape,
            forks=forks,
            edges=edges,
            initial=len(old),
            from_steps=old,
            borrowed=(path != tuple(old)),
            direct=len(path) == 1,
            eligible=len(path) > 1,
        )
        counts["shorter"] += int(len(path) < len(old))
        counts["old"] += len(old)
        counts["new"] += len(path)
        counts["direct"] += int(len(path) == 1)
        selected.append(updated)
    # Witness for each replacement, including the exact path of its inputs.
    # All final proofs are independent of the intermediate hypergraph.
    ledger = a.out / "locations.jsonl.gz"
    dump(
        ledger,
        (
            dict(q=c.public(), locations=origin[c], steps=best[c])
            for c in arcs
            if len(origin[c]) > 1 or best[c] != fallback[c]
        ),
    )
    files = {}
    for name, items in (
        ("private", selected),
        ("public", ({"id": r["id"], "q": r["q"]} for r in selected if r["eligible"])),
    ):
        file = a.out / (name + ".jsonl.gz")
        dump(file, items)
        files[name] = checksum(file)
    cert = export(
        lib, a.out / "generated.mm", ((r["name"], Claim.read(r["q"]), r["steps"]) for r in selected)
    )
    kept = [r for r in selected if r["eligible"]]
    report = dict(
        files=files,
        certificate=cert,
        eligible=describe(kept),
        counts=counts,
        n=len(rows),
        ledger=checksum(ledger),
        subgoals=len(arcs),
        arcs=sum(len(v) for v in arcs.values()),
        parents={str(f): checksum(f / "summary.json") for f in a.graphs},
        before=median(r["initial"] for r in selected),
        after=median(len(r["steps"]) for r in selected),
        seconds=round(perf_counter() - start, 2),
    )
    write(a.out / "summary.json", report)
    print(counts, "median", report["before"], report["after"], report["seconds"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("graphs", type=Path, nargs="+")
    p.add_argument("--extra", type=Path)
    main(p.parse_args())
