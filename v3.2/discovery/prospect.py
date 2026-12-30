"""A two-stage, prospective conjecture survey with paired proof attempts."""

from collections import Counter, defaultdict
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path

from .audit import comparison
from .cascade import expose
from .core import Arena, Claim, Game, export, size
from .finite import Agenda
from .interfaces import Tools
from .mutate import Sampler
from .novelty import index
from .official import confirmed
from .produce import one
from .records import check_time, checksum, dump, guard, load, read, write
from .revisit import solve_task


def draw(a):
    guard(a.base, a.before, a.after, a.out, *a.omit, *a.indices)
    a.out.mkdir(parents=True, exist_ok=False)
    first = Arena(a.base, a.before)
    last = Arena(a.base, a.after)
    if not last.text.startswith(first.text):
        raise ValueError("not nested")
    systems = [Agenda(Tools(v)) for v in (first, last)]
    avoid = set()
    for path in a.omit:
        avoid.update(r["id"] for r in load(path))
    for folder in a.indices:
        avoid.update(index(folder)["whole"])
    history = len(avoid)
    cases = []
    counts = {}
    config = dict(cap=a.cap, rounds=a.rounds, preference="walk")
    for seed in range(a.seed, a.seed + a.graphs):
        check_time()
        ag = systems[seed % 2]
        sampler = Sampler(ag.tools, seed, a.width)
        stats = Counter()
        for i, item in sampler.sample(a.attempts, a.modes):
            check_time()
            if size(item.value) > a.cost:
                continue
            task = expose(ag, item)
            if not task:
                continue
            q = task[0]
            k = q.identity()
            if k in avoid:
                stats["omit"] += 1
                continue
            avoid.add(k)
            if one(Game(first, q)) or one(Game(last, q)):
                stats["direct"] += 1
                continue
            cases.append(
                dict(
                    seed=seed,
                    id=k,
                    q=q.public(),
                    index=i,
                    source=asdict(item),
                    origin=ag.tools.lib.base,
                    config=config,
                )
            )
            stats["count"] += 1
            if stats["count"] >= a.limit:
                break
        counts[seed] = dict(stats, draws=sampler.stats["attempts"])
        print(seed, counts[seed], flush=True)
    qfile = a.out / "questions.jsonl.gz"
    data = a.out / "origins.jsonl.gz"
    dump(qfile, ({k: c[k] for k in ("q", "id")} for c in cases))
    dump(data, cases)
    write(
        a.out / "summary.json",
        dict(
            libraries=[first.base, last.base],
            queries=checksum(qfile),
            origins=checksum(data),
            counts=counts,
            n=len(cases),
            history=history,
            modes=a.modes,
            width=a.width,
            cost=a.cost,
            attempts=a.attempts,
            config=config,
            files={
                str(f): checksum(f) for f in [*a.omit, *[d / "summary.json" for d in a.indices]]
            },
        ),
    )


