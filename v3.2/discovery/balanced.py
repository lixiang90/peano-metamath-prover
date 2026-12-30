"""Source-balanced synthetic panels for updating one policy after library growth."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

from .core import Arena, Claim, Game
from .novelty import index, score
from .pack import validated
from .partition import stratify
from .produce import one
from .records import check_time, checksum, dump, guard, load, read, write


def build(a):
    guard(a.base, a.small, a.extra, a.out, *a.graphs, *a.indices, *a.omit)
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    smaller = Arena(a.base, a.small)
    if not lib.text.startswith(smaller.text):
        raise ValueError("comparison must extend the same logical base")
    skip = set()
    stats = Counter()
    sources = {}
    empty = defaultdict(set)
    for file in a.omit:
        skip.update(r["id"] for r in load(file))
        sources[str(file)] = checksum(file)
    for folder in a.indices:
        for name, keys in index(folder).items():
            empty[name].update(keys)
        sources[str(folder)] = checksum(folder / "summary.json")
    roots = []
    seen = set(skip)
    parents = set()
    for i, g in enumerate(a.graphs):
        batch = []
        meta = read(g / "summary.json")
        if meta["certificate"]["library"] not in {lib.base, smaller.base}:
            raise ValueError("unregistered source")
        large = meta["certificate"]["library"] == lib.base
        sources[str(g)] = checksum(g / "summary.json")
        local = set()
        for j, r in enumerate(validated(g)):
            if j % 500 == 0:
                check_time()
            stats["raw"] += 1
            if r["seed"] in parents:
                raise ValueError("shared parent graph")
            local.add(r["seed"])
            if not r["eligible"]:
                continue
            stats["eligible"] += 1
            if r["id"] in seen or r["id"] in empty["whole"]:
                stats["overlap"] += 1
                continue
            q = Claim.read(r["q"])
            if not large and one(Game(lib, q)):
                stats["extra_direct"] += 1
                continue
            r["source"] = g.name
            r["extended"] = large
            r["mode"] = meta["configuration"]["mode"]
            r["uses_extra"] = bool(set(r["steps"]) - set(smaller.labels) - set(Game(lib, q).hyp))
            r["nodes"] = len(r["steps"])
            r["words"] = q.words()
            batch.append(r)
        parents.update(local)
        # Deduplicate within the stratum first. Deduplicate across strata
        # only once a problem has actually been selected.
        pool = list({r["id"]: r for r in reversed(batch)}.values())
        sample = stratify(pool, a.seed + i, min(len(pool), a.count))
        for r in sample:
            if one(Game(lib, Claim.read(r["q"]))):
                raise ValueError("trivial question")
            r.update(score(lib, r, empty))
            seen.add(r["id"])
            roots.append(r)
        print(g.name, "usable", len(pool), "chose", len(sample), flush=True)
    Random(a.seed).shuffle(roots)
    fields = "seed shape status depth forks clean strict hash_split unseen novel_bridge new_root source nodes words mode extended uses_extra"
    audit = {r["id"]: {k: r[k] for k in fields.split()} for r in roots}
    if len(audit) != len(roots) or not all(r["clean"] for r in roots):
        raise ValueError("presence of training targets")
    write(a.out / "audit.json", audit)
    file = a.out / "questions.jsonl.gz"
    dump(file, ({"id": r["id"], "q": r["q"]} for r in roots))
    write(
        a.out / "summary.json",
        dict(
            n=len(roots),
            seed=a.seed,
            counts=stats,
            queries=checksum(file),
            audit=checksum(a.out / "audit.json"),
            inputs=sources,
            large=lib.base,
            small=smaller.base,
            sources=Counter(r["source"] for r in roots),
            parents=sorted(parents),
            status=Counter(r["status"] for r in roots),
            strict=sum(r["strict"] for r in roots),
        ),
    )
    print("total", len(roots), stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "small", "extra", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--graphs", type=Path, nargs="+", required=True)
    p.add_argument("--indices", type=Path, nargs="+", required=True)
    p.add_argument("--omit", type=Path, nargs="*", default=[])
    p.add_argument("--count", type=int, required=True)
    p.add_argument("--seed", type=int, required=True)
    build(p.parse_args())
