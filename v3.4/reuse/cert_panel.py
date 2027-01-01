"""Rebuild every distinct successful primary or counterfactual path using axioms only."""

from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter, process_time

from evolution.ledger import EXE, checksum, key, read, stop, write
from evolution.proof import Packet
from evolution.study import basis

from .certify import certify
from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    require,
    seal,
)
from .lock import load_lock
from .panel import load_shelves
from .tail import flatten


def proofs(qs, archive, g, library):
    for q, record in zip(qs, archive, strict=True):
        base, _, _, trials, _ = record
        seen = set()
        for path in [base[0], *(r[4] for r in trials)]:
            if path and tuple(path) not in seen:
                seen.add(tuple(path))
                yield flatten(g, library, q, path)


def check(job):
    a, n, plan = job
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    base = basis(a.root, n)
    g = load_base(a.root, n)
    run = read(a.observed / "plan.json")
    if (
        require(a.observed, n)["base"] != g.info["sha"]
        or checksum(a.observed / "complete.json") != plan["result"]
    ):
        raise ValueError("result changed")
    question = run["input"][n]["questions"] if a.catalog else run["questions"][n]
    if checksum(a.source / "public" / n / "questions.json.gz") != question:
        raise ValueError("different public questions")
    qs = questions(a.source / "public", n)
    mission = run.get("config", {})
    if a.catalog:
        from evolution.proof import Derivation

        note = require(a.catalog, n)
        if checksum(a.catalog / "complete.json") != plan["catalog"] or note["base"] != g.info["sha"]:
            raise ValueError("mixed sources")
        for field, filename in (("library", "library.json.gz"), ("old", "baseline.json.gz")):
            if note[filename] != run["input"][n][field]:
                raise ValueError("different observed library")
        old = (
            [Derivation.read(x) for x in read(a.catalog / n / "baseline.json.gz")]
            if mission["prior"]
            else []
        )
        extra = [Derivation.read(x) for x in read(a.catalog / n / "library.json.gz")]
    elif run.get("live"):
        old, extra, _, _ = load_shelves(a.lock, n, [run["experiment"]["book"]])
    else:
        names = [mission["background"]] if "continuation" in mission else run["experiment"]["arms"]
        old, extra, _, _ = load_shelves(a.lock, n, names)
    if a.catalog:
        log = read(a.observed / n / "outcomes.json.gz")
    elif "continuation" in mission:
        log = []
        for row in read(a.observed / n / "history.json.gz"):
            paths = [row["short"][0]]
            for pivot in row["pivots"]:
                paths.append(pivot["response"][0])
                if "without" in pivot:
                    paths.append(pivot["without"][0])
            log.append(([[]], None, None, [[0, 0, 0, 0, path] for path in paths if path], []))
    elif "repeats" in run and "warm" in run:
        # Sort the physical arms' macro indices into [historical, distinct].
        # Some controls deliberately duplicate the historical rules as extras.
        if not run.get("live"):
            _, extra, _, _ = load_shelves(a.lock, n, ["distinct"])
        measurement = read(a.observed / n / "sample.json.gz")
        qs = [qs[j] for j in measurement["ids"]]
        offset = len(g.blueprints) + len(old)
        paths = [[] for _ in qs]
        for name, row in measurement["answers"].items():
            shift = len(old) if name in ("both9", "refresh9") else 0
            for outcomes, (answer, _) in zip(paths, row, strict=True):
                if answer[0]:
                    outcomes.append([v - shift if v >= offset else v for v in answer[0]])
        log = [([[]], None, None, [[0, 0, 0, 0, path] for path in solved], []) for solved in paths]
    elif "caps" in run:
        # A longer search uses only the historical shelf. Reuse the same
        # certificate path without ever accepting a new-rule index.
        extra = []
        log = [(ans, None, None, [], []) for ans, _ in read(a.observed / n / "answers.json.gz")]
    else:
        log = read(a.observed / n / "table.json.gz")
    certificates = []
    rows = []
    for item in proofs(qs, log, g, old + extra):
        if not rows or rows[-1].n == a.chunk:
            if rows:
                certificates.append(
                    certify(rows.pop(), folder, "answers" + str(len(certificates)), a.official)
                )
            rows.append(Packet(base, g))
        rows[-1].append(item)
    if rows:
        certificates.append(certify(rows.pop(), folder, "answers" + str(len(certificates)), a.official))
    expected = sum(bool(b[0]) + len({tuple(t[4]) for t in tape if t[4]}) for b, _, _, tape, _ in log)
    if sum(x["proofs"] for x in certificates) != expected:
        raise ValueError("missing answers")
    write(folder / "proofs.json", certificates)
    info = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        proofs=expected,
        rejected=sum(v["rejected_once"] for v in certificates),
        cpu=process_time() - cpu,
        seconds=perf_counter() - tic,
    )
    seal(folder, info, ["proofs.json"])
    return n, expected, info["rejected"], round(info["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("observed", type=Path)
    p.add_argument("source", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--catalog", type=Path, help="certify a full probe archive before admission")
    p.add_argument("--official", action="store_true")
    p.add_argument("--chunk", type=int, default=1024)
    a = p.parse_args()
    stop()
    if not a.catalog:
        load_lock(a.lock)
        if checksum(a.lock / "lock.json") != read(a.observed / "plan.json")["lock"]:
            raise ValueError("different libraries")
    plan = dict(
        origins=origins(a),
        lock=None if a.catalog else checksum(a.lock / "lock.json"),
        result=checksum(a.observed / "complete.json"),
        checker=checksum(EXE) if a.official else None,
        chunk=a.chunk,
    )
    if a.catalog:
        plan["catalog"] = checksum(a.catalog / "complete.json")
    declare(a.out, plan)
    parallel(
        check,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [*bases(a), a.catalog or a.lock, a.observed, a.source / "public", a.out, EXE],
        a.workers,
    )
    finish(a.out, a.systems)
