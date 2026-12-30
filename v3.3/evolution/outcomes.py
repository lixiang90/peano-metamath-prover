"""Join labels to sealed search results only after every algorithm has finished."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from .experiment import cohort
from .ledger import checksum, read, stop, write
from .panel import validate
from .stats import paired
from .study import basis
from .synthesis import action_count
from .terms import Clause


def combine(pairs):
    result = {}
    for label, c in pairs:
        result.setdefault(label, Counter()).update(c)
    return result


def strata(meta, cutoff):
    yield "all"
    yield "mode_" + meta["mode"]
    if not meta["direct"]:
        yield "indirect"
    if meta["height"] >= cutoff:
        yield "deep"
    if meta["newshape"]:
        yield "novelShape"
    if not meta["premises"]:
        yield "closed"
    elif meta["premises"] >= 2:
        yield "multi"


def gather(a):
    search = a.run
    program = read(a.panel / "plan.json")
    registry = read(a.panel / "complete.json")
    if checksum(a.panel / "plan.json") != registry["plan"]:
        raise ValueError("panel mismatch")
    edges = defaultdict(dict)
    by_group = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    by_arm = defaultdict(lambda: defaultdict(Counter))
    shared = {}
    archive = {}
    all_results = []
    arms = {}
    receipts = {}
    for task, meta in cohort(search, "search"):
        stop()
        n, s = task["name"], str(task["seed"])
        conf = program["systems"][n]
        if n not in archive:
            if registry["systems"][n] != checksum(a.panel / n / "panel.json") or conf[
                "growth"
            ] != checksum(a.growth / "complete.json"):
                raise ValueError("unrelated source")
            archive[n] = validate(a.panel, n, conf)
            b = read(basis(a.root, n) / "origin.json")
            if b["sha"] != conf["base"]:
                raise ValueError("different library")
            receipts[n] = dict(origin=b["sha"], axioms=b["logic"], pilot=conf["pilot"])
        if conf["pilot"] != task["plan"]["pilot"]:
            raise ValueError("mixed trial")
        if not conf["pilot"] and "verifier" not in meta["check"]:
            raise ValueError("missing certificate")
        if task["job"]["public"] != archive[n]["files"][s]["public"]:
            raise ValueError("different questions")
        if task["job"]["knowledge"] != checksum(a.growth / n / s / "libraries.json.gz"):
            raise ValueError("altered library")
        grow = read(a.growth / n / s / "receipt.json")
        if grow.get("shared"):
            if n in shared:
                if shared[n] != task["job"]["knowledge"]:
                    raise ValueError("different shared library")
            else:
                shared[n] = task["job"]["knowledge"]
                for method, r in grow["counts"].items():
                    by_arm[n][method].update(r)
        else:
            for method, r in grow["counts"].items():
                by_arm[n][method].update(r)
        info = read(a.panel / "hidden" / n / (s + ".json.gz"))
        public = read(a.panel / "public" / n / (s + ".json.gz"))
        result = read(search / n / s / "answers.json.gz")
        if not arms:
            arms = task["plan"]["arms"]
        if set(result["results"]) != set(arms) or arms != task["plan"]["arms"]:
            raise ValueError("changed arms")
        if len(public) != len(info["samples"]):
            raise ValueError("query count")
        count = receipts[n]["axioms"]
        labels = result["labels"]
        if s in edges[n]:
            raise ValueError("repeated seed")
        costs = {}
        for k in arms:
            obs = meta["stats"][k]
            costs[k] = obs
            rows = result["results"][k]
            if len(rows) != len(public) or sum(bool(row[0][0]) for row in rows) != obs["solved"]:
                raise ValueError("missing search")
        edges[n][s] = costs
        record = dict(name=n, seed=int(s), samples=[])
        for j, (x, item) in enumerate(zip(public, info["samples"], strict=True)):
            tag = item["meta"]
            if Clause.read(x).tag() != tag["tag"]:
                raise ValueError("query mismatch")
            cases = list(strata(tag, conf["config"]["hard"]))
            outcomes = {}
            for label in arms:
                answer, mask = result["results"][label][j]
                path, expanded, tries, status = answer
                if bool(path) != bool(labels[label][j]):
                    raise ValueError("inconsistent proof record")
                citations = {i for i in path if i >= count}
                outcomes[label] = [
                    int(bool(path)),
                    int(bool(citations)),
                    int(len(citations) >= 2),
                    action_count(path),
                    expanded,
                    tries,
                ]
            for arm, vals in outcomes.items():
                w, c, m, z, e, t = vals
                ref = outcomes[getattr(a, "reference", "base")][0]
                cell = dict(
                    n=1,
                    solved=w,
                    uses=c,
                    two=m,
                    actions=z,
                    expanded=e,
                    tested=t,
                    improved=int(w and not ref),
                    lost=int(ref and not w),
                )
                for case in cases:
                    by_group[case][n][arm].update(cell)
            record["samples"].append(dict(strata=cases, results=[outcomes[k][0] for k in arms]))
        all_results.append(record)
    if any(set(s) != set(registry["systems"].keys()) for s in (archive, receipts)):
        raise ValueError("missing system")
    for n, batches in edges.items():
        if set(batches) != set(archive[n]["files"]):
            raise ValueError("missing trials")
    totals = {}
    for k, by_name in by_group.items():
        totals[k] = combine((arm, c) for label in by_name.values() for arm, c in label.items())
    for n, table in edges.items():
        for row in table.values():
            for k, stats in row.items():
                part = {
                    p: x
                    for p, x in stats.items()
                    if p not in ("queries", "solved", "tested", "expanded")
                }
                by_group["all"][n][k].update(part)
                totals["all"][k].update(part)
    return dict(
        origin=receipts,
        arms=arms,
        library=by_arm,
        overall=totals,
        systems=by_group,
        samples=all_results,
        run=checksum(search / "complete.json"),
        panel=checksum(a.panel / "complete.json"),
    )


def matrix(summary, subset, systems=None):
    tab = {}
    for record in summary["samples"]:
        if systems and record["name"] not in systems:
            continue
        seq = tab.setdefault(record["seed"], np.zeros(len(summary["arms"]) + 1, dtype=np.int64))
        for row in record["samples"]:
            if subset in row["strata"]:
                seq[0] += 1
                seq[1:] += row["results"]
    x = np.stack([tab[k] for k in sorted(tab)]).T
    return x[0], dict(zip(summary.get("field_order", summary["arms"]), x[1:], strict=True))


def contrasts(summary, comparisons, strata_to_report):
    results = {}
    for group in strata_to_report:
        pop, scores = matrix(summary, group)
        cases = {}
        for entry in comparisons:
            high, low = entry.split("/")
            cases[entry] = paired(pop, scores[high], scores[low])
        results[group] = cases
    return results


def run(a):
    out = gather(a)
    if getattr(a, "reference", "base") != "base":
        out["reference"] = a.reference
    out["contrasts"] = contrasts(out, a.compare, a.by)
    if "all" in out["contrasts"]:
        from .slates import holm

        holm(out["contrasts"]["all"])
    out["field_order"] = list(out["arms"])
    for label, row in out["overall"]["all"].items():
        print(
            label,
            row["solved"],
            "/",
            row["n"],
            row["improved"],
            -row["lost"],
            "used",
            row["uses"],
            row["two"],
            "ms",
            round(1000 * row["cpu"] / row["n"], 2),
        )
    for label, t in out["contrasts"].get("all", {}).items():
        print(label, t)
    write(a.out, out)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "growth", "panel", "run", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--compare", nargs="+", default=["joint/short", "joint/solo", "base_dynamic/base"])
    p.add_argument("--reference", default="base")
    p.add_argument("--by", nargs="+", default=["all"])
    run(p.parse_args())
