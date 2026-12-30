"""Post-hoc sensitivity checks on frozen rankings with common eligibility filters."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from .ledger import checksum, read, stop, write
from .slates import holm
from .stats import paired
from .synthesis import action_count
from .terms import Clause


def scores(data, names, observed, visible, order, screen):
    size = order["size"]
    count = order["quota"]
    public = [Clause.read(item) for item in visible]
    if size != len(data) or size != len(visible):
        raise ValueError("wrong group size")
    eligible = set()
    for i, t in enumerate(data):
        meta = t["meta"]
        if public[i].tag() != meta["tag"]:
            raise ValueError("query mismatch")
        if screen == "all":
            pass
        elif meta["direct"]:
            continue
        elif screen == "shape" and not meta["newshape"]:
            continue
        elif screen == "closed" and meta["premises"]:
            continue
        elif screen == "conditional" and not meta["premises"]:
            continue
        elif screen == "erase" and meta["mode"] != "erase":
            continue
        elif screen == "abstract" and meta["mode"] != "abstract":
            continue
        eligible.add(i)
    quota = min(len(eligible), count)
    if screen in ("erase", "abstract", "closed", "conditional"):
        quota = min(quota, max(1, len(eligible) // 4))
    result = {}
    for method in names:
        for selector, ids in order["ranking"].items():
            label = method + "_" + selector
            batch = [i for i in ids if i in eligible][:quota]
            if len(batch) != quota:
                raise ValueError("unequal budgets")
            stats = Counter(n=quota, possible=len(eligible))
            for i in batch:
                (path, e, t, _), mask = observed[method][i]
                valid = all(-j - 1 in path for j in range(len(public[i].premises)))
                stats.update(
                    solved=int(bool(path)),
                    complete=int(bool(path) and valid),
                    expanded=e,
                    tested=t,
                    actions=action_count(path),
                )
            result[label] = stats
    return result


def analyze(a):
    study = read(a.ranks / "commit.json")
    if (
        checksum(a.ranks / "ranking.json.gz") != study["rows"]
        or checksum(a.panel / "plan.json") != study["panel"]
    ):
        raise ValueError("changed selection")
    ranking = read(a.ranks / "ranking.json.gz")
    result = read(a.ranks / "summary.json.gz")
    if result["results"] != checksum(a.search / "complete.json"):
        raise ValueError("different search")
    program = read(a.design)
    groups = ["all", "indirect", "shape", "closed", "conditional", "erase", "abstract"]
    cases = {g: defaultdict(lambda: defaultdict(Counter)) for g in groups}
    outputs = {g: defaultdict(Counter) for g in groups}
    by_system = {g: defaultdict(lambda: defaultdict(Counter)) for g in groups}
    archive = read(a.search / "complete.json")
    for n, r in ranking.items():
        state = read(a.panel / n / "panel.json")
        for s, rows in r["problems"].items():
            stop()
            folder = a.search / n / s
            source = a.panel / "public" / n / (s + ".json.gz")
            hidden = a.panel / "hidden" / n / (s + ".json.gz")
            if (
                archive["receipts"][n][s] != checksum(folder / "receipt.json")
                or read(folder / "receipt.json")["files"]["answers.json.gz"]
                != checksum(folder / "answers.json.gz")
                or checksum(source) != rows["public"]
                or state["files"][s]["hidden"] != checksum(hidden)
            ):
                raise ValueError("changed assignment")
            items = read(hidden)["samples"]
            observed = read(folder / "answers.json.gz")["results"]
            visible = read(source)
            for group in groups:
                obs = scores(items, program["solvers"], observed, visible, rows, group)
                for k, stats in obs.items():
                    cases[group][s][k].update(stats)
                    outputs[group][k].update(stats)
                    by_system[group][n][k].update(stats)
    for label, item in outputs["all"].items():
        if any(item[k] != result["total"][label][k] for k in ("solved", "n", "expanded", "tested")):
            raise ValueError("original ranking failed to reproduce")
    tests = {}
    for group, rows in cases.items():

        def series(method, field):
            return np.array([rows[s][method][field] for s in sorted(rows)])

        tests[group] = {}
        for label in program["primary"]:
            a1, a2 = label.split("/")
            if not np.array_equal(series(a1, "n"), series(a2, "n")):
                raise ValueError("unequal case counts")
            tests[group][label] = paired(series(a1, "n"), series(a1, "solved"), series(a2, "solved"))
        if all(t.get("n") for t in tests[group].values()):
            holm(tests[group])
        print(
            group,
            outputs[group]["policy_model"]["n"],
            [
                (k, outputs[group]["policy_" + k]["solved"], outputs[group]["policy_" + k]["complete"])
                for k in ("model", "uniform", "short", "scarce")
            ],
        )
    write(
        a.out,
        dict(
            total=outputs,
            by_seed=cases,
            systems=by_system,
            comparisons=tests,
            inputs=checksum(a.ranks / "summary.json.gz"),
        ),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for n in ("panel", "search", "ranks", "design", "out"):
        p.add_argument(n, type=Path)
    analyze(p.parse_args())
