"""Audit what a new rule actually says at the site where it was used.

Collapse identified hypotheses, replay the resulting specialization, and test
whether any directly available older rule already covers that specialization.
Even when the original theorem is new, the concrete use can be a short wrapper.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, read, write, key, stop
from evolution.proof import Derivation, replay, rules
from evolution.terms import normalize, subst, replace
from .burden import pairs, selected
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
    raw,
    require,
    seal,
)
from .diagnostics import Event, ancestor_repeat
from .lock import load_lock
from .transfer import library, predecessor_paths


def specialize(g, q, d, gap, record):
    """Map rigid variables and any remaining local variables into one new clause."""
    sorts, env, _, required = record
    ids = {-i - 1: i for i in range(len(q.sorts))}
    ids.update({j: j + len(q.sorts) for j in range(len(sorts))})
    action = d.q.shifted(gap)
    words = [replace(subst(t, env), ids) for t in action.expressions]
    pairs_ = [(ids[a], ids[b]) for a, b in set(q.as_goal().dv) | set(required)]
    claim, where = normalize(words[0], words[1:], q.sorts + tuple(sorts), pairs_)
    trace = tuple(x if x >= 0 else -1 - where[-1 - x] for x in d.path)
    item = Derivation(claim, trace)
    replay(g, g.blueprints, item)
    return item


def used(g, db, q, entry, idx, path):
    record = replay(g, db, Derivation(q, tuple(path)))
    items = [specialize(g, q, entry, gap, record) for i, gap in record[2] if i == idx]
    if not items:
        raise ValueError("no active use")
    return items


def worker(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    g = load_base(a.root, n)
    for directory in [a.score, a.observed, a.pressure]:
        if require(directory, n)["base"] != g.info["sha"]:
            raise ValueError("different grammar")
    if checksum(a.source / n / "questions.json.gz") != plan["questions"][n]:
        raise ValueError("different public questions")
    cfg = plan["config"]
    old, peers, masks, ids, cut = library(a.lock, n, cfg)
    db = rules(g, old + peers)
    past = Inventory(g, raw(g) + [d.q for d in old + peers[:cut]])
    qs = questions(a.source, n)
    ledger = read(a.observed / n / "ledger.json.gz")
    pressure = read(a.pressure / n / "details.json.gz")["groups"]
    groups = read(a.score / n / "events.json.gz")["groups"]
    arities = [len(q.premises) for q in raw(g)]
    positional = {i: cut + j for j, i in enumerate(ids)}
    costs = defaultdict(Counter)
    combined = defaultdict(set)
    store = defaultdict(dict)
    proofs = {}
    signatures = []

    def inspect(claims):
        result = []
        for d in claims:
            if d not in proofs:
                proofs[d] = len(proofs)
                signatures.append(
                    dict(
                        arity=len(d.q.premises),
                        direct=past.prior(d.q),
                        cycle=ancestor_repeat(g, d),
                        tautology=d.q.goal in d.q.premises,
                    )
                )
            result.append(proofs[d])
        return result

    for z, (arm, i, rec) in enumerate(selected(groups)):
        if not z % 20:
            stop()
        j = positional[i]
        idx = len(g.blueprints) + len(old) + j
        entry = peers[j]
        k = len(entry.q.premises)
        events = {}
        eligible = defaultdict(list)
        for row, stable, cycle in rec["events"]:
            ev = Event(*row)
            t = ev.target
            actual = ledger["answers"][arm][t][0]
            solo = ledger["interventions"][str(t)][0][arm][str(j)][1][0]
            main = inspect(used(g, db, qs[t], entry, idx, actual))
            only = inspect(used(g, db, qs[t], entry, idx, solo))
            instances = [signatures[v] for v in set(main + only)]
            distinct = all(r["arity"] == k for r in instances)
            fresh = all(r["direct"] is None and not r["tautology"] for r in instances)
            levels = pressure[arm][str(i)]["events"][str(t)]["levels"]
            events[str(t)] = dict(main=main, solo=only, distinct=distinct, new=fresh)
            costs[arm].update(
                cases=1,
                multi_premise=int(k >= 2),
                collapsed=int(not distinct),
                old=int(not fresh),
                both=int(distinct and fresh),
            )
            for name, ok in (
                ("distinct", distinct),
                ("new", fresh),
                ("both", distinct and fresh),
                ("clear", distinct and fresh and not cycle and not ev.cycle),
                ("changed", distinct and fresh and not cycle and not ev.cycle and not ev.overlap),
            ):
                if ok:
                    eligible[name].append((ev, levels))
        grades = {}
        for field, examples in eligible.items():
            choices = pairs(g, qs, examples, cfg["split"], arities)
            if choices:
                grades[field] = choices
                for code in choices:
                    tag = field + "_" + code
                    costs[arm][tag] += 1
                    combined[tag].add(i)
        store[arm][str(i)] = dict(arity=k, events=events, grades=grades)
    folder = a.out / n
    write(folder / "proofs.json.gz", [d.public() for d in proofs])
    write(folder / "roles.json.gz", dict(signatures=signatures, uses=store))
    result = dict(arms=costs, unique={k: len(t) for k, t in combined.items()})
    seal(
        folder,
        dict(
            base=g.info["sha"],
            system=n,
            summary=result,
            plan=key(plan),
            proofs=len(proofs),
            cpu=process_time() - cpu,
            seconds=perf_counter() - tic,
        ),
        ["proofs.json.gz", "roles.json.gz"],
    )
    return n, len(proofs), round(perf_counter() - tic, 1), result["unique"].get("both_essential", 0)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for k in ("source", "observed", "score", "pressure"):
        p.add_argument(k, type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/future")
    a = p.parse_args()
    load_lock(a.lock)
    plan = read(a.pressure / "plan.json")
    if (
        plan["score"] != checksum(a.score / "complete.json")
        or plan["observed"] != checksum(a.observed / "complete.json")
        or plan["lock"] != checksum(a.lock / "lock.json")
        or plan["source"] != checksum(a.source / "complete.json")
    ):
        raise ValueError("mixed studies")
    plan.update(pressure=checksum(a.pressure / "complete.json"))
    declare(a.out, plan)
    a.source = a.source / "public"
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        worker,
        jobs,
        [
            *bases(a),
            a.out,
            a.lock,
            a.source,
            a.score,
            a.observed,
            a.pressure,
            *predecessor_paths(a.lock, plan["config"]),
        ],
        a.workers,
    )
    finish(a.out, a.systems)
    categories = defaultdict(Counter)
    combined = Counter()
    for n in a.systems:
        report = require(a.out, n)["summary"]
        combined.update(report["unique"])
        for arm, m in report["arms"].items():
            categories[arm].update(m)
    write(a.out / "totals.json", dict(arms=categories, unique=combined))
    print({k: v for k, v in combined.items() if k.startswith("both_")})
