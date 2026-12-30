"""Minimal verifiable receipts for paired wins *and* losses on unseen tasks.

Retain only the dependencies of one proof from each mechanism and winning
policy. Selection is for illustration after evaluation, never for fitting.
"""

import argparse
from collections import defaultdict
import gc
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory

from .balance import locate
from .chronicle import agenda_for, checked_blocks, verify, verify_blocks
from .contest import load_panel, solve
from .core import Arena, Claim, Game
from .horizon import materialize
from .prune import closure, parse
from .records import EXE, checksum, guard, load, read, write
from .sieve import visible


def pick(examples):
    # Precedence for demonstrated accumulation, then a short public target.
    groups = defaultdict(list)
    for item in examples:
        groups[item["mechanism"], item["arm"]].append(item)
    for k, rows in sorted(groups.items()):
        best = max(
            rows,
            key=lambda r: (
                not r["initial"],
                r["depth"],
                r["new_formula"],
                -r["words"],
                -r["steps"],
                -r["seed"],
                r["id"],
            ),
        )
        yield k, best


def confirm(folder, job, item, source):
    location = folder / job["name"]
    summary = read(location / "result.json")
    file = location / "solutions.jsonl.gz"
    if (
        summary["job"] != job
        or checksum(file) != summary["ledger"]
        or checksum(location / "result.json") != source["results"][job["name"]]
    ):
        raise ValueError("missing proof for paired task")
    return next(q for q in load(file) if q["id"] == item["id"])


def demonstrate(a, tmp, item, example, job, other, source, history):
    world = locate(job, a.folder.parent)
    prefix = tmp / "source.mm"
    materialize(a.initial, world, prefix, job["generation"])
    if checksum(prefix) != job["library"]:
        raise ValueError("changed evaluation library")
    lib = Arena(a.base, prefix, strict=False)
    ag = agenda_for(lib)
    goal = Claim.read(example["q"])
    if goal.identity() != item["id"] or item["q"] != example["q"]:
        raise ValueError("changed public goal")
    recorded = confirm(a.folder, job, item, source)
    lost = confirm(a.folder, other, item, source)
    fresh = solve(ag, example)
    if (
        not fresh["steps"]
        or fresh["direct"]
        or lost["steps"]
        or tuple(fresh["steps"]) != tuple(recorded["steps"])
    ):
        raise ValueError("unable to replay the winning side")
    calls = sorted({n for n in fresh["steps"] if n.startswith("closed.")})
    if calls != item["use"]:
        raise ValueError("citation set changed")
    alternatives = []
    triples = []
    for k, n in enumerate(calls):
        restricted = visible(lib, set(lib.labels) - {n})
        outcome = solve(agenda_for(restricted, ag.tools.maps), example)
        s = outcome["steps"]
        if n in s or s and not Game(restricted, goal).complete(s):
            raise ValueError("invalid restricted proof")
        if s:
            triples.append((f"alt{k}." + item["id"], goal, s))
        alternatives.append(
            dict(removed=n, alternative=bool(s), steps=len(s), trials=outcome["trials"])
        )
    checks = verify_blocks(lib, tmp, checked_blocks(lib, triples))
    target = "exam." + item["id"]
    block = checked_blocks(lib, [(target, goal, fresh["steps"])])[target]
    beginning = a.initial.read_bytes()
    blocks, deps = parse(beginning, prefix.read_bytes() + block)
    required = closure([target], deps)
    path = tmp / "trace.mm"
    path.write_bytes(beginning + b"".join(b for n, b in blocks.items() if n in required))
    check = verify(path)
    name = item["mechanism"] + "-" + item["arm"]
    dest = a.out / (name + ".mm.gz")
    dest.write_bytes(gzip.compress(path.read_bytes(), compresslevel=7, mtime=0))
    kept = {r["name"]: r for r in history["discoveries"]}
    log = []
    for n in blocks:
        if n not in required:
            continue
        if n == target:
            log.append(
                dict(
                    name=n,
                    generation=job["generation"] + 1,
                    statement=goal.public(),
                    parents=sorted(set(deps[n])),
                    steps=len(fresh["steps"]),
                    test=True,
                )
            )
        else:
            meta = kept[n]
            if sorted(set(deps[n])) != meta["parents"]:
                raise ValueError("unverified ancestor")
            log.append(dict(meta, test=False))
    lib.compile.cache_clear()
    return dict(
        source=item,
        config=example["config"],
        file=dest.name,
        compressed=checksum(dest),
        certificate=check,
        library=job["library"],
        baseline_library=other["library"],
        alternatives=alternatives,
        verification=checks,
        trial=fresh["trials"],
        opposing_trial=lost["trials"],
        chain=log,
    )


def run(a):
    guard(a.base, a.initial, a.panel, a.folder.parent, a.out, EXE)
    detail = read(a.detail)
    audit = read(a.audit)
    meta, tasks = load_panel(a.panel)
    source = read(a.folder / "complete.json")
    if (
        detail["panel"] != meta["panel"]
        or detail["audit"] != checksum(a.audit)
        or detail["source"] != checksum(a.folder / "complete.json")
        or checksum(a.folder / "plan.json") != source["plan"]
    ):
        raise ValueError("mismatched source")
    jobs = {(j["seed"], j["arm"]): j for j in read(a.folder / "plan.json")["jobs"]}
    a.out.mkdir(parents=True, exist_ok=False)
    goals = {r["id"]: r for r in tasks}
    reports = []
    for (mode, arm), item in pick(detail["exceptions"]):
        seed = item["seed"]
        job = jobs[seed, arm]
        other = jobs[seed, "short" if arm == "value" else "value"]
        with TemporaryDirectory(dir=a.out) as tmp:
            report = demonstrate(
                a,
                Path(tmp),
                item,
                goals[item["id"]],
                job,
                other,
                source,
                audit["worlds"][arm][str(seed)],
            )
        reports.append(report)
        print(
            mode,
            arm,
            seed,
            Claim.read(item["q"]).describe(),
            len(report["chain"]),
            report["certificate"]["proofs"],
            flush=True,
        )
        gc.collect()
    write(a.out / "cases.json", dict(panel=meta["panel"], source=checksum(a.detail), cases=reports))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "panel", "folder", "audit", "detail", "out"):
        p.add_argument(k, type=Path)
    run(p.parse_args())
