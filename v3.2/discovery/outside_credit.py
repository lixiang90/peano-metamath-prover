"""Test actual external citations by removing one currently usable rule.

Only common non-direct problems enter the replay. A successful alternative
does not require the two proof paths to use the same bindings. Already proved
descendants of the hidden action remain in the library, as in delayed.py.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from .balance import evaluate, locate
from .chronicle import agenda_for, checked_blocks, verify_blocks
from .contest import load_panel, solve
from .core import Arena, Claim, Game
from .horizon import materialize
from .records import EXE, check_time, checksum, dump, guard, key, load, read, write
from .sieve import visible


def references(row):
    return sorted({n for n in row["steps"] if n.startswith("closed.")})


def eligible(arms, anchor):
    first = arms["short"]
    if any(rows.keys() != first.keys() for rows in arms.values()):
        raise ValueError("different question sets")
    return [
        i
        for i in first
        if not anchor[i]["direct"] and not any(rows[i]["direct"] for rows in arms.values())
    ]


def recipe(root, study):
    scores = root / (study + "Scores")
    panel = root / (("test" if study == "main" else study) + "Panel")
    meta, tasks = load_panel(panel)
    public = {z["id"]: z for z in tasks}
    plan, outcomes, info = evaluate(scores)
    detail = read(root / (study + "Detail.json"))
    audit = read(root / (study + "Audit.json"))
    if (
        meta["panel"] != plan["panel"]
        or meta["panel"] != detail["panel"]
        or detail["audit"] != checksum(root / (study + "Audit.json"))
        or detail["source"] != checksum(scores / "complete.json")
    ):
        raise ValueError("unlinked public examination")
    anchors = outcomes[0, 0, "initial"]
    jobs = []
    counts = defaultdict(Counter)
    for s in audit["seeds"]:
        check_time()
        group = {m: v for (seed, j, m), v in outcomes.items() if seed == s}
        common = eligible(group, anchors)
        for arm in ("short", "value"):
            history = audit["worlds"][arm][str(s)]
            labels = {r["name"] for r in history["discoveries"]}
            job = info[s, len(history["trace"]), arm]
            cases = []
            for i in common:
                row = group[arm][i]
                calls = references(row)
                counts[arm].update(n=1, use=bool(calls))
                if not calls:
                    continue
                if not set(calls) <= labels or public[i]["mechanism"] != row["mechanism"]:
                    raise ValueError("unknown action")
                opponent = group["short" if arm == "value" else "value"][i]
                cases.append(
                    dict(
                        target=public[i],
                        steps=row["steps"],
                        use=calls,
                        exclusive=not bool(opponent["steps"]),
                    )
                )
            jobs.append((job, cases))
    for arm, c in counts.items():
        if any(v != detail["usage"][arm]["all"][k] for k, v in c.items()):
            raise ValueError("incorrect exposure totals")
    return jobs


def remove_one(args):
    base, initial, root, out, job, cases = args
    check_time(out)
    folder = out / job["name"]
    folder.mkdir(exist_ok=True)
    started = perf_counter()
    work = defaultdict(list)
    for x in cases:
        for n in x["use"]:
            work[n].append(x)
    with TemporaryDirectory(dir=folder) as tmp:
        tmp = Path(tmp)
        source = tmp / "world.mm"
        materialize(initial, locate(job, root), source, job["generation"])
        if checksum(source) != job["library"]:
            raise ValueError("different held-out library")
        lib = Arena(base, source, strict=False)
        if tuple(sorted(lib.labels)) != lib.labels:
            raise ValueError("withdrawal could change action order")
        maps = agenda_for(lib).tools.maps
        for case in cases:
            row = case["target"]
            q = Claim.read(row["q"])
            if q.identity() != row["id"] or not Game(lib, q).complete(case["steps"]):
                raise ValueError("unrecognized external proof")
        records = []
        alternatives = {}
        for n in sorted(work):
            if n not in lib.labels:
                raise ValueError("missing historical action")
            restricted = visible(lib, set(lib.labels) - {n})
            ag = agenda_for(restricted, maps)
            for case in work[n]:
                check_time(out)
                target = case["target"]
                q = Claim.read(target["q"])
                result = solve(ag, target)
                steps = result["steps"]
                if (
                    result["direct"]
                    or n in steps
                    or (steps and not Game(restricted, q).complete(steps))
                ):
                    raise ValueError("invalid replacement")
                cert = None
                if steps:
                    sig = (target["id"], tuple(steps))
                    if sig not in alternatives:
                        tag = f"alternate{len(alternatives)}." + target["id"]
                        alternatives[sig] = (tag, q, steps)
                    cert = alternatives[sig][0]
                records.append(
                    dict(
                        target=target["id"],
                        mode=target["mechanism"],
                        hidden=n,
                        exclusive=case["exclusive"],
                        original=len(case["steps"]),
                        trials=result["trials"],
                        steps=steps,
                        cert=cert,
                    )
                )
        checks = verify_blocks(lib, tmp, checked_blocks(lib, alternatives.values()))
    file = folder / "alternatives.jsonl.gz"
    dump(file, records)
    report = dict(
        job=job,
        cases=key(cases),
        ledger=checksum(file),
        n=len(cases),
        pairs=len(records),
        needed=sum(not r["steps"] for r in records),
        different=len(alternatives),
        checks=checks,
        seconds=perf_counter() - started,
    )
    write(folder / "summary.json", report)
    return job["name"], report["pairs"], report["needed"], round(report["seconds"], 1)


def verify_rows(cases, rows):
    expected = {(case["target"]["id"], n): case for case in cases for n in case["use"]}
    unique = {}
    if len(expected) != len(rows):
        raise ValueError("missing withdrawals")
    for r in rows:
        i, n = r["target"], r["hidden"]
        case = expected.pop((i, n), None)
        if (
            case is None
            or r["exclusive"] != case["exclusive"]
            or r["mode"] != case["target"]["mechanism"]
            or r["original"] != len(case["steps"])
            or n in r["steps"]
            or bool(r["steps"]) != bool(r["cert"])
        ):
            raise ValueError("withdrawal does not match original call")
        if r["steps"]:
            route = (i, tuple(r["steps"]))
            if unique.setdefault(r["cert"], route) != route:
                raise ValueError("proof receipt collision")
    return len(unique)


def validated(folder, job, cases):
    info = read(folder / "summary.json")
    file = folder / "alternatives.jsonl.gz"
    if info["ledger"] != checksum(file) or info["job"] != job or info["cases"] != key(cases):
        raise ValueError("changed inputs or replay data")
    rows = list(load(file))
    distinct = verify_rows(cases, rows)
    if (
        info["different"] != distinct
        or info["n"] != len(cases)
        or info["pairs"] != len(rows)
        or info["needed"] != sum(not r["steps"] for r in rows)
        or bool(info["checks"]) != bool(distinct)
    ):
        raise ValueError("incomplete alternative certificate")
    return rows


def run(a):
    out = a.root / (a.study + "Replay")
    inputs = [a.base, a.initial, a.root, EXE]
    guard(*inputs)
    jobs = recipe(a.root, a.study)
    out.mkdir(exist_ok=a.resume)
    pending = []
    for job, cases in jobs:
        folder = out / job["name"]
        if (folder / "summary.json").exists():
            validated(folder, job, cases)
        else:
            pending.append((a.base, a.initial, a.root, out, job, cases))
    with ProcessPoolExecutor(
        a.workers, max_tasks_per_child=1, initializer=guard, initargs=tuple(inputs)
    ) as pool:
        for status in pool.map(remove_one, pending):
            print(*status, flush=True)
    results = {}
    for job, cases in jobs:
        folder = out / job["name"]
        validated(folder, job, cases)
        results[job["name"]] = checksum(folder / "summary.json")
    write(
        out / "complete.json",
        dict(source=checksum(a.root / (a.study + "Detail.json")), reports=results),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "root"):
        p.add_argument(k, type=Path)
    p.add_argument("study", choices=("main", "switch", "shuffle"))
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
