"""Single-process paired latency check on a fixed prefix of sealed problems.

Include construction of the search index for every batch, retrieval, ranking
and actual proof search. Deserialization, external verification, model loading
and the prior knowledge-growth experiment are separate costs.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter, process_time_ns

from .examine import measure
from .experiment import cohort, input_info, network
from .harness import Decisions
from .ledger import checksum, guard, key, read, seed_of, stop, write
from .proof import Derivation
from .search import Budget
from .study import basis
from .terms import Clause


def run(a):
    design = read(a.plan)
    count = design["seeds"]
    repeats = design["repeats"]
    names = design["methods"]
    if min(count, repeats) < 1 or not names:
        raise ValueError("bad protocol")
    sources = [a.growth, a.panel / "public", a.search, a.models, a.out]
    selected = defaultdict(list)
    for t, receipt in cohort(a.search, "search"):
        n = t["name"]
        if t["plan"]["pilot"] or "verifier" not in receipt["check"]:
            raise ValueError("uncertified answers")
        selected[n].append(t)
    guard(*sources, *(basis(a.root, n) for n in selected))
    records = []
    for n, tasks in selected.items():
        first = sorted(tasks, key=lambda x: x["seed"])[:count]
        if len(first) != count:
            raise ValueError("incomplete group")
        sp, net, _, _ = network(a.root, a.models, n, False)
        rows = []
        for task in first:
            s = str(task["seed"])
            plan = task["plan"]
            if input_info(a.root, a.models, n) != plan["inputs"]:
                raise ValueError("wrong model")
            public = a.panel / "public" / n / (s + ".json.gz")
            lib = a.growth / n / s / "libraries.json.gz"
            if task["job"] != dict(public=checksum(public), knowledge=checksum(lib)):
                raise ValueError("bad setup")
            libraries = {k: [Derivation.read(x) for x in h] for k, h in read(lib).items()}
            libraries["base"] = []
            reference = read(a.search / n / s / "answers.json.gz")["results"]
            queries = [Clause.read(q) for q in read(public)]
            rows.append((queries, libraries, plan, reference))
        total = sum(len(x[0]) for x in rows)
        for trial in range(-1, repeats):
            shuffled = list(names)
            rng = Random(seed_of("clock", n, trial))
            rng.shuffle(shuffled)
            for label in shuffled:
                stop()
                work = []
                cost = Counter()
                tic = perf_counter()
                tick = process_time_ns()
                for queries, libraries, plan, reference in rows:
                    spec = plan["arms"][label]
                    answers, timing = measure(
                        sp,
                        net,
                        libraries[spec["using"]],
                        queries,
                        spec,
                        Budget(**plan["budget"]),
                        Decisions(**plan["decisions"]),
                    )
                    work.append((answers, reference[label]))
                    cost.update(timing)
                cpu = (process_time_ns() - tick) * 1e-9
                wall = perf_counter() - tic
                if any(key(x) != key(y) for x, y in work):
                    raise ValueError("replay changed a search result")
                if cost["queries"] != total:
                    raise ValueError("incomplete trial")
                if trial >= 0:
                    records.append(
                        dict(
                            system=n,
                            trial=trial,
                            method=label,
                            queries=total,
                            process=cpu,
                            elapsed=wall,
                            counts=cost,
                        )
                    )
        print(n, total)
    report = {}
    for label in names:
        part = [row for row in records if row["method"] == label]
        amounts = []
        for i in range(repeats):
            group = [row for row in part if row["trial"] == i]
            amounts.append(
                dict(
                    cpu=sum(t["process"] for t in group),
                    wall=sum(t["elapsed"] for t in group),
                    solved=sum(t["counts"]["solved"] for t in group),
                    n=sum(t["queries"] for t in group),
                )
            )
        if len({(t["solved"], t["n"]) for t in amounts}) != 1:
            raise ValueError("nonreproducible workload")
        qs = amounts[0]["n"]
        wins = amounts[0]["solved"]
        wall = median(t["wall"] for t in amounts)
        cpu = median(t["cpu"] for t in amounts)
        report[label] = dict(
            n=qs,
            solved=wins,
            wall=wall,
            cpu=cpu,
            ms=1000 * wall / qs,
            per_second=wins / wall,
            replicates=amounts,
        )
        print(label, wins, round(1000 * wall / qs, 3), round(wins / wall, 1))
    write(
        a.out,
        dict(design=design, rows=records, summary=report, search=checksum(a.search / "complete.json")),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "models", "growth", "panel", "search", "plan", "out"):
        p.add_argument(k, type=Path)
    run(p.parse_args())
