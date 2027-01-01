"""Stress-test the strict withdrawals only. No aggregate solve-rate inference.

Re-query with a longer old solver, with an unlearned agenda, after removing
each premise, and against the typed inventory of prior machine claims. The
original test and assessment are immutable; nothing here is an input to training.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation
from evolution.terms import Clause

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
from .conjectures import restrict
from .diagnostics import Event, classify
from .lock import load_lock
from .panel import load_shelves
from .policy import load
from .tail import Engine, bitset, flatten


def history(g, path, digest):
    note = read(path / "claims.json")
    if (
        checksum(path / "claims.json") != digest
        or checksum(path / "claims.json.gz") != note["sha"]
        or g.info["sha"] != note["origin"]
    ):
        raise ValueError("history changed")
    clauses = [Clause.read(row) for row, _ in read(path / "claims.json.gz")]
    if len(clauses) != note["exact"]:
        raise ValueError("truncated historical records")
    return Inventory(g, clauses)


def assess(job):
    a, n, plan = job
    folder = a.out / n
    g = load_base(a.root, n)
    cfg = plan["experiment"]
    tic, cpu = perf_counter(), process_time()
    if (
        checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
        or g.info["sha"] != plan["origins"][n]
    ):
        raise ValueError("different challenge")
    qs = questions(a.source, n)
    note = require(a.score, n)
    if note["evidence.json.gz"] != plan["assessed"][n]:
        raise ValueError("different audit")
    results = read(a.score / n / "evidence.json.gz")
    store = results["by_rule"]
    old, extra, picks, indices = load_shelves(a.lock, n, a.arms)
    known = history(g, a.archive / n, plan["archive"][n])
    model = load(a.lock / "core")
    allowance = cfg["budget"]
    limits = {
        **allowance,
        "expansions": a.states,
        "tests": round(allowance["tests"] * a.states / allowance["expansions"]),
    }
    large = Engine(g, model, old, [], {**cfg, "budget": limits})
    heuristic = Engine(g, None, old, [], {**cfg, "guide": "none", "budget": limits})
    short = Engine(g, model, old, extra, cfg)
    claims = {str(idx): known.prior(entry.q) for idx, entry in zip(indices, extra, strict=True)}
    cases = sorted({i for arm in a.arms for details in store[arm].values() for i in details["cases"]})
    checks = {}
    verified = {}

    def run(solver, q, mask=0):
        ans, _ = solver.solve(q, mask)
        if ans.path:
            solver.checked(q, ans.path)
            flat = flatten(g, solver.library, q, ans.path)
            verified.setdefault((q, flat.path), len(verified))
            index = verified[q, flat.path]
        else:
            index = None
        return [index, ans.expanded, ans.tested, ans.reason]

    for j, i in enumerate(cases):
        if not j % 32:
            stop(a.out)
        q = qs[i]
        checks[i] = dict(prior=known.prior(q), long=run(large, q), symbolic=run(heuristic, q), drop={})
    count = {}
    for name in a.arms:
        stats = Counter()
        masks = bitset(picks[name])
        for label, details in store[name].items():
            idx = indices.index(int(label))
            groups = {
                k: [] for k in ("old_free", "survive", "uncovered", "necessary", "combined", "fresh")
            }
            for i in details["cases"]:
                data = checks[i]
                q = qs[i]
                ev = Event(*results["uses"][str(i)][label])
                if run(short, q, masks)[0] is None or run(short, q, masks ^ (1 << idx))[0] is not None:
                    raise ValueError("withdrawal did not replay")
                subset = [
                    restrict(q, tuple(x for x in range(len(q.premises)) if x != k))
                    for k in range(len(q.premises))
                ]
                dropped = [run(short, y, masks) for y in subset]
                data["drop"][name] = dropped
                stable = data["long"][0] is None and data["symbolic"][0] is None
                novel = data["prior"] is None and not ev.prior
                required = not any(d[0] is not None for d in dropped)
                unknown = claims[label] is None
                flags = dict(
                    old_free=unknown,
                    survive=stable,
                    uncovered=novel,
                    necessary=required,
                    combined=stable and novel and required and not ev.cycle,
                    fresh=stable and novel and required and not ev.cycle and unknown,
                )
                stats.update(
                    cases=1,
                    learned=int(data["long"][0] is None),
                    symbolic=int(data["symbolic"][0] is None),
                    open=int(bool(q.premises)),
                    drop_solved=int(not required),
                )
                for field, flag in flags.items():
                    if flag:
                        stats[field + "_cases"] += 1
                        groups[field].append(ev)
            for field, events in groups.items():
                if len(events) >= 2:
                    grades = classify(g, qs, events, cfg["split"])
                    for metric in ("independent", "strong", "detour"):
                        stats[field + "_" + metric] += int(metric in grades)
        count[name] = stats
    write(folder / "proofs.json.gz", [Derivation(q, path).public() for q, path in verified])
    write(folder / "checks.json.gz", dict(rule=claims, cases=checks))
    info = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        claims=len(known.rows),
        counts=count,
        compared=len(cases),
        certificates=len(verified),
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, info, ["checks.json.gz", "proofs.json.gz"])
    return n, len(cases), len(verified), round(info["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for k in ["source", "score", "archive"]:
        p.add_argument(k, type=Path)
    p.add_argument("--arms", nargs="+", default=["distinct", "cover", "novel", "obstacle"])
    p.add_argument("--states", type=int, default=72)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    a = p.parse_args()
    load_lock(a.lock)
    ref = read(a.score / "plan.json")
    if checksum(a.lock / "lock.json") != ref["lock"]:
        raise ValueError("changed knowledge")
    plan = dict(
        origins=origins(a),
        lock=ref["lock"],
        experiment=ref["experiment"],
        arms=a.arms,
        questions={n: checksum(a.source / n / "questions.json.gz") for n in a.systems},
        archive={n: checksum(a.archive / n / "claims.json") for n in a.systems},
        states=a.states,
        assessed={n: require(a.score, n)["evidence.json.gz"] for n in a.systems},
    )
    declare(a.out, plan)
    paths = [a.out, a.lock, a.source, a.score, a.archive, *bases(a)]
    parallel(assess, [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)], paths, a.workers)
    finish(a.out, a.systems)
    totals = {name: Counter() for name in a.arms}
    seen = certs = 0
    for n in a.systems:
        info = require(a.out, n)
        seen += info["claims"]
        certs += info["certificates"]
        for name, v in info["counts"].items():
            totals[name].update(v)
    write(a.out / "summary.json", dict(counts=totals, known=seen, certificates=certs))
    for name, v in totals.items():
        print(
            name,
            *[
                v[k]
                for k in (
                    "cases",
                    "learned",
                    "symbolic",
                    "drop_solved",
                    "old_free_independent",
                    "survive_independent",
                    "combined_independent",
                    "fresh_independent",
                )
            ],
        )
