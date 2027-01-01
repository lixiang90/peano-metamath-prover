"""Turn exact, independent per-rule interventions into inputs and future labels.

The first and second halves consist of different randomly generated graphs.
Neither contains a descendant of a proposed rule. A problem directly covered
by any tested entry contributes to neither features nor rewards.
"""

from argparse import ArgumentParser
from collections import Counter
from math import log1p
from pathlib import Path
from time import perf_counter, process_time

import numpy as np

from evolution.dataset import save_npz
from evolution.features import Space
from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation
from evolution.synthesis import height
from evolution.terms import leaves, size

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
from .policy import load

FIELDS = (
    "appeared",
    "cost",
    "opportunities",
    "wins",
    "strict",
    "solo_credit",
    "unique",
    "deep",
    "ground",
    "complete_cost",
    "programs",
    "batches",
    "modes",
    "early",
    "failed_fees",
)
FIELD = {k: i for i, k in enumerate(FIELDS)}


def summarize(start, end, rows, records, count, limit):
    """Accumulate actual single-option outcomes and competing successful alternatives."""
    bins = [[0.0] * len(FIELDS) for _ in range(count)]
    paths = [set() for _ in bins]
    batches = [set() for _ in bins]
    methods = [set() for _ in bins]
    support = [[] for _ in bins]
    loose = [[] for _ in bins]
    stats = Counter()
    for i in range(start, end):
        (solved, _, cost, _), _, direct, trials, strict = rows[i]
        if solved or direct is not None:
            continue
        batch, mode = records[i]
        stats["eligible"] += 1
        spent = Counter()
        gains = {}
        strict = set(strict)
        # Once an option solves a target, its later possible usages are immaterial.
        for j, (idx, steps, rank, depth, path) in enumerate(trials):
            if idx in gains or spent[idx] + cost >= limit:
                continue
            b = bins[idx]
            b[FIELD["appeared"]] += int(not spent[idx])
            b[FIELD["cost"]] += min(limit - cost - spent[idx], steps)
            b[FIELD["opportunities"]] += 1
            spent[idx] += steps
            if cost + spent[idx] <= limit and path:
                gains[idx] = (path, depth, rank, j in strict)
        for idx in spent.keys() - gains.keys():
            bins[idx][FIELD["failed_fees"]] += min(limit - cost, spent[idx])
        degrees = sum(s for *_, s in gains.values())
        stats.update(wins=int(bool(gains)), strict=int(bool(degrees)), labels=degrees)
        for idx, (path, depth, rank, clean) in gains.items():
            b = bins[idx]
            b[FIELD["wins"]] += 1
            loose[idx].append(i)
            if not clean:
                continue
            support[idx].append(i)
            b[FIELD["strict"]] += 1
            b[FIELD["solo_credit"]] += 1 / degrees
            b[FIELD["unique"]] += int(degrees == 1)
            b[FIELD["deep"]] += int(depth >= 2)
            b[FIELD["early"]] += 1 / (rank + 1)
            b[FIELD["complete_cost"]] += spent[idx]
            b[FIELD["ground"]] += int(min(path) >= 0)
            paths[idx].add(tuple(v if v >= 0 else -1 for v in path))
            batches[idx].add(batch)
            methods[idx].add(mode)
    for k, r in enumerate(bins):
        r[FIELD["programs"]] = len(paths[k])
        r[FIELD["batches"]] = len(batches[k])
        r[FIELD["modes"]] = len(methods[k])
    stats.update(rules=sum(bool(x) for x in support), repeated=sum(len(x) >= 2 for x in batches))
    return np.asarray(bins, dtype=np.float32), support, loose, stats


