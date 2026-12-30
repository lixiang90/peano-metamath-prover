"""Enumerate every direct 2-rule join under the original open and size caps.

Both leaves are primitive actions with fresh variables. Use a most general
unifier, no random coalescence or specialization. Count slots separately.
The empirical proof bank supplies no theorem targets or math-specific logic.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random

from .ledger import EXE, checksum, read, stop, write
from .locality import units
from .match import Table
from .proof import Packet
from .reconstruct import double
from .recurrent import admissible
from .study import basis, grammar, parallel
from .synthesis import Limits, atom, connect
from .validation import checked


def familiarity(g, history, n):
    src = history / n / "patterns.json.gz"
    note = read(history / n / "inventory.json")
    reg = read(history / "complete.json")
    if (
        checksum(src) != note["proofs"]
        or checksum(history / n / "inventory.json") != reg["systems"][n]
        or reg["totals"].get("exceeded", 0)
    ):
        raise ValueError("incomplete history")
    arities = [len(rule.statement.premises) for rule in g.blueprints]
    pairs = Counter()
    triples = Counter()
    for i, (p, early, added) in enumerate(read(src)):
        if not i % 4096:
            stop()
        u, v = units(arities, p)
        for x in u:
            pairs[x] += early + added
        for x in v:
            triples[x] += early + added
    return pairs, triples


def candidates(g, limit):
    atoms = [atom(x.statement, i) for i, x in enumerate(g.blueprints)]
    rng = Random(37)
    for i, a in enumerate(atoms):
        for j in range(len(a.q.premises)):
            for k, b in enumerate(atoms):
                yield (i, j, k), connect(g.outputs, a, j, b, rng, limit)


def enumerate_system(args):
    a, n = args
    base = basis(a.root, n)
    g = grammar(base)
    pairs, triples = familiarity(g, a.history, n)
    basics = Table(g)
    output = Packet(base, g)
    rows = []
    stats = Counter(prior_pairs=len(pairs), prior_triples=len(triples))
    seen = set()
    for edge, item in candidates(g, Limits(a.open, a.scale, 2, 0.0)):
        stats["potential"] += 1
        if item is None:
            continue
        old = edge in pairs
        stats["unifies"] += 1
        stats["old_raw"] += int(old)
        if basics.direct(item.q) is not None:
            stats["trivial"] += 1
            continue
        stats.update(
            allowed=1,
            recorded=int(old),
            novel=int(not old),
            fit=int(admissible(item.q)),
            usable=int(not old and admissible(item.q)),
            closed=int(not item.q.premises),
            new_closed=int(not old and not item.q.premises),
        )
        seen.add(item.q.tag())
        output.append(item)
        rows.append([edge, pairs[edge], item.public()])
    stats.update(distinct=len(seen))
    folder = a.out / n
    info = checked(output, folder, "joins", True)
    double(output, info)
    write(folder / "examples.json.gz", rows)
    write(folder / "triples.json.gz", sorted(triples.items()))
    write(
        folder / "record.json",
        dict(
            stats=stats,
            check=info,
            source=g.info["sha"],
            prior=checksum(a.history / n / "inventory.json"),
            examples=checksum(folder / "examples.json.gz"),
            triples=checksum(folder / "triples.json.gz"),
            caps=[a.open, a.scale],
        ),
    )
    return n, dict(stats)


def run(a):
    reg = read(a.history / "complete.json")
    names = list(reg["systems"])
    jobs = [(a, n) for n in names if not (a.out / n / "record.json").exists()]
    if len(jobs) != len(names) and not a.resume:
        raise ValueError("previous inventory")
    parallel(
        enumerate_system, jobs, a.workers, [a.history, a.out, EXE, *(basis(a.root, n) for n in names)]
    )
    tables = {}
    for n in names:
        p = a.out / n
        record = read(p / "record.json")
        if (
            record["prior"] != reg["systems"][n]
            or record["caps"] != [a.open, a.scale]
            or record["examples"] != checksum(p / "examples.json.gz")
            or record["triples"] != checksum(p / "triples.json.gz")
            or record["source"] != checksum(basis(a.root, n) / "axioms.mm")
        ):
            raise ValueError("edited census")
        tables[n] = record["stats"]
    total = sum((Counter(x) for x in tables.values()), Counter())
    write(
        a.out / "complete.json",
        dict(
            totals=total,
            counts=tables,
            scope=[a.open, a.scale],
            sources={n: checksum(a.out / n / "record.json") for n in names},
            history=checksum(a.history / "complete.json"),
        ),
    )
    print(dict(total))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("history", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--open", type=int, default=4)
    p.add_argument("--scale", type=int, default=72)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
