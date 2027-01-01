"""Serial physical-library benchmark on a label-independent hash sample.

All solvers are warm, never share a queue and run in randomized block order.
Verification, loading and certificate work are outside the online interval.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter, process_time

from evolution.ledger import checksum, key, read, stop, write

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
from .policy import load
from .tail import Engine


def run(job):
    a, n, plan = job
    g = load_base(a.root, n)
    if (
        g.info["sha"] != plan["origins"][n]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("mixed inputs")
    net = load(a.lock / "core")
    cfg = plan["experiment"]
    if a.live:
        from .inside_dev import inventory
        from .interior import Live

        old, early, later, _ = inventory(g, a.lock, n, cfg["book"], plan["committed"])
        new = early + later
    else:
        old, new, _, _ = load_shelves(a.lock, n, ["distinct"])
    subjects = questions(a.source, n)
    ranking = sorted(range(len(subjects)), key=lambda i: key([a.seed, n, subjects[i].tag()]))
    if len(ranking) < a.count + a.warm:
        raise ValueError("sample too large")
    chosen = ranking[: a.count]
    warm = ranking[-a.warm :]
    engines = {}
    setup = {}
    variants = (
        (
            ("prior", 9, []),
            ("prior10", 10, []),
            ("prior12", 12, []),
            ("both", 9, new),
            ("first", 9, early),
        )
        if a.live
        else (
            ("old9", 9, []),
            ("old10", 10, []),
            ("old11", 11, []),
            ("old12", 12, []),
            ("distinct9", 9, new),
            ("refresh9", 9, old),
            ("both9", 9, old + new),
        )
    )
    for label, steps, extra in variants:
        t = perf_counter()
        b = {**cfg["budget"], "expansions": steps, "tests": round(steps * cfg["budget"]["tests"] / 9)}
        if a.live:
            settings = {**cfg, **cfg["variants"][label]}
            if b != settings["budget"]:
                raise ValueError("different physical budget")
            engines[label] = Live(g, net, old, extra, settings)
        else:
            engines[label] = Engine(g, net, old, extra, {**cfg, "budget": b})
        setup[label] = perf_counter() - t

    def online(label, ids):
        engine = engines[label]
        if a.live:
            return [engine.solve(subjects[j], engine.full) for j in ids]
        full = engine.index.full
        return [engine.solve(subjects[j], full)[0] for j in ids]

    for label in engines:
        online(label, warm)
    rng = Random(key([a.seed, n]))
    timings = []
    answers = {}
    for rep in range(a.repeats):
        records = {label: [None] * a.count for label in engines}
        chunks = list(range(0, a.count, a.block))
        rng.shuffle(chunks)
        for start in chunks:
            order = list(engines)
            rng.shuffle(order)
            ids = chosen[start : start + a.block]
            for label in order:
                stop(a.out)
                t, c = perf_counter(), process_time()
                out = online(label, ids)
                wall, cpu = perf_counter() - t, process_time() - c
                records[label][start : start + len(ids)] = out
                timings.append((rep, start, label, wall, cpu))
        if not rep:
            answers = records
        elif records != answers:
            raise ValueError("nondeterministic result")
    folder = a.out / n
    data = {}
    for label, responses in answers.items():
        data[label] = [
            [ans.public(), int(engines[label].checked(subjects[i], ans.path))]
            for i, ans in zip(chosen, responses, strict=True)
        ]
    write(folder / "sample.json.gz", dict(ids=chosen, answers=data, timing=timings))
    seal(folder, dict(system=n, base=g.info["sha"], plan=key(plan), setup=setup), ["sample.json.gz"])
    return n, round(sum(t[3] for t in timings), 2)


def summary(a):
    total = {}
    costs = {}
    per = {}
    for n in a.systems:
        require(a.out, n)
        require(a.score, n)
        sample = read(a.out / n / "sample.json.gz")
        detail = read(a.score / n / ("events.json.gz" if a.live else "evidence.json.gz"))
        per[n] = {}
        ids = sample["ids"]
        for label, answers in sample["answers"].items():
            count = Counter()
            metrics = costs.setdefault(label, [[0.0, 0.0] for _ in range(a.repeats)])
            slots = [[0.0, 0.0] for _ in range(a.repeats)]
            for rep, _, method, wall, cpu in sample["timing"]:
                if method == label:
                    for v in (slots, metrics):
                        v[rep][0] += wall
                        v[rep][1] += cpu
            for j, (ans, complete) in zip(ids, answers, strict=True):
                strict = bool(complete and detail["flags"][j][0] is None)
                if a.live:
                    idx = detail["arms"].index(label)
                    if bool(detail["strict"][j] & (1 << idx)) != strict:
                        raise ValueError("different active solver outcome")
                elif label in ("old9", "distinct9"):
                    idx = detail["arms"].index("base" if label == "old9" else "distinct")
                    if bool(detail["sheet"][j][1] & (1 << idx)) != strict or bool(
                        detail["sheet"][j][0] & (1 << idx)
                    ) != bool(ans[0]):
                        raise ValueError("unexpected physical result")
                count.update(
                    n=1,
                    eligible=int(detail["flags"][j][0] is None),
                    won=int(bool(ans[0])),
                    strict=int(strict),
                    expanded=ans[1],
                    tested=ans[2],
                )
            total.setdefault(label, Counter()).update(count)
            per[n][label] = dict(count, seconds=slots)
    for label, counts in total.items():
        for j, f in enumerate(("wall", "cpu")):
            counts[f] = median(v[j] for v in costs[label])
        print(
            label, counts["strict"], counts["tested"], round(counts["wall"], 2), round(counts["cpu"], 2)
        )
    write(a.out / "summary.json", dict(total=total, seconds=costs, systems=per))


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path, help="public questions")
    p.add_argument("score", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--live", action="store_true")
    p.add_argument("--count", type=int, default=512)
    p.add_argument("--warm", type=int, default=48)
    p.add_argument("--block", type=int, default=64)
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--seed", type=int, default=67312008)
    a = p.parse_args()
    if min(a.count, a.warm, a.repeats, a.block) < 1:
        raise ValueError("positive settings required")
    load_lock(a.lock)
    previous = read(a.score / "plan.json")
    if previous["lock"] != checksum(a.lock / "lock.json"):
        raise ValueError("different library")
    cfg = previous["config" if a.live else "experiment"]
    plan = dict(
        origins=origins(a),
        experiment=cfg,
        lock=checksum(a.lock / "lock.json"),
        count=a.count,
        warm=a.warm,
        repeats=a.repeats,
        seed=a.seed,
        block=a.block,
        questions={n: checksum(a.source / n / "questions.json.gz") for n in a.systems},
    )
    if a.live and any(previous["questions"][n] != q for n, q in plan["questions"].items()):
        raise ValueError("question mismatch")
    if a.live:
        plan.update(live=True, committed=previous["committed"])
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    paths = [a.out, *bases(a), a.lock / "core", a.lock / "banks", a.lock / "admit", a.source]
    parallel(run, jobs, paths, 1)
    finish(a.out, a.systems)
    summary(a)
