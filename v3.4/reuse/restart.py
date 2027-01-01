"""Rebuild selected active shelves without masks, then compare path, cost and exit reason.

Workers are only given publicly visible goals and a list of (subset, goal ID)
requests. The parent retains the ledger. Test every main gain and its counterfactuals,
and take a deterministic subsample of the other controls.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import process_time, perf_counter

from evolution.ledger import key, checksum, read, write, stop
from evolution.match import bits
from evolution.search import Answer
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
from .inside_dev import inventory
from .interior import Live
from .live import alternatives, members, options
from .lock import load_lock
from .physical import renumber
from .policy import load
from .tail import Engine


def requests(ledger, cfg, offset, count, k, n):
    out = defaultdict(dict)
    masks = options(cfg, k, count)
    full = (1 << count) - 1

    def please(variant, mask, i, answer):
        address = (variant, mask)
        prev = out[address].setdefault(i, Answer.read(answer))
        if prev != Answer.read(answer):
            raise ValueError("contradictory requests")

    for name, series in ledger["answers"].items():
        for i, ans in enumerate(series):
            if int(key([cfg["seed"], "restart", n, i]), 16) % 32 == 0 or (
                str(i) in ledger["alternatives"] and name in ("prior", "both", "first", "second")
            ):
                please(name, masks[name], i, ans)
    for rid, results in ledger["alternatives"].items():
        i = int(rid)
        ids = members(ledger["answers"]["both"][i][0], offset)
        for label, mask in alternatives(ids, full):
            please("both", mask, i, results[label])
        if ids:
            for name in ("long", "symbolic"):
                please("stress-" + name, 0, i, results[name])
    idx = [(variant, mask, sorted(points)) for (variant, mask), points in sorted(out.items())]
    reference = [[out[var, mask][i] for i in ids] for var, mask, ids in idx]
    return idx, reference


def forward_requests(ledger, cfg, offset, masks, n):
    """Every actual intervention and comparison, plus a held-out audit sample."""
    from .adjudicate import verified_controls
    from .transfer import reference

    main = ledger["answers"]
    out = defaultdict(dict)

    def request(mask, variant, i, answer):
        response = Answer.read(answer)
        if response != out[variant, mask].setdefault(i, response):
            raise ValueError("inconsistent requests")

    for i in range(len(main["prior"])):
        record = ledger["interventions"].get(str(i), [{}, {}])
        addresses = verified_controls(cfg, masks, main, i, offset, record)
        for (mask, category), item in addresses.items():
            request(mask, category, i, item)
        for k in record[0]:
            base = reference(cfg, k)
            request(masks[k], "once", i, main[k][i])
            request(masks[base], "once", i, main[base][i])
        if int(key(("physical", n, i, cfg["seed"])), 16) % 64 == 0:
            for name, row in main.items():
                request(masks[name], "once", i, row[i])
    idx = [(variant, mask, sorted(points)) for (variant, mask), points in sorted(out.items())]
    return idx, [[out[v, mask][i] for i in ids] for v, mask, ids in idx]


def worker(job):
    a, n, plan, tasks = job
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    cfg = plan["config"]
    g = load_base(a.root, n)
    if (
        g.info["sha"] != plan["origins"][n]
        or key(tasks) != plan["requests"][n]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("wrong order")
    prospective = "programs" in cfg
    if prospective:
        from .transfer import library

        old, optional, _, _, _ = library(a.lock, n, cfg)
    else:
        old, early, later, _ = inventory(g, a.lock, n, cfg["book"], plan["committed"])
        optional = early + later
    core = load(a.lock / "core")
    qs = questions(a.source, n)
    counts = Counter()
    result = []
    for name, mask, ids in tasks:
        stop(a.out)
        selected = list(bits(mask))
        if prospective:
            choice = {**cfg}
            if name in ("deep", "symbolic"):
                choice["budget"] = cfg["stress"]
            if name == "symbolic":
                choice["guide"] = "none"
        elif name.startswith("stress-"):
            choice = {**cfg, **cfg["variants"]["both"], "budget": cfg["stress"]}
            if name == "stress-symbolic":
                choice["guide"] = "none"
        else:
            choice = {**cfg, **cfg["variants"][name]}
        delayed = choice["mode"] == "late"
        if delayed:
            solver = Engine(g, core, old + early, later, {**cfg, "committed": len(early)})
        else:
            solver = Live(g, core, old, [optional[i] for i in selected], choice)
        answers = []
        for j, i in enumerate(ids):
            if j % 64 == 0:
                stop(a.out)
            if delayed:
                ans = solver.solve(qs[i], solver.index.full)[0]
            else:
                ans = renumber(solver.solve(qs[i], solver.full), solver.offset, selected)
            counts.update(total=1, won=int(bool(ans.path)), states=ans.expanded, tests=ans.tested)
            answers.append(ans.public())
        result.append(answers)
    write(folder / "restart.json.gz", result)
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        shelves=len(tasks),
        counts=counts,
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["restart.json.gz"])
    return n, len(tasks), counts["total"], round(note["seconds"], 2)


def compare(tasks, expected, actual):
    counts = Counter()
    for (name, mask, ids), ref, items in zip(tasks, expected, actual, strict=True):
        for i, left, right in zip(ids, ref, items, strict=True):
            if left != Answer.read(right):
                raise ValueError(f"mismatched {name} mask={mask} id={i}: {left} vs {right}")
            counts[name] += 1
    return counts


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path, help="public sheets")
    p.add_argument("observed", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/successor")
    a = p.parse_args()
    load_lock(a.lock)
    plan = read(a.observed / "plan.json")
    if plan["lock"] != checksum(a.lock / "lock.json"):
        raise ValueError("wrong lock")
    table = {}
    for n in a.systems:
        info = require(a.observed, n)
        cfg = plan["config"]
        ledger = read(a.observed / n / "ledger.json.gz")
        if "programs" in cfg:
            from .transfer import library

            _, _, masks, _, _ = library(a.lock, n, cfg)
            table[n] = forward_requests(ledger, cfg, info["offset"], masks, n)
        else:
            k = plan["committed"]
            table[n] = requests(ledger, cfg, info["offset"], k + len(info["entries"]), k, n)
    plan["requests"] = {n: key(v[0]) for n, v in table.items()}
    plan["ledger"] = checksum(a.observed / "complete.json")
    declare(a.out, plan)
    jobs = [(a, n, plan, table[n][0]) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        worker,
        jobs,
        [*bases(a), a.source, a.out, a.lock / "core", a.lock / "banks", a.lock / "admit"],
        a.workers,
    )
    finish(a.out, a.systems)
    results = {n: compare(*table[n], read(a.out / n / "restart.json.gz")) for n in a.systems}
    write(a.out / "agreement.json", results)
    print("identical", sum(map(Counter, results.values()), Counter()))