def structural(g, model, rows):
    sp = Space(g)
    clauses = raw(g)
    cards = []
    desc = []
    folds = []
    for item in rows:
        d = Derivation.read(item["derivation"])
        q = d.q
        cards.append(sp.inspect(q).vector)
        linked = set(leaves(q.goal))
        others = [set(leaves(t)) for t in q.premises]
        free = {v for xs in others for v in xs if v not in linked}
        code = [v for v in d.path if v >= 0]
        desc.append(
            [
                log1p(x)
                for x in (
                    item["graphs"],
                    item["roots"],
                    item["balanced"],
                    item["random"],
                    item["requests"],
                    item["intersection"],
                    item["claims"],
                    int(item["previous"]),
                    int(item["production"]),
                    int(item["old_shape"]),
                    int(item["instance"] is not None),
                    int(item["fresh"]),
                    len(code),
                    height(d.path, clauses),
                    len(set(code)),
                    len(d.path) - len(code),
                    len(free),
                    len(linked),
                    len(q.dv),
                    len(q.premises),
                    size(q.goal),
                    q.words(),
                    int(not q.premises),
                    int(isinstance(q.goal, int)),
                    sum(len(v & linked) for v in others),
                    sum(not v & linked for v in others),
                )
            ]
        )
        folds.append(int(surface(g, q)[:8], 16) % 4)
    z = model.encode(np.asarray(cards, dtype=np.float32))
    return dict(
        encoding=z, info=np.asarray(desc, dtype=np.float32), fold=np.asarray(folds, dtype=np.int32)
    )


def make(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    g = load_base(a.root, n)
    probe = require(a.probe, n)
    stock = require(a.catalog, n)
    if any(t["base"] != g.info["sha"] for t in (probe, stock)):
        raise ValueError("theory mismatch")
    run = read(a.probe / "plan.json")
    if (
        run["model"] != checksum(a.model / "model.json")
        or stock["library.json.gz"] != run["input"][n]["library"]
    ):
        raise ValueError("wrong source")
    catalog = read(a.catalog / n / "catalog.json.gz")
    rows = read(a.probe / n / "outcomes.json.gz")
    schedule = read(a.source / "hidden" / n / "sampling.json.gz")
    if checksum(a.source / "hidden" / n / "sampling.json.gz") != plan["sampling"][n]:
        raise ValueError("layout changed")
    records = [(r["batch"], r["mode"]) for r in schedule for _ in range(r["counts"].get("kept", 0))]
    if len(rows) != len(records):
        raise ValueError("missing evaluations")
    midpoint = (1 + max(x for x, _ in records)) // 2
    divide = sum(b < midpoint for b, _ in records)
    if not 0 < divide < len(records) or any(b < midpoint for b, _ in records[divide:]):
        raise ValueError("mixed collection batches")
    data = structural(g, load(a.model), catalog)
    info = {}
    support = {}
    for name, start, end in (("a", 0, divide), ("b", divide, len(rows)), ("all", 0, len(rows))):
        stop(a.out)
        data[name], actual, loose, info[name] = summarize(
            start, end, rows, records, len(catalog), run["config"]["budget"]["tests"]
        )
        if name == "all":
            support = dict(strict=actual, any=loose)
    if not np.array_equal(
        data["a"][:, FIELD["wins"]] + data["b"][:, FIELD["wins"]], data["all"][:, FIELD["wins"]]
    ):
        raise ValueError("lost counts")
    save_npz(folder / "features.npz", data)
    write(folder / "sets.json.gz", support)
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        stats=info,
        sizes=[divide, len(rows) - divide],
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["features.npz", "sets.json.gz"])
    return (
        n,
        info["all"]["strict"],
        info["all"]["rules"],
        info["all"]["repeated"],
        round(note["seconds"], 1),
    )


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for k in ("probe", "catalog", "model", "source"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    if read(a.source / "plan.json")["config"]["stage"] not in ("probe", "assay", "cost_probe"):
        raise ValueError("training needs the independent probe partition")
    run = read(a.probe / "plan.json")
    files = []
    times = {}
    for n in a.systems:
        path = a.source / "hidden" / n / "sampling.json.gz"
        times[n] = checksum(path)
        files.append(path)
        if checksum(a.source / "public" / n / "questions.json.gz") != run["input"][n]["questions"]:
            raise ValueError("question mix-up")
    plan = dict(
        origins=origins(a),
        fields=list(FIELDS),
        prior=run["config"]["prior"],
        sampling=times,
        probe=checksum(a.probe / "complete.json"),
        catalog=checksum(a.catalog / "complete.json"),
        model=checksum(a.model / "model.json"),
    )
    declare(a.out, plan)
    parallel(
        make,
        [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)],
        [*bases(a), a.probe, a.catalog, a.model, *files, a.out],
        a.workers,
    )
    finish(a.out, a.systems)
