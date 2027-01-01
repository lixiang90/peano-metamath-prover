"""Recheck frozen interventions with physical sublibraries, without an outcome tape.

Unchanged foreground search is shared across the original arms. Every successful
terminal use additionally gets a full restart with only that rule and a full
restart with the rule physically removed. No reference table is readable by
the search workers. The parent compares answer, cost, reason and path.
"""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from pathlib import Path
from time import perf_counter, process_time

from evolution.ledger import checksum, key, read, stop, write
from evolution.search import Answer

from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    parallel,
    pending,
    questions,
    require,
    seal,
)
from .lock import load_lock
from .panel import load_shelves, masked_results
from .policy import load
from .scan import decode
from .tail import Engine, Index, bitset, select


def renumber(ans, offset, selected):
    path = tuple(v if v < offset else offset + selected[v - offset] for v in ans.path)
    return Answer(path, ans.expanded, ans.tested, ans.reason)


def repeat(job):
    a, n, plan = job
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    cfg = plan["experiment"]
    if g.info["sha"] != plan["origins"][n]:
        raise ValueError("wrong grammar")
    if checksum(a.source / n / "questions.json.gz") != plan["questions"][n]:
        raise ValueError("questions changed")
    qs = questions(a.source, n)
    old, entries, picks, ids = load_shelves(a.lock, n, cfg["arms"])
    if key([ids, picks]) != plan["indices"][n]:
        raise ValueError("choice mismatch")
    solver = Engine(g, load(a.lock / "core"), old, [], cfg, check=False)
    actual = {arm: tuple(sorted(selected)) for arm, selected in picks.items()}

    @lru_cache(maxsize=128)
    def index(selected):
        return Index(g, [entries[j] for j in selected])

    def invoke(q, selected, existing=None):
        solver.index = index(selected)
        base, p, holes = solver.search(q) if existing is None else existing
        trials = solver.scan(base, p, holes, solver.index.full)
        result, idx = select(base, trials, solver.index.full, solver.budget)
        answer = renumber(result, solver.offset, selected)
        return answer, None if idx is None else selected[idx]

    stats = Counter()
    logs = []
    for i, q in enumerate(qs):
        if not i % 48:
            stop(a.out)
        ordinary = solver.search(q)
        base = ordinary[0]
        stats.update(base=1, won=int(bool(base.path)))
        cells = {}
        saved = {}
        if not base.path:
            for arm, chosen in actual.items():
                result, idx = invoke(q, chosen, ordinary)
                stats.update(physical=1)
                if idx is None:
                    if result.path:
                        raise ValueError("missing entry ID")
                    cells[arm] = [result.public(), None, None, None]
                else:
                    if idx not in saved:
                        saved[idx] = invoke(q, (idx,))[0]
                        stats["single"] += 1
                    without = tuple(j for j in chosen if j != idx)
                    removal, alt = invoke(q, without)
                    if alt == idx or solver.offset + idx in removal.path:
                        raise ValueError("withdrawn rule used")
                    if saved[idx].path != result.path:
                        raise ValueError("standalone use differs")
                    stats.update(withdrawals=1, lost=int(not removal.path))
                    cells[arm] = [result.public(), idx, saved[idx].public(), removal.public()]
        logs.append([base.public(), cells])
    write(folder / "answers.json.gz", logs)
    note = dict(
        system=n,
        base=g.info["sha"],
        plan=key(plan),
        counts=stats,
        work=solver.stats,
        cpu=process_time() - cpu,
        seconds=perf_counter() - tic,
    )
    seal(folder, note, ["answers.json.gz"])
    return n, len(qs), stats["withdrawals"], stats["single"], round(note["seconds"], 1)


def compare(logs, reference, picks, cfg):
    from evolution.search import Budget

    budget = Budget(**cfg["budget"])
    masks = {k: bitset(ids) for k, ids in picks.items()}
    stats = Counter()
    for i, ((answer, actual), record) in enumerate(zip(logs, reference, strict=True)):
        base, _, _, trials, _ = decode(record)
        if base != Answer.read(answer):
            raise ValueError(f"different base {i}")
        if base.path:
            if actual or trials:
                raise ValueError("intervention after success")
            stats.update(shared=len(masks))
            continue
        if set(actual) != set(masks):
            raise ValueError("missing response")
        for name, solved, idx, only, removed in masked_results(base, trials, masks, budget):
            alt, j, single, without = actual[name]
            if solved != Answer.read(alt) or j != idx:
                raise ValueError(f"different answer {name} {i}")
            stats["answers"] += 1
            if idx is not None:
                if only != Answer.read(single) or removed != Answer.read(without):
                    raise ValueError(f"different removal {name} {i}")
                stats.update(withdrawals=1, single=1, critical=int(not removed.path))
    return stats


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path, help="directory of PUBLIC question sheets")
    p.add_argument("observed", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    a = p.parse_args()
    load_lock(a.lock)
    plan = read(a.observed / "plan.json")
    if checksum(a.lock / "lock.json") != plan["lock"]:
        raise ValueError("changed input lock")
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    paths = [a.out, *bases(a), a.lock / "core"]
    for n in a.systems:
        paths.extend(
            [
                a.source / n / "questions.json.gz",
                a.lock / "admit" / (n + ".json"),
                a.lock / "banks" / (n + ".json.gz"),
            ]
        )
    parallel(repeat, jobs, paths, a.workers)
    finish(a.out, a.systems)
    report = {}
    for n in a.systems:
        stop(a.out)
        require(a.observed, n)
        _, _, picks, _ = load_shelves(a.lock, n, plan["experiment"]["arms"])
        report[n] = compare(
            read(a.out / n / "answers.json.gz"),
            read(a.observed / n / "table.json.gz"),
            picks,
            plan["experiment"],
        )
    write(a.out / "comparison.json", report)
    print("Identical", sum((Counter(v) for v in report.values()), Counter()))
