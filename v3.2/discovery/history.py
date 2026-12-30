"""Extend split guards with the exact self-play episodes and their expansions."""

import argparse
from pathlib import Path
from collections import Counter

from .core import Claim, Arena
from .memory import lineage, unfold
from .novelty import index, internal, symmetry
from .official import confirmed
from .pack import validated
from .records import guard, read, write, dump, checksum, check_time
from .rollout import read_trials
from .evaluate import panel


def extend(a):
    allowed = [a.base, a.library, a.previous, a.out, *a.graphs, *a.panels, *a.trials, *a.releases]
    guard(*allowed)
    a.out.mkdir(parents=True, exist_ok=False)
    base = Arena(a.base)
    lib = Arena(a.base, a.library)
    entries = lineage(lib)
    sig = index(a.previous)
    cases = {}
    counts = Counter()
    for p, t in zip(a.panels, a.trials, strict=True):
        queries = panel(p / "questions.jsonl.gz")
        audit = read(p / "audit.json")
        trials = read_trials(t)
        if read(t / "summary.json")["queries"] != checksum(p / "questions.jsonl.gz"):
            raise ValueError("changed episodes")
        for k, q in queries:
            lookup = (audit[k]["seed"], k)
            cases[lookup] = (q, {tuple(r["path"]) for r in trials[k] if r["won"]})
    remaining = set(cases)
    for folder in a.graphs:
        for r in validated(folder):
            k = (r["seed"], r["id"])
            if k not in cases:
                continue
            q, paths = cases[k]
            if q != Claim.read(r["q"]):
                raise ValueError("different observation")
            paths.add(tuple(r["steps"]))
            remaining.discard(k)
    if remaining:
        raise ValueError("unknown source graphs")

    def add(arena, q, p):
        for pos, c, _ in internal(arena, q, p):
            sig["whole"].add(c.identity())
            if pos:
                sig["internal"].add(c.identity())
            sig["root"].add(Claim(c.goal, (), c.types).canonical()[0].identity())
            sig["coarse"].add(symmetry(c))

    for q, paths in cases.values():
        for p in sorted(paths):
            counts["paths"] += 1
            if counts["paths"] % 200 == 0:
                check_time()
            add(lib, q, p)
            expanded = unfold(lib, p, entries)
            if expanded != p:
                add(base, q, expanded)
                counts["inlined"] += 1
    for g in a.releases:
        if confirmed(g / "flat.mm")["sha256"] != read(g / "gate.json")["flat"]["sha256"]:
            raise ValueError("changed release")
        for row in read(g / "lemmas.json").values():
            add(base, Claim.read(row["q"]), row["expanded"])
    file = a.out / "keys.jsonl.gz"
    dump(file, ({"name": name, "keys": sorted(keys)} for name, keys in sig.items()))
    write(
        a.out / "summary.json",
        dict(
            sha=checksum(file),
            library=lib.base,
            previous=checksum(a.previous / "summary.json"),
            cases=len(cases),
            counts=counts,
            whole=len(sig["whole"]),
            scope="judgments only; structure index unchanged",
            inputs={
                str(d): checksum(d / "summary.json") for d in [*a.graphs, *a.trials, *a.panels]
            },
        ),
    )
    print("episodes", len(cases), counts, len(sig["whole"]), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("base", "library", "previous", "out"):
        p.add_argument(n, type=Path)
    for n in ("graphs", "trials", "panels", "releases"):
        p.add_argument("--" + n, type=Path, nargs="+", required=True)
    extend(p.parse_args())
