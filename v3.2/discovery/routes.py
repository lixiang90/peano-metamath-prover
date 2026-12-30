"""Did the found proofs actually use the withheld rule combinations?"""

from collections import Counter
from pathlib import Path
from statistics import median
import argparse

from .audit import verify_ledger
from .core import Arena, key
from .mine import tree
from .novelty import index, junctions
from .pack import validated
from .produce import structural
from .records import read, write, guard, dump, checksum


def unseen(lib, steps, idx):
    shape, _, edges = structural(lib, steps)
    new_edges = {key(x) for x in edges} - idx["edge"]
    new_junctions = {key(x) for x in junctions(tree(lib, steps))} - idx["junction"]
    withheld = {k for k in new_edges | new_junctions if int(k, 16) % 5 == 0}
    trace = key(["@" if x.startswith("@") else x for x in steps])
    return dict(
        shape=shape not in idx["shape"],
        plan=trace not in idx["plans"],
        edge=bool(new_edges),
        junction=bool(new_junctions),
        any=bool(new_edges | new_junctions),
        withheld=bool(withheld),
    ), withheld


def main(a):
    guard(a.base, a.panel, a.solve, a.out, a.index, *a.sources)
    lib = Arena(a.base)
    a.out.mkdir(parents=True, exist_ok=False)
    results, info = verify_ledger(lib, a.panel / "questions.jsonl.gz", a.solve)
    audit = read(a.panel / "audit.json")
    idx = index(a.index)
    refs = {}
    for f in a.sources:
        for row in validated(f):
            k = row["id"]
            if k in audit and audit[k]["seed"] == row["seed"]:
                refs[k] = row["steps"]
    if refs.keys() != audit.keys():
        raise ValueError("missing source path")
    held = {k: unseen(lib, p, idx)[1] for k, p in refs.items()}
    if any(bool(held[k]) != audit[k]["hash_split"] for k in audit):
        raise ValueError("inconsistent reference novelty")
    paths = []
    totals = {}
    for method, ledger in results.items():
        counts = Counter()
        lengths = []
        for k, row in ledger.items():
            if not row["won"]:
                continue
            p = row["path"]
            flags, keys = unseen(lib, p, idx)
            lengths.append(len(p))
            flags.update(
                same_held=bool(keys & held[k]),
                different=p != refs[k],
                shorter=len(p) < len(refs[k]),
                equal=p == refs[k],
                solved=True,
            )
            counts.update(flags)
            paths.append(
                dict(
                    id=k,
                    method=method,
                    label=row["label"],
                    length=len(p),
                    original=len(refs[k]),
                    same_keys=sorted(keys & held[k]),
                    **flags,
                )
            )
        totals[method] = dict(counts, median=median(lengths) if lengths else None)
        print(method, totals[method], flush=True)
    f = a.out / "routes.jsonl.gz"
    dump(f, paths)
    write(
        a.out / "summary.json",
        dict(
            n=len(refs),
            totals=totals,
            paths=checksum(f),
            solutions=info["certificate"]["sha256"],
            index=checksum(a.index / "keys.jsonl.gz"),
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for item in ("base", "index", "panel", "solve", "out"):
        p.add_argument(item, type=Path)
    p.add_argument("sources", nargs="+", type=Path)
    main(p.parse_args())
