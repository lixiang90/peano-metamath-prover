"""Blind longer search. Replay the original 9-state result before comparing curves."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation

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
from .policy import load
from .tail import Engine


def deeper(job):
    a, n, plan = job
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    cfg = plan["experiment"]
    g = load_base(a.root, n)
    if checksum(a.source / n / "questions.json.gz") != plan["questions"][n]:
        raise ValueError("different subjects")
    if g.info["sha"] != plan["origins"][n]:
        raise ValueError("input mismatch")
    qs = questions(a.source, n)
    bank = read(a.lock / "banks" / (n + ".json.gz"))
    prior = [Derivation.read(v) for v in bank["prior"]]
    policy = load(a.lock / "core")
    caps = plan["caps"]
    solver = Engine(g, policy, prior, [], {**cfg, "budget": caps[-1]})
    control = Engine(g, policy, prior, [], cfg)
    table = []
    for j, q in enumerate(qs):
        if not j % 64:
            stop(a.out)
        answer = solver.search(q)[0]
        strict = solver.checked(q, answer.path)
        if not j % 19:
            # Until the first winning state, these queues and their tested prefixes
            # are independent of the stopping time. Test that directly as well.
            b = control.search(q)[0]
            expected = (
                answer.path
                if (
                    answer.expanded <= control.budget.expansions
                    and answer.tested <= control.budget.tests
                )
                else ()
            )
            if b.path != expected:
                raise ValueError("not a common prefix")
        table.append([answer.public(), int(strict)])
    write(folder / "answers.json.gz", table)
    info = dict(
        system=n,
        base=g.info["sha"],
        plan=key(plan),
        counts=solver.stats,
        cpu=process_time() - cpu,
        seconds=perf_counter() - tic,
    )
    seal(folder, info, ["answers.json.gz"])
    return n, solver.stats["solved"], round(info["seconds"], 1)


def bounds(archive, caps):
    return [
        [
            int(bool(row[0][0]) and row[0][1] <= b["expansions"] and row[0][2] <= b["tests"])
            for row in archive
        ]
        for b in caps
    ]


def evaluate(folder, obs, score, lock, n):
    root = folder / n
    plan = read(folder / "plan.json")
    require(obs, n)
    require(score, n)
    original = read(obs / n / "table.json.gz")
    report = read(score / n / "evidence.json.gz")
    data = read(root / "answers.json.gz")
    solved = bounds(data, plan["caps"])
    for old, (res, _), won in zip(original, data, solved[0], strict=True):
        if old[0][0] != (res[0] if won else []):
            raise ValueError("not the same foreground baseline")
    return solved, data, report


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path, help="public")
    p.add_argument("observed", type=Path)
    p.add_argument("evaluation", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--steps", type=int, nargs="+", default=[9, 10, 11, 12, 18, 36, 72])
    a = p.parse_args()
    load_lock(a.lock)
    ref = read(a.observed / "plan.json")
    if checksum(a.lock / "lock.json") != ref["lock"]:
        raise ValueError("lock mismatch")
    cfg = ref["experiment"]
    if cfg.get("committed"):
        raise ValueError("a committed terminal pass depends on the cap. Use independent runs or stress.")
    b = cfg["budget"]
    if a.steps[0] != b["expansions"] or sorted(set(a.steps)) != a.steps:
        raise ValueError("first budget must agree")
    caps = [{**b, "expansions": x, "tests": round(x * b["tests"] / a.steps[0])} for x in a.steps]
    plan = dict(
        origins=origins(a), lock=ref["lock"], experiment=cfg, caps=caps, questions=ref["questions"]
    )
    declare(a.out, plan)
    paths = [*bases(a), a.out, a.lock / "core"]
    for n in a.systems:
        paths.extend([a.lock / "banks" / (n + ".json.gz"), a.source / n / "questions.json.gz"])
    parallel(deeper, [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)], paths, a.workers)
    finish(a.out, a.systems)
    from .diagnostics import Event, classify

    totals = {}
    systems = {}
    for n in a.systems:
        g = load_base(a.root, n)
        qs = questions(a.source, n)
        solved, data, report = evaluate(a.out, a.observed, a.evaluation, a.lock, n)
        systems[n] = {}
        for k, success in zip(a.steps, solved, strict=True):
            result = Counter(
                won=sum(success),
                strict=sum(
                    bool(win and ans[1] and mark[0] is None)
                    for win, ans, mark in zip(success, data, report["flags"], strict=True)
                ),
            )
            for name, bank in report["by_rule"].items():
                for j, samples in bank.items():
                    uses = [
                        Event(*report["uses"][str(i)][j]) for i in samples["cases"] if not success[i]
                    ]
                    result[name + "_uses"] += len(uses)
                    if len(uses) >= 2:
                        grades = classify(g, qs, uses, cfg["split"])
                        result[name + "_rules"] += int("independent" in grades)
                        result[name + "_strong"] += int("strong" in grades)
                        result[name + "_detour"] += int("detour" in grades)
            totals.setdefault(str(k), Counter()).update(result)
            systems[n][str(k)] = result
    write(a.out / "deeper.json", dict(total=totals, systems=systems))
    for k, v in totals.items():
        print(
            k,
            *[
                v[x]
                for x in (
                    "won",
                    "strict",
                    "distinct_uses",
                    "distinct_rules",
                    "novel_rules",
                    "obstacle_rules",
                )
            ],
        )
