"""Reconstruct every added-library solution in the original mathematics."""

import argparse
from collections import Counter
from pathlib import Path

from .audit import verify_ledger, comparison
from .core import Arena, Game, export, label_for
from .evaluate import panel
from .memory import unfold, lineage, intervention
from .produce import one
from .records import guard, read, write, dump, checksum


def main(a):
    guard(a.base, a.panel, a.original, a.out, *a.runs, *a.libraries, *([a.old] if a.old else []))
    a.out.mkdir(parents=True, exist_ok=False)
    path = a.panel / "questions.jsonl.gz"
    base = Arena(a.base)
    parent = Arena(a.base, a.old)
    audit = read(a.panel / "audit.json")
    before, config = verify_ledger(parent, path, a.original)
    queries = panel(path)
    records = {}
    registry = {}
    journal = []
    refs = {}
    pairing = {}
    for name in a.names:
        refs["parent_" + name] = before[name]
    for folder, extra in zip(a.runs, a.libraries, strict=True):
        arena = Arena(a.base, extra)
        if not arena.text.startswith(parent.text):
            raise ValueError("wrong extra library")
        after, info = verify_ledger(arena, path, folder)
        if any(info[k] != config[k] for k in ("limit", "work", "prior", "benefit", "queries")):
            raise ValueError("different budget")
        memory = lineage(arena)
        for name in a.names:
            if info["checks"].get(name) != config["checks"].get(name):
                raise ValueError("policy changed")
            old, new = before[name], after[name]
            ident = folder.name + "_" + name
            refs[ident] = new
            record = intervention(arena, parent, queries, old, new, audit)
            record["library"] = arena.base
            counts = Counter()
            for k, q in queries:
                if not new[k]["won"]:
                    continue
                steps = new[k]["path"]
                expanded = unfold(arena, steps, memory)
                if not Game(base, q).complete(expanded) or any(s in memory for s in expanded):
                    raise ValueError("failed proof expansion")
                label = label_for(q, expanded)
                registry[label] = (label, q, expanded)
                counts["macro_actions"] += len(steps)
                counts["unfolded_actions"] += len(expanded)
                if any(x in memory for x in steps):
                    counts["with_any_learned_rule"] += 1
                    counts["also_direct"] += int(bool(one(Game(arena, q))))
                journal.append(
                    dict(id=k, method=ident, label=new[k]["label"], flattened=label, steps=expanded)
                )
            record["stats"].update(counts)
            records[ident] = record
            print(ident, record["stats"], flush=True)
    for name in a.names:
        others = [k for k in refs if k.endswith("_" + name)]
        for i, h in enumerate(others):
            for b in others[:i]:
                pairing[h + "/" + b] = comparison(refs, audit, list(audit), [h], [b])
    cert = export(base, a.out / "flat.mm", registry.values())
    records_file = a.out / "flat.jsonl.gz"
    dump(records_file, journal)
    write(
        a.out / "summary.json",
        dict(
            entries=records,
            paired=pairing,
            certificate=cert,
            sha=checksum(records_file),
            queries=config["queries"],
            limit=config["limit"],
            work=config["work"],
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("base", "panel", "original", "out"):
        p.add_argument(field, type=Path)
    p.add_argument("--runs", type=Path, nargs="+", required=True)
    p.add_argument("--libraries", type=Path, nargs="+", required=True)
    p.add_argument("--old", type=Path)
    p.add_argument("--names", nargs="+", default=["heuristic", "K1"])
    main(p.parse_args())
