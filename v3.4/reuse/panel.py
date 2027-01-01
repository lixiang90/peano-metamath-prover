"""Prospectively test a sealed library. Workers never receive witness files.

Record only the union of possible completion actions in frozen conditions.
In this search family a failed completion cannot create another state. Thus
masks and removals can be evaluated exactly. Check against physical sublibraries
and their real CPU cost separately.
"""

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
    seal,
)
from .generate import validate
from .lock import load_lock
from .policy import load
from .scan import encode
from .tail import Engine, bitset, select


def load_shelves(root, n, names):
    book = read(root / "banks" / (n + ".json.gz"))
    old = [Derivation.read(d) for d in book["prior"]]
    choices = read(root / "admit" / (n + ".json"))
    indices = sorted({j for arm in names for j in choices[arm]})
    entries = [Derivation.read(book["bank"][i]["derivation"]) for i in indices]
    mapping = {k: i for i, k in enumerate(indices)}
    ids = {arm: [mapping[j] for j in choices[arm]] for arm in names}
    return old, entries, ids, indices


def masked_results(base, trials, masks, budget):
    for name, mask in masks.items():
        answer, idx = select(base, trials, mask, budget)
        if idx is not None:
            if answer.expanded != base.expanded or answer.tested > budget.tests or base.path:
                raise ValueError("budget drift")
            single, j = select(base, trials, 1 << idx, budget)
            if single.path != answer.path or j != idx or single.tested > answer.tested:
                raise ValueError("standalone replay disagrees")
            withdraw, _ = select(base, trials, mask ^ (1 << idx), budget)
        else:
            single = withdraw = None
        yield name, answer, idx, single, withdraw


def measure(job):
    a, n, plan = job
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    cfg = plan["experiment"]
    g = load_base(a.root, n)
    if g.info["sha"] != plan["origins"][n]:
        raise ValueError("changed theory")
    net = load(a.lock / "core")
    old, extras, choices, ids = load_shelves(a.lock, n, cfg["arms"])
    if key([ids, choices]) != plan["indices"][n]:
        raise ValueError("different choices")
    masks = {arm: bitset(row) for arm, row in choices.items()}
    if any(v.bit_count() != cfg["quota"] for v in masks.values()):
        raise ValueError("admission cap")
    if checksum(a.source / "public" / n / "questions.json.gz") != plan["questions"][n]:
        raise ValueError("questions changed")
    qs = questions(a.source / "public", n)
    solver = Engine(g, net, old, extras, cfg)
    table = []
    stats = Counter()
    online = 0
    score = {k: Counter() for k in choices}
    for i, q in enumerate(qs):
        if i % 128 == 0:
            stop(a.out)
        g.validate(q)
        t = process_time()
        base, problem, holes = solver.search(q)
        tape = solver.scan(base, problem, holes, solver.index.full, exhaustive=True)
        online += process_time() - t
        passed = solver.checked(q, base.path)
        flags = {k for k, tr in enumerate(tape) if tr.path and solver.checked(q, tr.path)}
        table.append(encode((base, passed, None, tape, flags)))
        stats.update(
            questions=1,
            base=int(bool(base.path)),
            checked=int(bool(base.path)) + sum(bool(t.path) for t in tape),
        )
        for k, answer, idx, only, removed in masked_results(base, tape, masks, solver.budget):
            if idx is not None and solver.offset + idx not in answer.path:
                raise ValueError("invented reference")
            score[k].update(
                won=int(bool(answer.path)),
                gained=int(idx is not None),
                tests=answer.tested,
                withdrawal=int(removed is not None and not removed.path),
            )
    write(folder / "table.json.gz", table)
    note = dict(
        system=n,
        base=g.info["sha"],
        plan=key(plan),
        scores=score,
        counts=stats,
        stats=solver.stats,
        scoring=solver.controller.stats,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
        all_arms_cpu=online,
        entries=len(ids),
        old=len(old),
    )
    seal(folder, note, ["table.json.gz"])
    return n, len(qs), stats["base"], stats["checked"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--experiment", type=Path)
    p.add_argument("--generation", type=Path)
    a = p.parse_args()
    ref = load_lock(a.lock)
    exp = ref["experiment"] if a.experiment is None else read(a.experiment)
    protocol = ref["generation"] if a.generation is None else read(a.generation)
    if protocol != read(a.source / "plan.json")["config"] or exp["source"] != protocol["stage"]:
        raise ValueError("unexpected question source")
    files = [*bases(a), a.lock / "core", a.out]
    indices = {}
    questions_by_system = {}
    for n in a.systems:
        if validate(a.source, n, False)["base"] != ref["systems"][n]["base"]:
            raise ValueError("different theory")
        _, _, mapping, ids = load_shelves(a.lock, n, exp["arms"])
        indices[n] = key([ids, mapping])
        q = a.source / "public" / n / "questions.json.gz"
        questions_by_system[n] = checksum(q)
        files.extend([a.lock / "banks" / (n + ".json.gz"), a.lock / "admit" / (n + ".json"), q])
    plan = dict(
        origins=origins(a),
        experiment=exp,
        generation=protocol,
        lock=checksum(a.lock / "lock.json"),
        indices=indices,
        questions=questions_by_system,
    )
    declare(a.out, plan)
    parallel(measure, [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)], files, a.workers)
    if checksum(a.lock / "lock.json") != plan["lock"] or load_lock(a.lock) != ref:
        raise ValueError("lock changed during measurement")
    finish(a.out, a.systems)
