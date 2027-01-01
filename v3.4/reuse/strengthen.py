"""Retrospective falsification of premise necessity on a generic rule itself.

No target text is used. Only the identities of entries already reported to
have an independent pair are passed to the re-prover. No new candidate feeds
a selector, training run or later independent test.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time

from evolution.ledger import checksum, key, read, stop, write
from evolution.match import subsumes
from evolution.proof import Derivation, replay

from .common import HERE, bases, cli, declare, finish, load_base, parallel, pending, require, seal
from .conjectures import restrict
from .interior import Live
from .lock import load_lock
from .policy import load
from .tail import flatten

STUDIES = {
    6: ("prospective-roles", "future"),
    7: ("offspring", "children"),
    8: ("shelter", "future"),
    9: ("strata", "children"),
    10: ("renewaltest", "future"),
    11: ("horizon", "future"),
}


def challenges(g, q):
    """The complete rule, one deletion at a time and the unconditional conclusion."""
    n = len(q.premises)
    yield "complete", q
    for i in range(n):
        alternative = restrict(q, [k for k in range(n) if k != i])
        if len(alternative.premises) != n - 1 or subsumes(alternative, q, g.outputs) is None:
            raise ValueError("not a valid strengthening")
        yield str(i), alternative
    if n > 1:
        closed = restrict(q, [])
        if subsumes(closed, q, g.outputs) is None:
            raise ValueError("conclusion does not cover rule")
        yield "all", closed


def reduce_proof(g, d):
    """Detach inoperative assumptions, re-index the remaining leaves and replay."""
    from evolution.terms import normalize

    q = d.q
    leaves = sorted({-1 - i for i in d.path if i < 0})
    if len(leaves) == len(q.premises):
        return d
    claim, where = normalize(q.goal, tuple(q.premises[i] for i in leaves), q.sorts, q.dv)
    mapping = {i: where[j] for j, i in enumerate(leaves)}
    result = Derivation(claim, tuple(i if i >= 0 else -1 - mapping[-1 - i] for i in d.path))
    replay(g, g.blueprints, result)
    if subsumes(claim, q, g.outputs) is None:
        raise ValueError("invalid detached proof")
    return result


def explore(g, engine, cfg, entries):
    outputs, proofs, cache = {}, {}, {}
    counts = Counter()
    settings = [cfg, {**cfg, "budget": cfg["stress"]}, {**cfg, "budget": cfg["stress"], "guide": "none"}]

    def query(q):
        if q in cache:
            return cache[q]
        attempts = []
        for option in settings:
            engine.settings(option)
            answer = engine.solve(q, engine.full)
            counts.update(searches=1, states=answer.expanded, tests=answer.tested)
            index = None
            if answer.path:
                engine.checked(q, answer.path)
                d = reduce_proof(g, flatten(g, engine.library, q, answer.path))
                index = proofs.setdefault(d, len(proofs))
            attempts.append([answer.public(), index])
        cache[q] = attempts
        return attempts

    for name, entry in entries.items():
        stop()
        original = len(entry.q.premises)
        results = {}
        for condition, q in challenges(g, entry.q):
            results[condition] = [q.tag(), query(q)]
        outputs[name] = dict(arity=original, attempts=results)
    ds = list(proofs)
    for result in outputs.values():

        def successes(attempts):
            return [i for ans, i in attempts if i is not None]

        same = result["attempts"]["complete"][1]
        available = [i for _, attempts in result["attempts"].values() for i in successes(attempts)]
        best = min(available, key=lambda i: (len(ds[i].q.premises), len(ds[i].path), i), default=None)
        result["best"] = best
        result["summary"] = dict(
            independent=1,
            conditional=int(result["arity"] > 0),
            multi=int(result["arity"] > 1),
            small=int(bool(successes(same[:1]))),
            recovered=int(bool(successes(same))),
            spare=int(best is not None and len(ds[best].q.premises) < result["arity"]),
            unconditional=int(best is not None and result["arity"] and not ds[best].q.premises),
        )
    return outputs, ds, counts


def worker(job):
    a, n, plan, items = job
    g = load_base(a.root, n)
    tic, cpu = perf_counter(), process_time()
    stable = None
    entries = {}
    for name in sorted(plan["locks"]):
        src = read(a.data / name / "banks" / (n + ".json.gz"))
        body = src["prior"], src["installed"]
        if stable and stable != body:
            raise ValueError("different incumbents")
        stable = body
        for j in items.get(name, []):
            entries[name + "/" + str(j)] = Derivation.read(src["bank"][j]["derivation"])
    live = Live(
        g,
        load(a.data / "future/core"),
        *[[Derivation.read(row) for row in group] for group in stable],
        plan["config"],
    )
    rows, proofs, cost = explore(g, live, plan["config"], entries)
    folder = a.out / n
    write(folder / "strength.json.gz", rows)
    write(folder / "proofs.json.gz", [d.public() for d in proofs])
    summary = sum((Counter(row["summary"]) for row in rows.values()), Counter())
    stats = dict(
        base=g.info["sha"],
        plan=key(plan),
        system=n,
        cost=cost,
        summary=summary,
        proofs=len(proofs),
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, stats, ["strength.json.gz", "proofs.json.gz"])
    return n, summary, len(proofs), round(stats["seconds"], 2)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("--data", type=Path, default=HERE / "evidence")
    p.add_argument("--studies", nargs="+", type=int, choices=sorted(STUDIES), default=sorted(STUDIES))
    a = p.parse_args()
    config = load_lock(a.data / "future")["experiment"]
    plan = dict(config=config, locks={}, roles={}, selection={})
    requests = defaultdict(lambda: defaultdict(set))
    for number in a.studies:
        folder, lock = STUDIES[number]
        roles = a.data / folder / ("roles" + str(number))
        src = read(roles / "plan.json")
        load_lock(a.data / lock)
        digest = checksum(a.data / lock / "lock.json")
        if src["lock"] != digest or src["limit"] is not None:
            raise ValueError("different study")
        plan["locks"][lock] = digest
        plan["roles"][str(number)] = checksum(roles / "complete.json")
        records = {}
        for n in a.systems:
            if require(roles, n)["base"] != load_base(a.root, n).info["sha"]:
                raise ValueError("different theory")
            uses = read(roles / n / "roles.json.gz")["uses"]
            ids = sorted({int(j) for subset in uses.values() for j in subset})
            requests[n][lock].update(ids)
            records[n] = ids
        plan["selection"][str(number)] = records
    declare(a.out, plan)
    jobs = [
        (a, n, plan, {b: sorted(xs) for b, xs in requests[n].items()})
        for n in a.systems
        if pending(a.out, n, a.resume)
    ]
    parallel(
        worker,
        jobs,
        [*bases(a), a.out, a.data / "future/core", *[a.data / k / "banks" for k in plan["locks"]]],
        a.workers,
    )
    finish(a.out, a.systems)
    overall, cost, counts = Counter(), Counter(), defaultdict(Counter)
    for n in a.systems:
        receipt = require(a.out, n)
        overall.update(receipt["summary"])
        cost.update(receipt["cost"])
        rows = read(a.out / n / "strength.json.gz")
        for number in a.studies:
            bank = STUDIES[number][1]
            for j in plan["selection"][str(number)][n]:
                counts[str(number)].update(rows[bank + "/" + str(j)]["summary"])
    write(a.out / "totals.json", dict(unique=overall, studies=counts, cost=cost))
    print(overall, cost)
    print(dict(counts))
