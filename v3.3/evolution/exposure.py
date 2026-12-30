"""Build a conservative statement blacklist without reading scores."""

from argparse import ArgumentParser
from pathlib import Path

from .decks import restore
from .ledger import checksum, read, stop, write
from .proof import Derivation
from .study import basis, grammar
from .terms import alpha_shape


def union(a, name):
    g = grammar(basis(a.root, name))
    tags = set()
    shapes = set()
    counts = {}
    sources = {}

    def add(x):
        tags.add(x.q.tag())
        shapes.add(alpha_shape(x.q, g.outputs))

    def public(file):
        data = read(file)
        tags.update(data["statements"])
        shapes.update(data.get("shapes", ()))
        sources[file.as_posix()] = checksum(file)

    for d in a.public:
        stop()
        f = d / name / "public.json.gz"
        if f.exists():
            public(f)
        elif not a.partial:
            raise FileNotFoundError(f)
        counts[d.name] = len(tags)
    for d in a.growth:
        stop()
        total = 0
        for f in sorted((d / name).glob("*/public.json.gz")):
            public(f)
            total += 1
        if not total and not a.partial:
            raise ValueError("missing public pools")
        counts[d.name] = len(tags)
    for d in a.witness:
        n = name
        if d.name == "noEqual":
            if name.startswith("trim-"):
                n = name[5:]
            else:
                continue
        f = d / n / "witnesses.json.gz"
        if f.is_file():
            if read(d / n / "stats.json")["origin"] != g.info["sha"]:
                raise ValueError("incorrect theory")
            for item in read(f):
                add(Derivation.read(item))
            sources[f.as_posix()] = checksum(f)
        counts[d.name] = len(tags)
    for d in a.opportunity:
        for p in sorted((d / name).glob("*/probes.json.gz")):
            for group in read(p).values():
                for row in group:
                    add(Derivation.read(row["witness"]))
            sources[p.as_posix()] = checksum(p)
        counts[d.name] = len(tags)
    for d in a.slates:
        for p in sorted((d / name).glob("*/episode.json.gz")):
            data = read(p)
            if data["base"] != g.info["sha"]:
                raise ValueError("incorrect source")
            for row in restore(data["trace"]):
                for x in row["pool"]:
                    add(x)
                for w in row["windows"]:
                    for x in w["common"]:
                        add(x)
                    for _, x in w["batch"]:
                        add(x)
            sources[p.as_posix()] = checksum(p)
        counts[d.name] = len(tags)
    target = a.out / name / "public.json.gz"
    write(target, dict(statements=sorted(tags), shapes=sorted(shapes)))
    write(a.out / name / "sources.json.gz", dict(hashes=sources, counts=counts, public=checksum(target)))
    return len(tags)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("names", nargs="+")
    for k in ("public", "growth", "witness", "opportunity", "slates"):
        p.add_argument("--" + k, type=Path, nargs="*", default=[])
    p.add_argument("--partial", action="store_true")
    a = p.parse_args()
    for name in a.names:
        print(name, union(a, name))
