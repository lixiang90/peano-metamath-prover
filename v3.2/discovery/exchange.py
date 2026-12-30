"""Search structural symmetries of rules; allow an operator to be inferred."""

import argparse
from collections import Counter
from pathlib import Path

from .core import Arena, Claim, Game, head, export
from .frame import Local, constructors
from .produce import one
from .records import check_time, checksum, dump, guard, write


def proposals(lib):
    binary = {}
    for n, out, args in constructors(lib):
        if out == "wff" and len(args) == 2 and args[0] == args[1]:
            binary[n] = args[0]
    for n, r in sorted(lib.rules_as_claims.items(), key=lambda p: lib.ref[p[0]]):
        if r.facts and head(r.goal) in binary:
            x, a, b = r.goal
            yield "swap", n, Claim((x, b, a), r.facts, r.types, r.distinct).canonical()[0]
    for relation, sort in binary.items():
        for op, out, args in constructors(lib):
            if not args or len(args) > 3 or out != sort or any(t != sort for t in args):
                continue
            names = [(f"a{i}", f"b{i}") for i in range(len(args))]
            goal = (relation, (op, *(a for a, b in names)), (op, *(b for a, b in names)))
            facts = tuple((relation, x, y) for x, y in names)
            fields = tuple((v, sort) for pair in names for v in pair)
            yield "map", [relation, op], Claim(goal, facts, fields).canonical()[0]


def run(a):
    guard(a.base, a.extra, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    solver = Local(lib)
    seen = set(lib.direct_keys)
    stats = Counter()
    ledger = []
    taken = []
    for kind, source, q in proposals(lib):
        check_time()
        sig = q.identity()
        if sig in seen or one(Game(lib, q)):
            stats["present"] += 1
            continue
        seen.add(sig)
        stats["tested_" + kind] += 1
        path = solver.attempt(q, limit=a.work, depth=a.depth)
        row = dict(kind=kind, source=source, q=q.public(), steps=path)
        if path:
            label = "exchange." + q.identity(with_d=True)
            row["label"] = label
            taken.append((label, q, path))
            stats["proved_" + kind] += 1
            print(kind, source, q.describe(), len(path), flush=True)
        ledger.append(row)
    dump(a.out / "candidates.jsonl.gz", ledger)
    cert = export(lib, a.out / "exchange.mm", taken)
    write(
        a.out / "summary.json",
        dict(
            library=lib.base,
            stats=stats,
            search=solver.stats,
            discharge={n: len(m.bridge) for n, m in solver.maps.items()},
            certificate=cert,
            records=checksum(a.out / "candidates.jsonl.gz"),
            depth=a.depth,
            work=a.work,
        ),
    )
    print(stats, solver.stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("base", "extra", "out"):
        p.add_argument(field, type=Path)
    p.add_argument("--depth", type=int, default=6)
    p.add_argument("--work", type=int, default=120)
    run(p.parse_args())
