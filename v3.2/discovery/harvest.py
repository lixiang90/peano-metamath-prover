"""Validate proposed generalizations and test inclusion in older theorem schemas."""

import argparse
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

from .audit import verify_ledger
from .core import Arena, Claim, Game, export, key
from .graph import as_pattern
from .memory import lineage, unfold
from .novelty import internal
from .pack import validated
from .records import check_time, guard, read, load, dump, checksum
from .stalls import Index, catalog


def subsumes(lib, antecedent, query):
    """One schema instance, with no essential hypotheses on the stronger rule."""
    if antecedent.facts:
        return False
    game = Game(lib, query)
    p = as_pattern(antecedent)
    env = {}
    if not game.unify(p.goal, query.goal, env, dict(p.types)):
        return False
    return game.legal(p.distinct, env)


def main(a):
    guard(a.base, a.stream, a.solve, a.out, *a.graphs, *([a.previous] if a.previous else []))
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    a.out.mkdir(parents=True, exist_ok=True)
    lib = Arena(a.base, a.previous)
    base = Arena(a.base)
    previous = lineage(lib)
    meta = read(a.stream / "summary.json")
    if meta["library"] != lib.base or meta["files"]["private"] != checksum(
        a.stream / "private.jsonl.gz"
    ):
        raise ValueError("different conjectures or rules")
    results, info = verify_ledger(lib, a.stream / "questions.jsonl.gz", a.solve)
    keys = set(next(iter(results.values())))
    success = {k: {n: rows[k] for n, rows in results.items() if rows[k]["won"]} for k in keys}
    success = {k: methods for k, methods in success.items() if methods}
    facts = Arena(a.base, a.solve / "solutions.mm")
    corpus = {}
    references = {}
    for f in a.graphs:
        if meta["inputs"].get(str(f)) != checksum(f / "summary.json"):
            raise ValueError("wrong parent graph")
        for r in validated(f):
            q = Claim.read(r["q"])
            references[(f.name, r["name"])] = q
            if not q.facts:
                corpus.setdefault(q, r["name"])
                if r["eligible"]:
                    for pos, x, n in internal(lib, q, r["steps"]):
                        if n > 1:
                            corpus.setdefault(x, f"{r['name']}/{pos}")
            if len(references) % 500 == 0:
                check_time()
    print("parent scopes", len(references), "closed schemas", len(corpus), flush=True)
    schemas = list(corpus)
    index = Index(SimpleNamespace(rules_as_claims=schemas), range(len(schemas)))
    counts = Counter()
    discovered = []
    exports = []
    bridges = {}
    seen = set()
    methods = Counter()
    audit = []
    for row in load(a.stream / "private.jsonl.gz"):
        k = row["id"]
        if k not in success:
            continue
        seen.add(k)
        q = Claim.read(row["q"])
        solved = success[k]
        n = min(solved, key=lambda x: len(solved[x]["path"]))
        label = solved[n]["label"]
        path = solved[n]["path"]
        expanded = unfold(lib, path, previous)
        if not Game(base, q).complete(expanded):
            raise ValueError("unexpandable conjecture")
        prior = next(
            (corpus[schemas[i]] for i in index.matches(q.goal) if subsumes(lib, schemas[i], q)),
            None,
        )
        parents = set()
        for loc in row["locs"]:
            name = loc["name"]
            parent = references[(loc["folder"], name)]
            if parent.identity() != loc["parent"]:
                raise ValueError("wrong parent")
            order = loc["indices"]
            old_path = (label, *(f"@{order[i]}" for i in facts.order[label]))
            if not Game(facts, parent).complete(old_path):
                raise ValueError(f"incorrect specialization {name}")
            lab = "specialize." + key((label, parent.public()))
            bridges[lab] = (lab, parent, old_path)
            parents.add(loc["parent"])
        methods.update(solved.keys())
        counts[row["kind"]] += 1
        counts["closed"] += not q.facts
        counts["schema_hit"] += prior is not None
        counts["model_only"] += int(
            not any(n in solved for n in ("heuristic", "short", "support", "split"))
        )
        counts["using_learned"] += int(bool(set(path) & set(lib.lemmas)))
        item = dict(
            label="lemma." + k,
            id=k,
            q=q.public(),
            steps=path,
            parents=sorted({v["seed"] for v in row["locs"]}),
            sources=sorted(parents),
            words=q.words(),
            prior=prior,
            kind=row["kind"],
            solvers=sorted(solved),
            expanded=expanded,
            support=row["support"],
        )
        audit.append(item)
        exports.append((item["label"], q, expanded))
        if prior is None:
            discovered.append(item)
    if seen != set(success):
        raise ValueError("missing proposals")
    flat = export(base, a.out / "flat.mm", exports)
    transfer = export(facts, a.out / "specializations.mm", bridges.values())
    dump(a.out / "discoveries.jsonl.gz", audit)
    catalog(
        lib,
        a.out,
        discovered,
        summary=counts,
        solved=len(success),
        tested=len(keys),
        methods=methods,
        flat=flat,
        specializations=transfer,
        schemas=len(schemas),
        ledger=checksum(a.out / "discoveries.jsonl.gz"),
    )
    print(
        "solved",
        len(success),
        "outside earlier closed schemas",
        len(discovered),
        "pullbacks",
        len(bridges),
        counts,
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("stream", type=Path)
    p.add_argument("solve", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("graphs", type=Path, nargs="+")
    p.add_argument("--previous", type=Path)
    main(p.parse_args())
