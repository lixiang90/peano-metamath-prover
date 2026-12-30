"""One further primitive action on a certified two-rule fragment.

Enumerate the three-action chain (put the original pair under a new root)
and the three-action fork (fill a root slot to the right of the first).
Only patterns reachable from an admitted most-general pair are counted.
Count each labelled, ordered tree once, not every compatible substitution.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random

from .ledger import EXE, checksum, read, stop, write
from .locality import units
from .match import Heads, Table, bits
from .proof import Derivation, Packet
from .reconstruct import double
from .recurrent import admissible
from .study import basis, grammar, parallel
from .synthesis import Limits, action_count, atom, connect
from .validation import checked


def extensions(g, rows, limit):
    rules = [atom(x.statement, i) for i, x in enumerate(g.blueprints)]
    upper = Heads(g.outputs)
    goals = Heads(g.outputs)
    slots = []
    for i, r in enumerate(rules):
        goals.add(i, r.q.goal, r.q.sorts)
        for j, t in enumerate(r.q.premises):
            upper.add(len(slots), t, r.q.sorts)
            slots.append((i, j))
    rng = Random(0)
    for edge, _, record in rows:
        stop()
        i, j, k = edge
        pair = Derivation.read(record)
        for t in bits(upper.mask(pair.q.goal, pair.q.sorts)):
            root, slot = slots[t]
            yield (0, root, slot, i, j, k), connect(g.outputs, rules[root], slot, pair, rng, limit)
        # Children are in the original rule order. Canonical premise IDs
        # need not follow the same order. Only consider the right sibling.
        for slot in range(j + 1, len(rules[i].q.premises)):
            position = 1 + slot + len(rules[k].q.premises)
            premise = -1 - pair.path[position]
            if premise < 0:
                raise ValueError("occupied sibling")
            for t in bits(goals.mask(pair.q.premises[premise], pair.q.sorts)):
                yield (1, i, j, k, slot, t), connect(g.outputs, pair, premise, rules[t], rng, limit)


def census(job):
    a, n = job
    base = basis(a.root, n)
    g = grammar(base)
    pair = a.pairs / n
    meta = read(pair / "record.json")
    if (
        meta["source"] != g.info["sha"]
        or checksum(pair / "record.json") != read(a.pairs / "complete.json")["sources"][n]
        or meta["examples"] != checksum(pair / "examples.json.gz")
        or meta["triples"] != checksum(pair / "triples.json.gz")
    ):
        raise ValueError("different pair history")
    prior = {tuple(p): c for p, c in read(pair / "triples.json.gz")}
    reference = read(pair / "examples.json.gz")
    limits = Limits(*meta["caps"], 3, 0.0)
    count = Counter()
    output = a.out / n
    rules = Table(g)
    arities = [len(r.statement.premises) for r in g.blueprints]
    valid = set()
    records = []
    targets = set()
    active = set()
    new = set()
    pack = Packet(base, g)
    receipts = []

    def flush(current):
        note = checked(current, output, "group" + str(len(receipts)), True)
        double(current, note)
        receipts.append(note)

    for symbol, trial in extensions(g, reference, limits):
        count["tested"] += 1
        if trial is None:
            continue
        if rules.direct(trial.q) is not None:
            continue
        if symbol in valid:
            raise ValueError("duplicate derivation")
        if units(arities, trial.path)[1] != {symbol} or action_count(trial.path) != 3:
            raise ValueError("pattern does not match proof")
        valid.add(symbol)
        targets.add(trial.q.tag())
        available = admissible(trial.q)
        seen = prior.get(symbol, 0)
        if available:
            active.add(trial.q.tag())
        if not seen:
            new.add(trial.q.tag())
        count.update(
            allowed=1,
            chains=int(not symbol[0]),
            forks=int(bool(symbol[0])),
            recorded=int(bool(seen)),
            novel=int(not seen),
            fit=int(available),
            usable=int(not seen and available),
            closed=int(not trial.q.premises),
            new_closed=int(not seen and not trial.q.premises),
        )
        records.append([symbol, seen, trial.public()])
        pack.append(trial)
        if pack.n >= 2048:
            flush(pack)
            pack = Packet(base, g)
    if pack.n:
        flush(pack)
    if sum(v["proofs"] for v in receipts) != len(records):
        raise ValueError("lost certificate")
    count.update(distinct=len(targets), reasonable=len(active), new_claims=len(new))
    write(output / "triples.json.gz", records)
    write(
        output / "record.json",
        dict(
            input=checksum(pair / "record.json"),
            checks=receipts,
            stats=count,
            triples=checksum(output / "triples.json.gz"),
        ),
    )
    return n, dict(count)


def run(a):
    earlier = read(a.pairs / "complete.json")
    names = list(earlier["sources"])
    jobs = [(a, n) for n in names if not (a.out / n / "record.json").exists()]
    if len(jobs) != len(names) and not a.resume:
        raise ValueError("existing census")
    parallel(census, jobs, a.workers, [a.out, a.pairs, EXE, *(basis(a.root, n) for n in names)])
    counts = {}
    hashes = {}
    for n in names:
        record = read(a.out / n / "record.json")
        if record["input"] != earlier["sources"][n] or record["triples"] != checksum(
            a.out / n / "triples.json.gz"
        ):
            raise ValueError("modified inventory")
        counts[n] = record["stats"]
        hashes[n] = checksum(a.out / n / "record.json")
    total = sum((Counter(t) for t in counts.values()), Counter())
    write(
        a.out / "complete.json",
        dict(totals=total, counts=counts, sources=hashes, history=checksum(a.pairs / "complete.json")),
    )
    print(dict(total))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("pairs", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