def order(a):
    guard(a.panel, a.ranking, a.out, a.model, a.protocol)
    meta = read(a.panel / "summary.json")
    pred = read(a.ranking)
    if (
        pred["model"] != checksum(a.model)
        or pred["library"] != meta["libraries"][1]
        or pred["queries"] != meta["queries"]
        or pred["queries"] != checksum(a.panel / "questions.jsonl.gz")
        or checksum(a.panel / "origins.jsonl.gz") != meta["origins"]
    ):
        raise ValueError("bad ranking or provenance")
    by = defaultdict(list)
    for c in load(a.panel / "origins.jsonl.gz"):
        by[c["seed"]].append(c["id"])
    scores = {r["id"]: r for r in pred["records"]}
    if len(scores) != meta["n"] or scores.keys() != set().union(*map(set, by.values())):
        raise ValueError("different questions")
    selected = {}
    for name in ("benefit", "confidence", "length", "actions"):
        flip = 1 if name == "actions" else -1
        selected[name] = [
            k
            for batch in by.values()
            for k in sorted(batch, key=lambda t: (flip * scores[t][name], t))[: len(batch) // 5]
        ]
    proof = checksum(a.protocol)
    if a.out.exists():
        raise FileExistsError("will not replace a selection")
    write(
        a.out,
        dict(
            protocol=proof,
            ranking=checksum(a.ranking),
            model=pred["model"],
            inputs=checksum(a.panel / "summary.json"),
            selected=selected,
        ),
    )
    print({n: len(ids) for n, ids in selected.items()}, checksum(a.out), flush=True)


def init(base, before, after):
    global SYSTEMS
    guard(base, before, after)
    SYSTEMS = [Agenda(Tools(Arena(base, p))) for p in (before, after)]


def work(batch):
    out = []
    for c in batch:
        check_time()
        result = dict(id=c["id"])
        for name, ag in zip(("before", "after"), SYSTEMS, strict=True):
            result[name] = solve_task(ag, c, allow_missing=True)
        out.append(result)
    return out


def inputs(a):
    meta = read(a.panel / "summary.json")
    if (
        read(a.lock)["inputs"] != checksum(a.panel / "summary.json")
        or checksum(a.panel / "origins.jsonl.gz") != meta["origins"]
        or checksum(a.panel / "questions.jsonl.gz") != meta["queries"]
    ):
        raise ValueError("prior selection not locked")
    libs = [Arena(a.base, p) for p in (a.before, a.after)]
    if [v.base for v in libs] != meta["libraries"]:
        raise ValueError("changed knowledge")
    cases = list(load(a.panel / "origins.jsonl.gz"))
    qs = list(load(a.panel / "questions.jsonl.gz"))
    if len(cases) != meta["n"]:
        raise ValueError("wrong number of tasks")
    for c, q in zip(cases, qs, strict=True):
        if (
            q["id"] != c["id"]
            or q["q"] != c["q"]
            or Claim.read(q["q"]).identity() != q["id"]
            or c["config"] != meta["config"]
        ):
            raise ValueError("task mismatch")
    return libs, cases


def replay(a):
    guard(a.base, a.before, a.after, a.panel, a.lock, a.out)
    libs, cases = inputs(a)
    a.out.mkdir(parents=True, exist_ok=False)
    lock = checksum(a.lock)
    results = []
    batches = [cases[i : i + 24] for i in range(0, len(cases), 24)]
    with ProcessPoolExecutor(
        a.workers, initializer=init, initargs=(a.base, a.before, a.after)
    ) as pool:
        for part in pool.map(work, batches):
            results.extend(part)
            print(len(results), sum(bool(t["after"]["steps"]) for t in results), flush=True)
    dump(a.out / "solutions.jsonl.gz", results)
    certs = {}
    for name, lib in zip(("before", "after"), libs, strict=True):
        triples = []
        for c, r in zip(cases, results, strict=True):
            if c["id"] != r["id"]:
                raise ValueError("order changed")
            row = r[name]
            if row["steps"]:
                triples.append(("prospect." + c["id"], Claim.read(c["q"]), row["steps"]))
        certs[name] = export(lib, a.out / (name + ".mm"), triples)
        print(name, len(triples), flush=True)
    if lock != checksum(a.lock):
        raise ValueError("selection changed during replay")
    write(
        a.out / "summary.json",
        dict(ledger=checksum(a.out / "solutions.jsonl.gz"), lock=lock, certificates=certs),
    )


def report(a):
    from hashlib import sha256
    from .core import emit

    guard(a.base, a.before, a.after, a.panel, a.lock, a.answers, a.out)
    libs, cases = inputs(a)
    meta = read(a.answers / "summary.json")
    archive = a.answers / "solutions.jsonl.gz"
    if meta["lock"] != checksum(a.lock) or meta["ledger"] != checksum(archive):
        raise ValueError("results have changed")
    answers = list(load(archive))
    by = {r["id"]: r for r in answers}
    audit = {r["id"]: r for r in cases}
    if by.keys() != audit.keys() or len(audit) != len(cases) or len(by) != len(answers):
        raise ValueError("different outcomes")
    added = set(libs[1].labels) - set(libs[0].labels)
    systems = {}
    for name, lib in zip(("before", "after"), libs, strict=True):
        check = confirmed(a.answers / (name + ".mm"))
        stream = sha256(lib.text.encode("utf8"))
        solved = {}
        for c in cases:
            k = c["id"]
            row = by[k][name]
            path = row["steps"]
            solved[k] = dict(won=bool(path))
            if not path:
                continue
            q = Claim.read(c["q"])
            if not Game(lib, q).complete(path):
                raise ValueError("illegal proof")
            stream.update(emit(lib, q, path, "prospect." + k).encode("utf8"))
        if (
            stream.hexdigest() != check["sha256"]
            or check["sha256"] != meta["certificates"][name]["sha256"]
        ):
            raise ValueError("wrong proof file")
        systems[name] = solved
    ranks = read(a.lock)["selected"]

    def counts(ids):
        s = Counter()
        seeds = Counter()
        for k in ids:
            s["n"] += 1
            seeds[audit[k]["seed"]] += 1
            old = by[k]["before"]
            now = by[k]["after"]
            use = bool(set(now["steps"]) & added)
            s["before"] += bool(old["steps"])
            s["after"] += bool(now["steps"])
            s["gain"] += bool(now["steps"]) and not old["steps"]
            s["loss"] += bool(old["steps"]) and not now["steps"]
            s["gain_called"] += use and not old["steps"]
            s["after_structural"] += now["trials"][-1] == "structural"
            s["after_invalid"] += now["trials"][-1] == "invalid"
            s["before_missing"] += "no_projection" in old["trials"]
            s["after_missing"] += "no_projection" in now["trials"]
        return dict(s, groups=len(seeds))

    overall = counts(by)
    uniform = Counter()
    for seed in set(c["seed"] for c in cases):
        stat = counts(c["id"] for c in cases if c["seed"] == seed)
        for k, v in stat.items():
            if k != "groups":
                uniform[k] += v * (stat["n"] // 5) / stat["n"]
    stats = {n: counts(ids) for n, ids in ranks.items()}
    comparisons = {}
    for other in ("confidence", "length", "actions"):
        trial = {
            m: {k: dict(won=systems["after"][k]["won"] and k in ids) for k in by}
            for m, ids in ranks.items()
            if m in ("benefit", other)
        }
        comparisons[other] = comparison(trial, audit, list(by), ["benefit"], [other])
    common = [
        k
        for k, v in by.items()
        if all("no_projection" not in v[n]["trials"] for n in ("before", "after"))
    ]
    report = dict(
        all=overall,
        common=counts(common),
        common_paired=comparison(systems, audit, common, ["after"], ["before"]) if common else None,
        paired=comparison(systems, audit, list(by), ["after"], ["before"]),
        sources={
            name: counts(c["id"] for c in cases if c["origin"] == lib.base)
            for name, lib in zip(("before", "after"), libs, strict=True)
        },
        modes={
            m: counts(c["id"] for c in cases if c["source"]["mode"] == m)
            for m in sorted({c["source"]["mode"] for c in cases})
        },
        uniform={k: round(v, 3) for k, v in uniform.items()},
        selected=stats,
        yield_per_all_inputs=comparisons,
        additions=sorted(added),
        verification=meta,
    )
    write(a.out, report)
    print(overall, report["uniform"], stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(required=True)
    for name, fn, fields in (
        ("draw", draw, "base before after out"),
        ("order", order, "panel ranking model protocol out"),
        ("replay", replay, "base before after panel lock out"),
        ("report", report, "base before after panel lock answers out"),
    ):
        s = sub.add_parser(name)
        s.set_defaults(run=fn)
        for k in fields.split():
            s.add_argument(k, type=Path)
        if name == "draw":
            s.add_argument("--omit", type=Path, nargs="+", required=True)
            s.add_argument("--indices", type=Path, nargs="+", required=True)
            s.add_argument("--cap", type=int, default=28)
            s.add_argument("--rounds", type=int, default=4)
            s.add_argument("--cost", type=int, default=15)
            s.add_argument("--width", type=int, default=19)
            s.add_argument("--graphs", type=int, default=12)
            s.add_argument("--attempts", type=int, default=5000)
            s.add_argument("--seed", type=int, default=3351000)
            s.add_argument("--limit", type=int, default=120)
            s.add_argument(
                "--modes",
                nargs="+",
                default=["grammar", "shuffle", "mutation", "wiring", "independent", "graft"],
            )
        if name == "replay":
            s.add_argument("--workers", type=int, default=4)
    args = p.parse_args()
    args.run(args)
