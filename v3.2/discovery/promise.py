"""Blind evaluation and virtual budget allocation on public conjectures."""

import argparse
from collections import Counter
from pathlib import Path

from .core import Arena, Claim, Game
from .evaluate import panel, Model
from .features import allocate, insert
from .novelty import index
from .produce import one
from .records import guard, read, checksum, load, dump, write, check_time
from .search import legal


def public(a):
    guard(a.base, a.extra, a.out, a.ledger, *a.omit, *a.indices)
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    avoid = set()
    for path in a.omit:
        avoid.update(t["id"] for t in load(path))
    for folder in a.indices:
        avoid.update(index(folder)["whole"])
    audit = {}
    questions = []
    stats = Counter()
    for row in load(a.ledger):
        k = row["id"]
        if k in avoid:
            stats["seen"] += 1
            continue
        q = Claim.read(row["q"])
        if k != q.identity() or k in audit or q.facts:
            raise ValueError("not a fresh closed conjecture")
        if one(Game(lib, q)):
            stats["direct"] += 1
            continue
        questions.append(dict(id=k, q=row["q"]))
        audit[k] = dict(seed=row["seed"], words=q.words(), source=row["source"]["mode"])
    out = a.out / "questions.jsonl.gz"
    dump(out, questions)
    write(a.out / "audit.json", audit)
    write(
        a.out / "summary.json",
        dict(
            library=lib.base,
            n=len(questions),
            removed=stats,
            files={
                str(f): checksum(f)
                for f in [*a.omit, a.ledger, *[d / "summary.json" for d in a.indices]]
            },
            queries=checksum(out),
        ),
    )
    print("exposed", len(questions), stats, flush=True)


def rank(a):
    guard(a.base, a.extra, a.queries, a.model, a.out)
    lib = Arena(a.base, a.extra)
    model = Model(lib, a.model, a.device)
    records = score(model, lib, panel(a.queries))
    write(
        a.out,
        dict(
            queries=checksum(a.queries), library=lib.base, model=checksum(a.model), records=records
        ),
    )


def score(model, lib, queries):
    import torch
    from .network import prepare

    records = []
    for pos in range(0, len(queries), 128):
        check_time()
        data = []
        for k, q in queries[pos : pos + 128]:
            g = Game(lib, q)
            options, work, cut = legal(g, g.root, 16000, shortcuts=True)
            if cut or any(not x.goals for x in options):
                raise ValueError("not an open decision")
            if not options:
                records.append(
                    dict(
                        id=k, benefit=-2.0, confidence=-1.0, length=-q.words(), actions=0, work=work
                    )
                )
                continue
            entry = model.codec.features(g, g.root, options)
            data.append((k, q, entry, options, work))
        if not data:
            continue
        arr = allocate(len(data), max(len(x[2][0]) for x in data), max(len(x[3]) for x in data))
        for i, r in enumerate(data):
            insert(arr, i, r[2])
        with torch.inference_mode():
            v = prepare(arr, model.device)
            logits, won, cost = model.net(**v, bank=model.bank, encoded=model.encoded)
            moves = logits.argmax(-1)
            take = (torch.arange(len(data), device=model.device), moves)
            scores = (won[take].sigmoid() - cost[take].sigmoid()).cpu().tolist()
            confidence = logits.softmax(-1)[take].cpu().tolist()
            chosen = moves.cpu().tolist()
        for i, (k, q, _, options, work) in enumerate(data):
            records.append(
                dict(
                    id=k,
                    benefit=scores[i],
                    confidence=confidence[i],
                    length=-q.words(),
                    actions=len(options),
                    work=work,
                    top=options[chosen[i]].step,
                )
            )
    if len(records) != len(queries):
        raise ValueError("missing ratings")
    return records


def compare(a):
    from .audit import verify_ledger, summarize

    guard(a.base, a.extra, a.panel, a.ranking, a.cascade, a.check, a.answers, a.out, *a.additions)
    lib = Arena(a.base, a.extra)
    query = a.panel / "questions.jsonl.gz"
    audit = read(a.panel / "audit.json")
    preds = read(a.ranking)
    solved, meta = verify_ledger(lib, query, a.answers)
    if (
        preds["queries"] != checksum(query)
        or preds["library"] != lib.base
        or preds["model"] != meta["checks"]["F"]
    ):
        raise ValueError("prediction leakage or model mismatch")
    rated = {row["id"]: row for row in preds["records"]}
    check = read(a.check)
    if (
        checksum(a.cascade) != check["data"]
        or check["checked"]["after"]["certificate"]["library"] != lib.base
    ):
        raise ValueError("unmatched structural search")
    paths = {r["id"]: r["after"] for r in load(a.cascade) if r["id"] in audit}
    if audit.keys() != paths.keys() or audit.keys() != rated.keys():
        raise ValueError("different inputs")
    overview = summarize(
        solved, audit, {"F/H": (["F"], ["heuristic"]), "F/short": (["F"], ["short"])}
    )
    outcomes = {
        "structure": {k for k, v in paths.items() if v["steps"]},
        "long": {k for k, v in paths.items() if v["mode"] == "structural"},
    }
    outcomes.update(
        {name: {k for k, r in rows.items() if r["won"]} for name, rows in solved.items()}
    )
    origins = set()
    for path in a.additions:
        origins.update(read(path)["kept"])
    sets = {k: len(v) for k, v in outcomes.items()}
    called = {
        name: sum(bool(set(r["path"]) & origins) for r in rows.values())
        for name, rows in solved.items()
    }
    sets["F_outside_structure"] = len(outcomes["F"] - outcomes["structure"])
    sets["F_exclusive"] = len(
        outcomes["F"] - outcomes["structure"] - outcomes["heuristic"] - outcomes["short"]
    )
    sets["structure_exclusive"] = len(
        outcomes["structure"] - set.union(*(outcomes[k] for k in solved))
    )
    sets["any"] = len(set().union(*outcomes.values()))
    top = len(audit) // 5
    expected = {name: round(len(ids) * top / len(audit), 2) for name, ids in outcomes.items()}
    yield_counts = {}
    for order in ("benefit", "confidence", "length"):
        ids = sorted(audit, key=lambda k: (-rated[k][order], k))[:top]
        yield_counts[order] = {k: len(set(ids) & s) for k, s in outcomes.items()}
    write(
        a.out,
        dict(
            n=len(audit),
            budget=top,
            solved=sets,
            expected=expected,
            top=yield_counts,
            calls=called,
            expanded=overview["all"],
            checks=meta["checks"],
            certificate=meta["certificate"],
            ranking=checksum(a.ranking),
            public=checksum(query),
            work=sum(r["work"] for r in rated.values()),
        ),
    )
    print(sets, called, top, expected, yield_counts, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="task", required=True)
    for name, fn, fields in (
        ("public", public, ("ledger", "out")),
        ("rank", rank, ("queries", "model", "out")),
        ("compare", compare, ("panel", "ranking", "cascade", "check", "answers", "out")),
    ):
        s = subs.add_parser(name)
        s.set_defaults(runner=fn)
        for k in ("base", "extra", *fields):
            s.add_argument(k, type=Path)
        if name == "public":
            s.add_argument("--omit", nargs="+", type=Path, required=True)
            s.add_argument("--indices", nargs="+", type=Path, required=True)
        if name == "rank":
            s.add_argument("--device", default="cuda")
        if name == "compare":
            s.add_argument("--additions", type=Path, nargs="+", required=True)
    args = p.parse_args()
    args.runner(args)
