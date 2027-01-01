"""Blindly attempt obstacle-inspired conjectures, then abstract successful traces."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from evolution.control import Controller, Guidance
from evolution.features import Space
from evolution.harness import Decisions
from evolution.ledger import checksum, key, read, stop, write
from evolution.match import Table, subsumes
from evolution.proof import Derivation, replay
from evolution.search import Budget
from evolution.synthesis import action_count
from evolution.terms import Clause, alpha_shape

from .common import (
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    raw,
    require,
    seal,
    surface,
)
from .cuts import abstract
from .policy import load


def principal(g, clauses, original, table):
    replay(g, g.blueprints, original)
    d = abstract(g, clauses, original.path, 5, 120)
    if d is None or table.direct(d.q):
        return None
    replay(g, g.blueprints, d)
    if subsumes(d.q, original.q, g.outputs) is None:
        raise ValueError("lifted proof no longer derives the input")
    if any(-1 - i not in d.path for i in range(len(d.q.premises))):
        raise ValueError("unread premise")
    return d


def prove(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    cfg = plan["config"]
    g = load_base(a.root, n)
    if (
        require(a.source, n)["base"] != g.info["sha"]
        or checksum(a.source / "complete.json") != plan["source"]
    ):
        raise ValueError("mixed conjectures")
    if checksum(a.model / "model.json") != plan["model"]:
        raise ValueError("different model")
    controller = Controller(Space(g), load(a.model), [])
    controller.pointwise = True
    clauses = raw(g)
    table = Table(g)
    proposals = read(a.source / n / "conjectures.json.gz")
    entries = {}
    budget = Budget(**cfg["budget"])
    settings = Decisions(**cfg["decisions"])
    stats = Counter()
    rows = []
    for i, v in enumerate(proposals):
        if not i % 48:
            stop(a.out)
        q = Clause.read(v["q"])
        g.validate(q)
        if table.direct(q) is not None or q.goal in q.premises:
            raise ValueError("single-step conjecture")
        ans = controller.solver.solve(q, budget, guide=Guidance(controller, q, settings, cfg["guide"]))
        stats.update(proposed=1, expanded=ans.expanded, tested=ans.tested)
        stats[v["channel"] + "_tried"] += 1
        result = None
        if ans.path:
            stats[v["channel"] + "_solved"] += 1
            stats.update(solved=1, strict=int(all(-1 - j in ans.path for j in range(len(q.premises)))))
            d = principal(g, clauses, Derivation(q, ans.path), table)
            if d is not None:
                tag = d.q.tag()
                result = tag
                current = entries.setdefault(
                    tag,
                    dict(
                        derivation=d.public(),
                        tag=tag,
                        shape=alpha_shape(d.q, g.outputs),
                        channels=[],
                        first=i,
                        parents=[],
                        claims=0,
                    ),
                )
                if v["channel"] not in current["channels"]:
                    current["channels"].append(v["channel"])
                current["parents"] = sorted(set(current["parents"]) | set(v["parents"]))
                current["claims"] += 1
                if action_count(d.path) < action_count(current["derivation"][1]):
                    current["derivation"] = d.public()
                stats.update(principal=1, changed=int(q.tag() != tag))
        rows.append([ans.public(), result])
    cat = list(entries.values())
    stats.update(
        rules=len(cat),
        shared=sum(len(r["parents"]) > 1 for r in cat),
        intersections=sum("intersection" in r["channels"] for r in cat),
    )
    write(folder / "answers.json.gz", rows)
    write(folder / "catalog.json.gz", cat)
    write(
        folder / "surface.json.gz", sorted({surface(g, Derivation.read(v["derivation"]).q) for v in cat})
    )
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        counts=stats,
        scoring=controller.stats,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["answers.json.gz", "catalog.json.gz", "surface.json.gz"])
    return n, stats["solved"], stats["rules"], stats["intersections"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("source", type=Path)
    p.add_argument("model", type=Path)
    a = p.parse_args()
    plan = dict(
        config=read(a.config),
        origins=origins(a),
        source=checksum(a.source / "complete.json"),
        model=checksum(a.model / "model.json"),
    )
    declare(a.out, plan)
    parallel(
        prove,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [*bases(a), a.source, a.model, a.out],
        a.workers,
    )
    finish(a.out, a.systems)
