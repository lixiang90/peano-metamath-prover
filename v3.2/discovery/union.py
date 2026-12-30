"""Conservative provenance union, also including the expanded release snapshot."""

import argparse
from pathlib import Path
from collections import defaultdict

from .core import Arena, Claim
from .records import checksum, dump, write, read, guard, key
from .official import confirmed
from .novelty import index, internal, junctions, symmetry
from .mine import tree
from .produce import structural


def combine(a):
    guard(a.base, a.out, *a.indices, *a.gates)
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base)
    sig = defaultdict(set)
    sources = {}
    for f in a.indices:
        if read(f / "summary.json")["library"] != lib.base:
            raise ValueError("expected an expanded index")
        for k, keys in index(f).items():
            sig[k].update(keys)
        sources[str(f)] = checksum(f / "summary.json")
    for g in a.gates:
        if confirmed(g / "flat.mm")["sha256"] != read(g / "gate.json")["flat"]["sha256"]:
            raise ValueError("not fully expanded")
        for r in read(g / "lemmas.json").values():
            c = Claim.read(r["q"])
            path = r["expanded"]
            sig["rules"].update(x for x in path if not x.startswith("@"))
            sig["edge"].update(key(e) for e in structural(lib, path)[2])
            sig["junction"].update(key(j) for j in junctions(tree(lib, path)))
            for pos, q, n in internal(lib, c, path):
                sig["whole"].add(q.identity())
                sig["coarse"].add(symmetry(q))
                sig["root"].add(Claim(q.goal, (), q.types).canonical()[0].identity())
                sig["shape"].add(structural(lib, path[pos : pos + n])[0])
                if pos:
                    sig["internal"].add(q.identity())
        sources[str(g)] = checksum(g / "lemmas.json")
    file = a.out / "keys.jsonl.gz"
    dump(file, ({"name": k, "keys": sorted(keys)} for k, keys in sig.items()))
    write(
        a.out / "summary.json",
        dict(
            sources=sources,
            library=lib.base,
            sha=checksum(file),
            counts={k: len(v) for k, v in sig.items()},
        ),
    )
    print({k: len(v) for k, v in sig.items()}, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("indices", type=Path, nargs="+")
    p.add_argument("--gates", type=Path, nargs="*", default=[])
    combine(p.parse_args())
