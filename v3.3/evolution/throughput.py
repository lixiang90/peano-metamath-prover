"""Offline wall-time prefixes on previously sealed proof searches, in a single process."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import median

from .examine import measure
from .experiment import cohort, input_info, network
from .harness import Decisions
from .ledger import checksum, guard, key, read, seed_of, stop, write
from .proof import Derivation
from .search import Budget
from .study import basis
from .terms import Clause


def inspect_run(data, budget):
    total = 0
    solved = 0
    for item in data:
        k = bisect_right(item["milliseconds"], budget * len(item["wins"]))
        total += k
        solved += sum(item["wins"][:k])
    return dict(attempted=total, solved=solved)


def evaluate(a):
    plan = read(a.design)
    groups = defaultdict(list)
    for task, report in cohort(a.search, "search"):
        if "verifier" not in report["check"] or task["plan"]["pilot"]:
            raise ValueError("no certificate")
        groups[task["name"]].append(task)
    guard(a.out, a.panel / "public", a.growth, a.search, a.models, *(basis(a.root, n) for n in groups))
    readings = []
    for n, tasks in groups.items():
        sp, net, _, _ = network(a.root, a.models, n, False)
        observed = sorted(tasks, key=lambda t: t["seed"])[: plan["batches"]]
        for k, t in enumerate(observed):
            stop()
            s = str(t["seed"])
            public = a.panel / "public" / n / (s + ".json.gz")
            collection = a.growth / n / s / "libraries.json.gz"
            script = t["plan"]
            if script["inputs"] != input_info(a.root, a.models, n) or t["job"] != dict(
                public=checksum(public), knowledge=checksum(collection)
            ):
                raise ValueError("source mismatch")
            libs = {
                name: [Derivation.read(x) for x in items] for name, items in read(collection).items()
            }
            libs["base"] = []
            qs = [Clause.read(x) for x in read(public)]
            archive = read(a.search / n / s / "answers.json.gz")["results"]
            for i in range(-1 if not k else 0, plan["repeats"]):
                rng = Random(seed_of(plan["random_seed"], n, s, i))
                ordering = rng.sample(range(len(qs)), len(qs))
                queries = [qs[j] for j in ordering]
                for name in rng.sample(plan["methods"], len(plan["methods"])):
                    spec = script["arms"][name]
                    clock = []
                    responses, stats = measure(
                        sp,
                        net,
                        libs[spec["using"]],
                        queries,
                        spec,
                        Budget(**script["budget"]),
                        Decisions(**script["decisions"]),
                        clock=clock,
                    )
                    if key(responses) != key([archive[name][j] for j in ordering]):
                        raise ValueError("unstable answers under permutation")
                    if i < 0:
                        continue
                    readings.append(
                        dict(
                            method=name,
                            trial=i,
                            system=n,
                            seed=s,
                            order=ordering,
                            cpu=stats["cpu"],
                            milliseconds=[v * 1000 for v in clock],
                            wins=[int(bool(t[0][0])) for t in responses],
                        )
                    )
        print(n, len(observed), flush=True)
    summary = {}
    for name in plan["methods"]:
        by_trial = []
        for i in range(plan["repeats"]):
            matched = [t for t in readings if t["trial"] == i and t["method"] == name]
            n = sum(len(v["wins"]) for v in matched)
            stats = dict(
                n=n,
                solved=sum(sum(v["wins"]) for v in matched),
                cpu=sum(v["cpu"] for v in matched),
                ms=sum(v["milliseconds"][-1] for v in matched) / n,
            )
            for cap in plan["budgets_ms"]:
                stats[str(cap)] = inspect_run(matched, cap)
            by_trial.append(stats)
        if len({(v["n"], v["solved"]) for v in by_trial}) != 1:
            raise ValueError("different results")
        summary[name] = dict(
            n=n,
            solved=stats["solved"],
            ms=median(t["ms"] for t in by_trial),
            budget={
                str(cap): median(t[str(cap)]["solved"] for t in by_trial) for cap in plan["budgets_ms"]
            },
            repeats=by_trial,
        )
        entry = summary[name]
        print(name, entry["solved"], round(entry["ms"], 3), entry["budget"])
    write(
        a.out,
        dict(
            experiment=checksum(a.search / "complete.json"),
            plan=plan,
            summary=summary,
            observations=readings,
        ),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "models", "growth", "panel", "search", "design", "out"):
        p.add_argument(k, type=Path)
    evaluate(p.parse_args())
