"""Re-evaluate both layers using an independently implemented completion action."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import process_time, perf_counter

from evolution.ledger import checksum, key, read, stop
from evolution.search import Answer
from .adjudicate import verified_controls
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
from .ladder import Levels
from .lock import load_lock
from .policy import load
from .reserve import record
from .reserve_physical import alternative
from .transfer import library, predecessor_paths


def compare(engine, qs, masks, cfg, data, n):
    answers = data["answers"]
    records = data["interventions"]
    counts = Counter()
    verdicts = []
    for i, q in enumerate(qs):
        if i % 64 == 0:
            stop()
        tests = records.get(str(i))
        sample = int(key((cfg["seed"], "physical-layers", n, i)), 16) % 24 == 0
        if not sample and tests is None:
            continue
        raw = record(engine.live, q, engine.lower)
        before = alternative(engine.start, raw, engine.start.index.full)
        passed = (before, *raw[1:])

        def match(ans, expected, category):
            if ans != Answer.read(expected):
                raise ValueError(f"different layered answer at {i}: {category}")
            counts[category] += 1
            verdicts.append((i, category, ans.public()))

        for name, mask in masks.items():
            after = mask >> engine.cut
            variant = cfg["variants"].get(name, {})
            if name == "prior":
                ans = raw[0]
            elif name == "incumbent":
                ans = before
            elif variant.get("reverse"):
                current = alternative(engine.next, raw, after)
                ans = alternative(engine.start, (current, *raw[1:]), engine.start.index.full)
            else:
                ans = alternative(engine.next, passed if variant.get("installed") else raw, after)
            match(ans, answers[name][i], "main")
        if tests is None:
            continue
        controls = verified_controls(cfg, masks, answers, i, engine.offset, tests)
        for (mask, style), item in controls.items():
            if style == "once":
                ans = alternative(engine.next, passed, mask >> engine.cut)
            else:
                engine.settings(
                    {
                        **cfg,
                        "budget": cfg["stress"],
                        "guide": "none" if style == "symbolic" else cfg["guide"],
                    }
                )
                full = record(engine.live, q, engine.lower)
                ans = alternative(engine.start, full, engine.start.index.full)
                engine.settings(cfg)
            match(ans, item, style)
    return counts, key(verdicts)


def worker(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    if (
        require(a.observed, n)["base"] != g.info["sha"]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("wrong problems")
    cfg = plan["config"]
    qs = questions(a.source, n)[: plan["limit"]]
    old, peers, masks, ids, cut = library(a.lock, n, cfg)
    if key([masks, ids, cut]) != plan["mapping"][n]:
        raise ValueError("missing library")
    engine = Levels(g, load(a.lock / "core"), old, peers, cut, cfg)
    ledger = read(a.observed / n / "ledger.json.gz")
    counts, digest = compare(engine, qs, masks, cfg, ledger, n)
    seal(
        a.out / n,
        dict(
            system=n,
            plan=key(plan),
            base=g.info["sha"],
            counts=counts,
            answers=digest,
            cpu=process_time() - cpu,
            seconds=perf_counter() - tic,
        ),
        [],
    )
    return n, counts, round(perf_counter() - tic, 2)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path)
    p.add_argument("observed", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/children")
    a = p.parse_args()
    load_lock(a.lock)
    plan = read(a.observed / "plan.json")
    if plan["lock"] != checksum(a.lock / "lock.json") or not plan["config"].get("succession"):
        raise ValueError("not the same layered study")
    plan["observed"] = checksum(a.observed / "complete.json")
    a.source = a.source / "public"
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        worker,
        jobs,
        [*bases(a), a.lock, a.out, a.source, a.observed, *predecessor_paths(a.lock, plan["config"])],
        a.workers,
    )
    finish(a.out, a.systems)
    print(sum((Counter(require(a.out, n)["counts"]) for n in a.systems), Counter()))
