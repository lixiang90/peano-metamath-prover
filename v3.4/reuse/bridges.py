"""Generate new proof programs by continuing individual holes of failed public searches.

Use exactly the same typed variables, assignments, assumptions and disjointness
obligations at the frontier. Unresolved local variables are existential. There
is no access to the original proof, the validation targets or any outcome data.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.board import Problem
from evolution.control import Guidance
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.terms import leaves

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
    seal,
)
from .generate import validate
from .lock import load_lock
from .obstacles import run_queue
from .panel import load_shelves
from .policy import load
from .tail import Engine, flatten, select


def continue_at(engine, q, turn, allowed=None):
    if not turn.address or len(turn.state.pending) != 1:
        raise ValueError("expected a proper open subproblem")
    problem = Problem(engine.controller.solver, q, allowed, engine.budget)
    problem.start = turn.state
    guide = (
        Guidance(engine.controller, q, engine.decisions, engine.guide)
        if engine.guide != "none"
        else None
    )
    # The measured budget refers to additional work, not the shared prefix.
    return run_queue(problem, guide)


def extract(turn, path):
    before = tuple(k for a, k in sorted(turn.state.steps) if a < turn.address)
    after = tuple(k for a, k in sorted(turn.state.steps) if a > turn.address)
    end = len(path) - len(after)
    if end <= len(before) or path[: len(before)] != before or path[end:] != after:
        raise ValueError("continued another proof")
    return path[len(before) : end]


def history(g, model, old, new, cfg):
    short = Engine(g, model, old, new, cfg)
    deeper = Engine(g, model, old + new, [], {**cfg, "budget": cfg["continuation"]})
    return short, deeper


def develop(g, q, short, deeper, cfg, rng, stats):
    base, p, holes = short.search(q)
    tape = short.scan(base, p, holes, short.index.full)
    best, index = select(base, tape, short.index.full, short.budget)
    stats.update(
        questions=1,
        base=int(bool(base.path)),
        added=int(index is not None),
        short_states=best.expanded,
        short_tests=best.tested,
    )
    if best.path:
        short.checked(q, best.path)
    case = dict(short=best.public(), pivots=[])
    if base.path or not holes:
        return case
    order = rng.sample(range(len(holes)), min(len(holes), cfg["choices"]))
    for rank in order:
        turn = holes[rank]
        # The bare foreground never uses a new entry. Its proof state is valid
        # in both the original book and the extended one, with identical IDs.
        if any(i >= short.offset for _, i in turn.state.steps):
            raise ValueError("leaked continuation")
        flexible = any(i >= 0 for i in leaves(turn.term))
        answer = continue_at(deeper, q, turn)
        hit = bool(answer.path)
        stats.update(
            tried=1,
            pivot_states=answer.expanded,
            pivot_tests=answer.tested,
            solved=int(hit),
            flexible=int(flexible),
            flexible_solved=int(hit and flexible),
        )
        entry = dict(rank=rank, address=turn.address, flexible=flexible, response=answer.public())
        case["pivots"].append(entry)
        if not hit:
            continue
        strict = deeper.checked(q, answer.path)
        segment = extract(turn, answer.path)
        local = flatten(g, deeper.library, q, segment)
        entry["body"] = local.path
        entry["strict"] = strict
        stats.update(
            strict=int(strict), newly_proved=int(not best.path), length=sum(i >= 0 for i in local.path)
        )
        used = sorted({i - short.offset for i in segment if i >= short.offset})
        if used:
            # Explicitly test whether the income of this branch required the
            # first generation shelf. This is an intervention, not a proof claim.
            without = continue_at(deeper, q, turn, (1 << len(short.prior)) - 1)
            if without.path:
                deeper.checked(q, without.path)
                if any(i >= short.offset for i in without.path):
                    raise ValueError("unlicensed old book")
            entry.update(used=used, without=without.public())
            stats.update(
                ancestry=1,
                enabled=int(not without.path),
                withdrawn_states=without.expanded,
                withdrawn_tests=without.tested,
            )
    return case


def mine(job):
    a, n, plan = job
    cfg = plan["config"]
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    if (
        g.info["sha"] != plan["origins"][n]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("unexpected input")
    qs = questions(a.source, n)
    old, new, _, indices = load_shelves(a.lock, n, [cfg["background"]])
    short, deeper = history(g, load(a.lock / "core"), old, new, cfg)
    stats = Counter()
    rows = []
    for j, q in enumerate(qs[: a.limit]):
        if not j % 32:
            stop(a.out)
        rng = Random(seed_of("continuation", cfg["seed"], n, j))
        rows.append(develop(g, q, short, deeper, cfg, rng, stats))
    write(folder / "history.json.gz", rows)
    seal(
        folder,
        dict(
            system=n,
            base=g.info["sha"],
            plan=key(plan),
            counts=stats,
            indices=indices,
            seconds=perf_counter() - tic,
            cpu=process_time() - cpu,
        ),
        ["history.json.gz"],
    )
    return n, stats["tried"], stats["solved"], stats["enabled"], round(perf_counter() - tic, 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("corpus", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    a.source = a.corpus / "public"
    ref = load_lock(a.lock)
    cfg = read(a.config)
    if read(a.corpus / "plan.json")["config"]["stage"] != cfg["parent"]:
        raise ValueError("wrong discovery source")
    if any(ref["systems"][n]["base"] != validate(a.corpus, n, False)["base"] for n in a.systems):
        raise ValueError("wrong theory")
    plan = dict(
        config=cfg,
        lock=checksum(a.lock / "lock.json"),
        origins=origins(a),
        limit=a.limit,
        questions={n: checksum(a.source / n / "questions.json.gz") for n in a.systems},
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    paths = [
        *bases(a),
        a.out,
        a.lock / "banks",
        a.lock / "admit",
        a.lock / "core",
        *(a.source / n / "questions.json.gz" for n in a.systems),
    ]
    parallel(mine, jobs, paths, a.workers)
    finish(a.out, a.systems)
    print(sum((Counter(read(a.out / n / "receipt.json")["counts"]) for n in a.systems), Counter()))
