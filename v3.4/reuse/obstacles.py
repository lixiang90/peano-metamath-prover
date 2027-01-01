"""Blind search logs as a source of conjectures. No construction witnesses."""

from argparse import ArgumentParser
from collections import Counter
from heapq import heappop, heappush
from pathlib import Path
from time import perf_counter, process_time

from evolution.access import Access
from evolution.board import Problem, representatives
from evolution.control import Controller, Guidance
from evolution.features import Space
from evolution.harness import Decisions
from evolution.ledger import checksum, key, read, stop, write
from evolution.match import Table
from evolution.proof import Derivation, replay
from evolution.search import Answer, Budget
from evolution.terms import leaves, normalize, replace, size

from .common import (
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
    surface,
)
from .generate import validate
from .policy import load


def run_queue(problem, guide, observer=None):
    """Same priority queue and tie-breaking as Board, exposing *only* popped states."""
    exact = problem.facts.get(problem.rigid.goal)
    if exact is not None:
        return Answer((exact,), 0, 0, "assumption")
    b = problem.budget
    heap = [(0.0, 0, 0.0, problem.start)]
    seen = {problem.start.key()}
    seq = used = expanded = 0
    while heap and expanded < b.expansions and used < b.tests:
        _, _, debt, state = heappop(heap)
        expanded += 1
        turn = problem.expand(state, b.tests - used, seen)
        used += turn.tested
        if observer is not None:
            observer(turn)
        if turn.finish:
            return Answer(turn.finish, expanded, used, "solved")
        if not turn.moves or expanded == b.expansions or used == b.tests:
            continue
        moves = representatives(turn)
        adjustments = guide(problem, turn, moves) if guide is not None and len(moves) > 1 else {}
        ordered = sorted(
            ((m.rank - adjustments.get(m.idx, 0.0), m.idx, m) for m in moves),
            key=lambda x: (x[0], x[1]),
        )
        for position, (h, _, m) in enumerate(ordered[: b.width]):
            seen.add(m.sig)
            seq += 1
            extra = 0 if not position else 0.85 + 0.2 * position + 0.35 * min(6, h - ordered[0][0])
            effort = debt + extra + 0.11
            heappush(heap, (effort + 0.26 * max(h, 0.0), seq, effort, m.node))
    return Answer((), expanded, used, "limit" if heap or used >= b.tests else "exhausted")


def request(q, turn):
    """Turn the subgoal into a fresh claim, preserving the public parameters and DVs.

    A flexible parameter here will be universally quantified on reproof. The new
    statement need not be true. Dropping unobserved local variables cannot prove it.
    """
    q.as_goal()
    sorts = q.sorts + turn.state.types
    ids = {-1 - i: i for i in range(len(q.sorts))}
    ids.update({i: i + len(q.sorts) for i in range(len(turn.state.types))})
    goal = replace(turn.term, ids)
    dv = (*q.dv, *((ids[x], ids[y]) for x, y in turn.state.dv))
    return normalize(goal, q.premises, sorts, dv)[0]


def mine(job):
    a, n, plan = job
    tic = perf_counter()
    cpu = process_time()
    g = load_base(a.root, n)
    model = load(a.model)
    cfg = plan["config"]
    folder = a.out / n
    info = validate(a.source, n, hidden=False)
    if info["base"] != g.info["sha"] or info["questions.json.gz"] != plan["questions"][n]:
        raise ValueError("changed public graph")
    if checksum(a.model / "model.json") != plan["model"]:
        raise ValueError("changed core")
    qs = questions(a.source / "public", n)
    controller = Controller(Space(g), model, [])
    controller.pointwise = True
    controller.solver.access = Access("smaller")
    table = Table(g)
    budget = Budget(**cfg["budget"])
    settings = Decisions(**cfg["decisions"])
    rows = []
    stats = Counter()
    demands = {}
    for k, q in enumerate(qs):
        if k % 128 == 0:
            stop(a.out)
        trace = []
        guide = Guidance(controller, q, settings, cfg["guide"])
        result = run_queue(Problem(controller.solver, q, None, budget), guide, trace.append)
        if k < 10:
            if result != controller.solver.solve(q, budget, guide=guide):
                raise ValueError("queue instrumentation changed the baseline")
        stats.update(
            queries=1, solved=int(bool(result.path)), expanded=result.expanded, tested=result.tested
        )
        if result.path:
            replay(g, g.blueprints, Derivation(q, result.path))
        row = []
        if not result.path:
            touched = set()
            for pos, turn in enumerate(trace):
                if not turn.address or size(turn.term) > cfg["max_size"]:
                    continue
                local = request(q, turn)
                if (
                    local in touched
                    or local.goal in local.premises
                    or local.tag() == q.tag()
                    or table.direct(local) is not None
                ):
                    continue
                g.validate(local)
                touched.add(local)
                idx = demands.setdefault(local, len(demands))
                row.append(
                    [
                        idx,
                        pos,
                        len(turn.address),
                        len(turn.state.pending),
                        len(turn.moves),
                        sum(x >= 0 for x in leaves(turn.term)),
                    ]
                )
            stats.update(impasses=len(row), with_impasse=int(bool(row)))
        rows.append([result.public(), row])
    stats.update(demands=len(demands))
    write(folder / "ledger.json.gz", rows)
    write(folder / "requests.json.gz", [q.public() for q in demands])
    write(folder / "surface.json.gz", sorted({surface(g, q) for q in demands}))
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=stats,
        scoring=controller.stats,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["ledger.json.gz", "requests.json.gz", "surface.json.gz"])
    return n, stats["solved"], stats["demands"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("source", type=Path)
    p.add_argument("model", type=Path)
    a = p.parse_args()
    cfg = read(a.config)
    if read(a.source / "plan.json")["config"]["stage"] not in cfg["sources"]:
        raise ValueError("wrong demand split")
    files = [a.source / "plan.json", a.model / "model.json", a.model / "weights.npz"]
    hashes = {}
    for n in a.systems:
        hashes[n] = validate(a.source, n, hidden=False)["questions.json.gz"]
        files.append(a.source / "public" / n)
    plan = dict(
        questions=hashes,
        config=cfg,
        origins=origins(a),
        model=checksum(a.model / "model.json"),
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(mine, jobs, [*bases(a), *files, a.out], a.workers)
    finish(a.out, a.systems)
