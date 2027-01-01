"""Probe all visited non-root states on a fresh stream, without looking at witnesses.

A match on an interior hole is only a suggestion. Restart the whole problem
with that single rule to measure the effect, including competition for the beam.
Search pressure tests are only run on confirmed strict improvements.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from time import process_time, perf_counter

from evolution.control import Guidance
from evolution.known import Inventory
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.match import bits
from evolution.proof import Derivation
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
    require,
    seal,
)
from .constraints import Shared
from .diagnostics import ancestor_repeat
from .generate import validate
from .interior import Live, Working, advance
from .joint import outside
from .obstacles import run_queue
from .policy import load
from .tail import Index, flatten


def sample_bits(mask, count, rng):
    """Draw a uniform subset without replacement. Do not shuffle small groups."""
    if mask.bit_count() <= count:
        return bits(mask)
    return rng.sample(list(bits(mask)), count)


def discover(solver, index, share, q, cfg, rng):
    p = Working(solver, q, 0)
    guide = (
        Guidance(solver.controller, q, solver.decisions, solver.guide)
        if solver.guide != "none"
        else None
    )
    turns = []
    base = run_queue(p, guide, turns.append)
    if base.path:
        return base, {}, Counter()
    allowed, slots = index.prepare(p.rigid, index.full)
    facts = share.visible(p.rigid)
    signals = defaultdict(Counter)
    counts = Counter()
    for turn in turns:
        if not turn.address or len(turn.address) >= p.budget.height or not allowed:
            continue
        raw = index.heads.mask(turn.term, turn.state.types, q.sorts) & allowed
        if not raw:
            continue
        group = share.allow(turn.term, facts, raw)
        counts.update(raw=raw.bit_count(), filtered=group.bit_count(), potential=int(bool(group)))
        for j in sample_bits(group, cfg["draw"], rng):
            record = signals[j]
            if record["open"] or record["final"]:
                continue
            outcome = advance(index, j, solver.offset, turn, p, slots, cfg["cap"], False)
            record.update(
                seen=1,
                cost=outcome.steps,
                open=int(outcome.edge is not None),
                final=int(bool(outcome.final)),
                depth=len(turn.address),
                other=int(len(turn.state.pending) > 1),
            )
            counts.update(
                matches=1,
                trials=outcome.steps,
                open=int(outcome.edge is not None),
                final=int(bool(outcome.final)),
            )
    return base, signals, counts


def worker(job):
    a, n, plan = job
    cfg = plan["config"]
    folder = a.out / n
    g = load_base(a.root, n)
    tic, cpu = perf_counter(), process_time()
    book = require(a.catalog, n)
    if (
        book["base"] != g.info["sha"]
        or checksum(a.catalog / "complete.json") != plan["book"]
        or checksum(a.model / "model.json") != plan["model"]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("different sources")
    old = [Derivation.read(d) for d in read(a.catalog / n / "baseline.json.gz")]
    options = [Derivation.read(d) for d in read(a.catalog / n / "library.json.gz")]
    model = load(a.model)
    prior = Live(g, model, old, [], cfg)
    long = Live(g, model, old, [], {**cfg, "budget": cfg["stress"]})
    active = Live(g, model, old, options, cfg)
    library = active.library
    index = Index(g, options)
    shared = Shared(options)
    inv = Inventory(g, [d.q for d in library])
    qs = questions(a.source, n)[: a.limit]
    logs = []
    proofset = {}
    stats = Counter()
    for i, q in enumerate(qs):
        if not i % 24:
            stop(a.out)
        contact = inv.prior(q)
        if contact is not None:
            logs.append([contact, None, {}, [], []])
            stats["direct"] += 1
            continue
        rng = Random(seed_of("match", cfg["seed"], n, q.tag()))
        base, observed, counter = discover(prior, index, shared, q, cfg, rng)
        stats.update(counter)
        stats.update(eligible=1, base=int(bool(base.path)), expanded=base.expanded, tested=base.tested)

        def check(solver, answer):
            if not answer.path:
                return None
            strict = solver.checked(q, answer.path)
            flat = flatten(g, solver.library, q, answer.path)
            idx = proofset.setdefault((i, flat.path), len(proofset))
            return [idx, strict, ancestor_repeat(g, flat)]

        main = check(prior, base)
        support = {
            str(j): [r[k] for k in ("seen", "cost", "open", "final", "depth", "other")]
            for j, r in observed.items()
        }
        suggested = [j for j, row in observed.items() if row["open"] or row["final"]]
        if len(suggested) > cfg["try_rules"]:
            if cfg.get("prefer_complete"):
                solved = [j for j in suggested if observed[j]["final"]]
                live = [j for j in suggested if not observed[j]["final"]]
                keep = min(len(solved), cfg["try_rules"])
                suggested = rng.sample(solved, keep) + rng.sample(live, cfg["try_rules"] - keep)
            else:
                suggested = rng.sample(suggested, cfg["try_rules"])
        outcomes = []
        stricts = []
        for j in sorted(suggested):
            ans = active.solve(q, 1 << j)
            verdict = check(active, ans)
            present = (
                bool(ans.path)
                and active.offset + j in ans.path
                and outside(g, library, ans.path, [active.offset + j]) is not None
            )
            useful = bool(present and verdict[1])
            if useful:
                stricts.append(j)
            stats.update(
                restarts=1,
                restart_states=ans.expanded,
                restart_tests=ans.tested,
                solved=int(bool(ans.path)),
                uses=int(present),
                strict=int(useful),
                simple=int(useful and not verdict[2]),
            )
            outcomes.append([j, ans.public(), verdict, present])
        deep = []
        if stricts:
            for guide in (cfg["guide"], "none"):
                long.guide = guide
                ans = long.solve(q, 0)
                verdict = check(long, ans)
                deep.append([ans.public(), verdict])
                stats.update(pressure=1, extra_states=ans.expanded, extra_tests=ans.tested)
            stats.update(lift=1, hard=int(not any(x[0][0] for x in deep)))
        logs.append([None, [base.public(), main], support, outcomes, deep])
    write(folder / "logs.json.gz", logs)
    write(folder / "proofs.json.gz", [Derivation(qs[j], path).public() for j, path in proofset])
    info = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
        counts=stats,
        targets=len(qs),
        proofs=len(proofset),
    )
    seal(folder, info, ["logs.json.gz", "proofs.json.gz"])
    return (
        n,
        len(qs),
        stats["matches"],
        stats["restarts"],
        stats["lift"],
        stats["hard"],
        round(info["seconds"], 1),
    )


def main():
    p = cli(ArgumentParser(description=__doc__))
    for name in ("source", "catalog", "model"):
        p.add_argument(name, type=Path)
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    cfg = read(a.config)
    if cfg["source"] != read(a.source / "plan.json")["config"]["stage"]:
        raise ValueError("wrong questions")
    plan = dict(
        config=cfg,
        origins=origins(a),
        model=checksum(a.model / "model.json"),
        questions={n: validate(a.source, n, False)["questions.json.gz"] for n in a.systems},
        limit=a.limit,
        book=checksum(a.catalog / "complete.json"),
    )
    a.source = a.source / "public"
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(worker, jobs, [*bases(a), a.out, a.model, a.source, a.catalog], a.workers)
    finish(a.out, a.systems)
    print(sum((Counter(require(a.out, n)["counts"]) for n in a.systems), Counter()))
