"""Run a sealed portfolio in the presence of interference, with full cost restarts.

All variants in each block get exactly the same public goals. There is no
access to solution data, source graph identities, features or prior answers.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.ledger import checksum, key, read, seed_of, stop, write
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
from .inside_dev import inventory
from .interior import Live
from .lock import load_lock
from .policy import load
from .tail import Engine


def options(cfg, start, size):
    full = (1 << size) - 1
    early = (1 << start) - 1
    masks = {"none": 0, "first": early, "second": full ^ early, "all": full}
    return {k: masks[v["use"]] for k, v in cfg["variants"].items()}


def members(path, offset):
    return sorted({x - offset for x in path if x >= offset})


def alternatives(ids, all_):
    mask = sum(1 << j for j in ids)
    for i in ids:
        yield f"d{i}", all_ ^ (1 << i)
        yield f"s{i}", 1 << i
    if len(ids) >= 2:
        yield "bundle", mask


def measure(job):
    a, n, plan = job
    folder = a.out / n
    cfg = plan["config"]
    g = load_base(a.root, n)
    tic = perf_counter()
    if (
        plan["origins"][n] != g.info["sha"]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("inputs changed")
    old, early, more, idx = inventory(g, a.lock, n, cfg["book"], plan["committed"])
    if len(early) != 64 or len(more) != 64:
        raise ValueError("unplanned shelf")
    net = load(a.lock / "core")
    library = early + more
    normal = Live(g, net, old, library, {**cfg, "mode": "finish"})
    delay = Engine(g, net, old + early, more, {**cfg, "committed": len(early)})
    targets = questions(a.source, n)[: a.limit]
    masks = options(cfg, len(early), len(library))
    methods = list(cfg["variants"])
    raw = {name: [] for name in masks}
    costs = []
    rng = Random(seed_of("joint", cfg["seed"], n))
    for j in range(0, len(targets), cfg["block"]):
        stop(a.out)
        block = targets[j : j + cfg["block"]]
        order = methods.copy()
        rng.shuffle(order)
        for method in order:
            settings = {**cfg, **cfg["variants"][method]}
            delayed = settings["mode"] == "late"
            mask = masks[method]
            if not delayed:
                normal.settings(settings)
            t, c = perf_counter(), process_time()
            if delayed:
                if mask != normal.full or settings["budget"] != cfg["budget"]:
                    raise ValueError("unexpected delayed variant")
                result = [delay.solve(q, delay.index.full)[0] for q in block]
            else:
                result = [normal.solve(q, mask) for q in block]
            costs.append((j, method, perf_counter() - t, process_time() - c))
            raw[method].extend(ans.public() for ans in result)
    # Counterfactual work is deliberately after the full run.
    start = process_time()
    interventions = {}
    control = {**cfg, **cfg["variants"]["both"]}
    count = Counter()
    normal.settings(control)
    for i, q in enumerate(targets):
        if not i % 128:
            stop(a.out)
        if raw["prior"][i][0] or not raw["both"][i][0]:
            continue
        ids = members(raw["both"][i][0], normal.offset)
        results = {}
        for label, mask in alternatives(ids, normal.full):
            ans = normal.solve(q, mask)
            results[label] = ans.public()
            count.update(restarts=1, restart_tests=ans.tested, restart_states=ans.expanded)
        if ids:
            normal.settings({**control, "budget": cfg["stress"]})
            for name, guide in (("long", cfg["guide"]), ("symbolic", "none")):
                normal.guide = guide
                ans = normal.solve(q, 0)
                results[name] = ans.public()
                count.update(deeper=1, deep_tests=ans.tested, deep_states=ans.expanded)
            normal.settings(control)
        interventions[str(i)] = results
        count.update(gained=1, using=int(bool(ids)), multiple=int(len(ids) > 1))
    count["counterfactual_cpu"] = process_time() - start
    file = "ledger.json.gz"
    write(folder / file, dict(answers=raw, alternatives=interventions, timing=costs))
    note = dict(
        system=n,
        base=g.info["sha"],
        plan=key(plan),
        entries=idx,
        offset=normal.offset,
        targets=len(targets),
        seconds=perf_counter() - tic,
        counts=count,
        usage=normal.stats,
    )
    seal(folder, note, [file])
    return n, len(targets), count["gained"], count["multiple"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("corpus", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/successor")
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    a.source = a.corpus / "public"
    cfg = read(a.config)
    ref = load_lock(a.lock)
    generation = read(a.corpus / "plan.json")["config"]
    if cfg["source"] != generation["stage"] or generation["batches"] != 2 * cfg["split"]:
        raise ValueError("wrong stream")
    if set(cfg["variants"]) & {"long"}:
        raise ValueError("reserved label")
    plan = dict(
        origins=origins(a),
        config=cfg,
        committed=ref["experiment"]["committed"],
        generation=generation,
        limit=a.limit,
        lock=checksum(a.lock / "lock.json"),
        questions={n: validate(a.corpus, n, False)["questions.json.gz"] for n in a.systems},
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    paths = [
        *bases(a),
        a.out,
        a.lock / "core",
        a.lock / "admit",
        a.lock / "banks",
        *(a.source / n / "questions.json.gz" for n in a.systems),
    ]
    parallel(measure, jobs, paths, a.workers)
    finish(a.out, a.systems)
