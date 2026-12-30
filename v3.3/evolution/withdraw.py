"""Replay actual pairs in blind proofs with both entry and withdrawal interventions.

The cohort is fixed before the first additional search. The original proof
is used only to select two rule IDs and verify the full-library replay.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

from .access import Access
from .control import Controller, Guidance
from .experiment import cohort, input_info, network
from .harness import Decisions
from .ledger import EXE, checksum, key, read, stop, write
from .proof import Derivation, Packet
from .reconstruct import double
from .search import Budget
from .study import basis, manifest, parallel
from .terms import Clause
from .validation import checked


def masks(i, j, k):
    if not 0 <= i < j < k:
        raise ValueError("invalid pair")
    first, second = 1 << i, 1 << j
    full = (1 << k) - 1
    return dict(
        empty=0,
        left=first,
        right=second,
        pair=first | second,
        no_left=full ^ first,
        no_right=full ^ second,
        neither=full ^ (first | second),
        all=full,
    )


def execute(agent, q, limit, settings, mask):
    rule = Guidance(agent, q, settings, "fork")
    result = agent.solver.solve(q, limit, mask, guide=rule)
    if result.expanded > limit.expansions or result.tested > limit.tests:
        raise ValueError("limit")
    for step in result.path:
        if step >= agent.solver.n and not mask & (1 << (step - agent.solver.n)):
            raise ValueError("hidden step")
    return result


def run_one(args):
    a, n, spec, tasks = args
    tic = perf_counter()
    stop(a.out)
    sp, model, _, _ = network(a.root, a.models, n, False)
    g = sp.g
    offset = len(g.blueprints)
    base = basis(a.root, n)
    directory = a.out / n
    packet = Packet(base, g)
    names = spec["arms"]
    agents = {}
    histories = {}
    rows = []
    stats = {m: Counter() for m in names}
    for task in tasks:
        stop(a.out)
        s = str(task["seed"])
        plan = task["plan"]
        if plan["inputs"] != input_info(a.root, a.models, n):
            raise ValueError("changed model")
        budget = Budget(**plan["budget"])
        opts = Decisions(**plan["decisions"])
        src = a.growth / n / s / "libraries.json.gz"
        qs = a.panel / "public" / n / (s + ".json.gz")
        if task["job"] != dict(public=checksum(qs), knowledge=checksum(src)):
            raise ValueError("different query or library")
        libs = read(src)
        queries = [Clause.read(x) for x in read(qs)]
        orig = read(a.search / n / s / "answers.json.gz")["results"]
        if plan["arms"]["policy"] != dict(using="base", guide="fork", engine="stable"):
            raise ValueError("changed baseline")
        for name in names:
            if plan["arms"][name] != dict(using=name, guide="fork", engine="stable", access="smaller"):
                raise ValueError("changed strategy")
            lib = [Derivation.read(x) for x in libs[name]]
            if name not in agents:
                agents[name] = Controller(sp, model, lib)
                agents[name].pointwise = True
                agents[name].solver.access = Access("smaller")
                histories[name] = lib
            elif lib != histories[name]:
                raise ValueError("unfixed library")
            agent = agents[name]
            packet.reset()
            primed = False
            for j, (q, result, comparison) in enumerate(
                zip(queries, orig[name], orig["policy"], strict=True)
            ):
                record, chosen = result
                path, expanded, tested, status = record
                if chosen is not None:
                    raise ValueError("unexpected restriction")
                reference = comparison[0]
                ids = sorted({idx - offset for idx in path if idx >= offset})
                stats[name].update(
                    n=1,
                    won=int(bool(path)),
                    two_cited=int(len(ids) >= 2),
                    gained=int(bool(path) and not reference[0]),
                    gained_citing_two=int(bool(path) and not reference[0] and len(ids) >= 2),
                )
                if len(ids) != 2 or reference[0]:
                    continue
                if not primed:
                    for item in lib:
                        packet.append(item, True)
                    primed = True
                kept = {}
                proofs = {}
                for label, mask in masks(*ids, len(lib)).items():
                    ans = execute(agent, q, budget, opts, mask)
                    if ans.path and ans.path not in proofs:
                        proofs[ans.path] = packet.append(Derivation(q, ans.path))
                    kept[label] = ans.public()
                if key(kept["empty"]) != key(reference) or key(kept["all"]) != key(record):
                    raise ValueError("different baseline or full trajectory")
                y = {k: bool(row[0]) for k, row in kept.items()}
                needs = y["pair"] and not y["left"] and not y["right"]
                cites = {x - offset for x in kept["pair"][0] if x >= offset}
                strong = needs and cites == set(ids)
                both = not y["no_left"] and not y["no_right"]
                stats[name].update(
                    selected=1,
                    searches=len(kept),
                    pair=int(y["pair"]),
                    strong=int(strong),
                    entry=int(needs),
                    withdraw=int(both),
                    strict=int(strong and both and not y["neither"]),
                )
                rows.append(
                    dict(
                        seed=int(s),
                        query=j,
                        arm=name,
                        indices=ids,
                        tag=q.tag(),
                        responses=kept,
                        strong=strong,
                        strict=strong and both and not y["neither"],
                    )
                )
    check = checked(packet, directory, "pairs", True)
    double(packet, check)
    write(directory / "rows.json.gz", rows)
    write(
        directory / "summary.json",
        dict(
            plan=key(spec),
            sha=checksum(directory / "rows.json.gz"),
            check=check,
            stats=stats,
            seconds=perf_counter() - tic,
        ),
    )
    return n, len(rows), sum(x["strong"] for x in rows), sum(x["strict"] for x in rows)


def run(a):
    spec = dict(
        search=checksum(a.search / "complete.json"),
        panel=checksum(a.panel / "complete.json"),
        library=checksum(a.growth / "complete.json"),
        arms=read(a.protocol)["withdrawals"],
    )
    roster = defaultdict(list)
    for task, note in cohort(a.search, "search"):
        if "verifier" not in note["check"]:
            raise ValueError("missing original certificate")
        roster[task["name"]].append(task)
    manifest(a.out, spec)
    jobs = []
    for n, batch in roster.items():
        if (a.out / n / "summary.json").is_file():
            if not a.resume:
                raise ValueError("existing result")
        else:
            jobs.append((a, n, spec, batch))
    parallel(
        run_one,
        jobs,
        a.workers,
        [
            a.search,
            a.panel / "public",
            a.growth,
            a.models,
            a.out,
            EXE,
            *(basis(a.root, n) for n in roster),
        ],
    )
    data = {}
    overall = {k: Counter() for k in spec["arms"]}
    for n in roster:
        r = read(a.out / n / "summary.json")
        if r["plan"] != key(spec) or r["sha"] != checksum(a.out / n / "rows.json.gz"):
            raise ValueError("changed results")
        data[n] = r
        for k, v in overall.items():
            v.update(r["stats"][k])
    write(a.out / "result.json", dict(conditions=data, totals=overall, plan=spec))
    for k, v in overall.items():
        print(k, dict(v))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("root", "models", "growth", "panel", "search", "protocol", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
