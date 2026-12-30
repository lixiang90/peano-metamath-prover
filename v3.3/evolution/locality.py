"""How often do long, apparently new programs reuse familiar local inferences?

Count ordered parent-slot-child edges, 3-action chains and sibling forks,
retaining exact primitive IDs. Compare with both learning cohorts and the
extra readout's training set. No test path is added to the comparison bank.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from .ledger import checksum, read, stop, write
from .study import basis, grammar, parallel


def units(arities, steps):
    stack = []
    pairs = set()
    triples = set()
    for x in reversed(steps):
        if x < 0:
            stack.append(None)
            continue
        successors = []
        n = arities[x]
        if len(stack) < n:
            raise ValueError("short program")
        for j in range(n):
            child = stack.pop()
            if child is None:
                continue
            a, down = child
            pairs.add((x, j, a))
            for pos, b in down:
                triples.add((0, x, j, a, pos, b))
            for i, b in successors:
                triples.add((1, x, i, b, j, a))
            successors.append((j, a))
        stack.append((x, successors))
    if len(stack) != 1:
        raise ValueError("trailing program")
    return pairs, triples


def one(task):
    a, n = task
    proof = read(a.detail)
    plan = read(a.history / "complete.json")
    if (
        proof["archive"] != checksum(a.history / "complete.json")
        or plan["systems"][n] != checksum(a.history / n / "inventory.json")
        or plan["totals"].get("exceeded", 0)
    ):
        raise ValueError("incomplete pattern history")
    f = a.history / n / "patterns.json.gz"
    if read(a.history / n / "inventory.json")["proofs"] != checksum(f):
        raise ValueError("bad inventory")
    g = grammar(basis(a.root, n))
    arities = [len(x.statement.premises) for x in g.blueprints]
    pairs = set()
    triples = set()
    for i, (path, initial, added) in enumerate(read(f)):
        if not i % 10000:
            stop()
        if initial or added:
            u, v = units(arities, path)
            pairs.update(u)
            triples.update(v)
    scores = {}
    codes = proof["codes"][n]
    for code, path in codes.items():
        u, v = units(arities, path)
        scores[code] = dict(
            pairs=len(u), triples=len(v), newpairs=len(u - pairs), newtriples=len(v - triples)
        )
    write(a.out / (n + ".json.gz"), dict(history=[len(pairs), len(triples)], scores=scores))
    return n, len(pairs), len(triples)


def run(a):
    cases = read(a.detail)
    choice = read(a.ranks / "ranking.json.gz")
    if checksum(a.ranks / "ranking.json.gz") != read(a.ranks / "commit.json")["rows"]:
        raise ValueError("different allocation")
    names = list(cases["systems"])
    parallel(
        one,
        [(a, n) for n in names],
        a.workers,
        [a.history, a.detail, a.out, *(basis(a.root, n) for n in names)],
    )
    inventory = {n: read(a.out / (n + ".json.gz")) for n in names}
    global_stats = defaultdict(Counter)
    per_system = defaultdict(lambda: defaultdict(Counter))
    for method, examples in cases["examples"].items():
        for x in examples:
            n = x["system"]
            values = inventory[n]["scores"][x["pattern"]]
            labels = [method, method + "." + x["mechanism"]]
            choices = choice[n]["problems"][str(x["seed"])]
            for label, seq in choices["ranking"].items():
                if x["index"] in seq[: choices["quota"]]:
                    labels.append(method + "_" + label)
            u, v = values["newpairs"], values["newtriples"]
            obs = dict(
                n=1,
                unknown=int(x["unknown"]),
                edge=int(u > 0),
                triple=int(v > 0),
                either=int(bool(u or v)),
                both=int(bool(u and v)),
                **values,
            )
            for k in labels:
                global_stats[k].update(obs)
                per_system[n][k].update(obs)
    for k, stats in global_stats.items():
        if stats["n"] != cases["totals"][k]["solved"]:
            raise ValueError("incomplete cases")
    write(
        a.out / "summary.json",
        dict(
            by_system=per_system,
            totals=global_stats,
            prior={n: v["history"] for n, v in inventory.items()},
            source=checksum(a.detail),
        ),
    )
    print(dict(global_stats["policywide"]))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "history", "detail", "ranks", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--workers", type=int, default=3)
    run(p.parse_args())
