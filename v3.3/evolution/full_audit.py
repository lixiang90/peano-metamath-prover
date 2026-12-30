"""Regenerate every certificate in a recorded subset game and replay as tokens.

This does not rerun the solver. validation.py independently regenerates the
whole search for a sample, including historical validation anomalies.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from .intervention import proof_set
from .ledger import checksum, key, read, stop, write
from .reconstruct import double
from .study import basis, grammar, manifest, parallel, validate_receipt


@lru_cache(maxsize=8)
def load(root, n):
    return grammar(basis(root, n))


def process(args):
    a, name, n, batch, chunk = args
    total = Counter()
    g = load(a.root, n)
    run = a.root / name
    base = basis(a.root, n)
    for task, digest in chunk:
        stop(a.out)
        if g.info["sha"] != task["base"]:
            raise ValueError("wrong axiom system")
        seed = str(task["seed"])
        folder = run / n / seed
        if checksum(folder / "receipt.json") != digest:
            raise ValueError("changed receipt")
        meta = validate_receipt(run, task, True)
        episode = read(folder / "episode.json.gz")
        packet = proof_set(episode, g, base)
        total.update(
            groups=1,
            proofs=double(packet, meta["check"]),
            retried=int((folder / "rejected.json").exists()),
        )
    write(a.out / name / n / (str(batch) + ".json"), dict(input=key(chunk), counts=total))
    return name, n, batch, total["proofs"]


def run(a):
    tasks = []
    paths = []
    design = dict(sources={}, size=a.size)
    for name in a.names:
        if not name.isidentifier():
            raise ValueError("invalid archive")
        source = a.root / name
        plan = read(source / "plan.json")
        registry = read(source / "complete.json")
        if not plan["official"] or registry["plan"] != checksum(source / "plan.json"):
            raise ValueError("missing registration")
        design["sources"][name] = checksum(source / "complete.json")
        paths.append(source)
        by_name = defaultdict(list)
        for t in plan["jobs"]:
            n, s = t["name"], str(t["seed"])
            by_name[n].append((t, registry["systems"][n]["receipts"][s]))
        for n, rows in by_name.items():
            paths.append(basis(a.root, n))
            for j in range(0, len(rows), a.size):
                tasks.append((a, name, n, j, rows[j : j + a.size]))
    manifest(a.out, design)
    missing = [t for t in tasks if not (a.out / t[1] / t[2] / (str(t[3]) + ".json")).is_file()]
    if len(missing) != len(tasks) and not a.resume:
        raise ValueError("previous run exists")
    parallel(process, missing, a.workers, [a.out, *set(paths)])
    groups = defaultdict(lambda: defaultdict(Counter))
    for _, name, n, batch, chunk in tasks:
        result = read(a.out / name / n / (str(batch) + ".json"))
        if result["input"] != key(chunk):
            raise ValueError("invalid shard")
        groups[name][n].update(result["counts"])
    totals = {}
    for name, group in groups.items():
        registry = read(a.root / name / "complete.json")["systems"]
        for n, c in group.items():
            if c["proofs"] != registry[n]["proofs"] or c["groups"] != registry[n]["jobs"]:
                raise ValueError("incomplete audit")
        totals[name] = sum(group.values(), Counter())
        print(name, dict(totals[name]))
    write(
        a.out / "audit.json", dict(plan=checksum(a.out / "plan.json"), totals=totals, by_system=groups)
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--size", type=int, default=32)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
