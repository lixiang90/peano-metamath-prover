"""Allocate a fixed number of attempts before running any proof search.

The decision file reads only public problem statements, extracted axioms
and the one model per system. A separate join accounts for matched outcomes.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from time import process_time

import numpy as np

from .experiment import network
from .harness import float_array
from .ledger import checksum, guard, read, seed_of, stop, write
from .match import Table
from .slates import holm
from .stats import paired
from .study import basis
from .terms import Clause, alpha_shape


def order(space, model, table, qs, seed, portion, head=None):
    count = len(qs)
    budget = max(1, count // portion)
    k = np.arange(count)
    rng = Random(seed_of(seed, "quota"))
    random_order = list(range(count))
    rng.shuffle(random_order)
    salt = np.array([rng.random() for _ in k])
    words = np.array([q.words() for q in qs])
    heads = np.array([table.index.mask(q.goal, q.sorts).bit_count() for q in qs])
    tic = process_time()
    features = float_array([space.inspect(q).vector for q in qs])
    values = model.prospect(features)
    seconds = process_time() - tic
    ranks = dict(
        uniform=random_order,
        short=np.lexsort((salt, words)).tolist(),
        scarce=np.lexsort((salt, words, heads)).tolist(),
        model=np.lexsort((salt, -values)).tolist(),
    )
    result = dict(
        size=count,
        quota=budget,
        ranking=ranks,
        cpu=seconds,
        scores=values.tolist(),
        shapes=[alpha_shape(q, space.g.outputs) for q in qs],
    )
    if head is not None:
        from .open_head import predict

        tick = process_time()
        trained = predict(model, head, features)
        result["new_cpu"] = process_time() - tick
        result["feedback"] = trained.tolist()
        ranks["feedback"] = np.lexsort((salt, -trained)).tolist()
    return result


def rank(a):
    plans = read(a.panel / "plan.json")["systems"]
    registry = read(a.panel / "complete.json")
    if registry["plan"] != checksum(a.panel / "plan.json"):
        raise ValueError("changed panel")
    guard(
        a.panel / "public",
        a.out,
        a.models,
        *(basis(a.root, n) for n in plans),
        *([a.feedback] if a.feedback else []),
    )
    rows = {}
    for name, cfg in plans.items():
        space, net, _, meta = network(a.root, a.models, name, False)
        if space.g.info["sha"] != cfg["base"]:
            raise ValueError("wrong axioms")
        table = Table(space.g)
        spec = dict(model=checksum(a.models / name / "model.json"), problems={})
        head = None
        if a.feedback:
            from .open_head import load_head

            if cfg["config"].get("partition") != "test":
                raise ValueError("expected new sources")
            head = load_head(a.feedback, name, spec["model"])
            spec["head"] = checksum(a.feedback / name / "feedback.json")
        for seed in cfg["seeds"]:
            stop(a.out)
            source = a.panel / "public" / name / (str(seed) + ".json.gz")
            items = [Clause.read(row) for row in read(source)]
            r = order(space, net, table, items, seed, a.portion, head)
            spec["problems"][str(seed)] = dict(r, public=checksum(source))
        rows[name] = spec
    write(a.out / "ranking.json.gz", rows)
    write(
        a.out / "commit.json",
        dict(quota=a.portion, panel=registry["plan"], rows=checksum(a.out / "ranking.json.gz")),
    )
    print("committed", len(rows), "systems")


def join(a):
    plan = read(a.design)
    if checksum(a.out / "ranking.json.gz") != read(a.out / "commit.json")["rows"]:
        raise ValueError("changed choices")
    rows = read(a.out / "ranking.json.gz")
    data = read(a.source / "plan.json")
    archive = read(a.source / "complete.json")
    if checksum(a.source / "plan.json") != archive["plan"]:
        raise ValueError("different result")
    sums = defaultdict(Counter)
    systems = {n: defaultdict(Counter) for n in rows}
    by_seed = defaultdict(lambda: defaultdict(Counter))
    types = defaultdict(lambda: defaultdict(Counter))
    diversity = defaultdict(set)
    novel = defaultdict(set)
    for task in data["jobs"]:
        name, s = task["name"], str(task["seed"])
        group = rows[name]["problems"][s]
        if (
            task["job"]["public"] != group["public"]
            or task["plan"]["inputs"]["model"] != rows[name]["model"]
        ):
            raise ValueError("different goal or model")
        reference = read(a.panel / "hidden" / name / (s + ".json.gz"))["samples"]
        folder = a.source / name / s
        if checksum(folder / "receipt.json") != archive["receipts"][name][s]:
            raise ValueError("changed outcome")
        note = read(folder / "receipt.json")
        if (
            "verifier" not in note["check"]
            or checksum(folder / "answers.json.gz") != note["files"]["answers.json.gz"]
        ):
            raise ValueError("no proof record")
        observed = read(folder / "answers.json.gz")["results"]
        public = read(a.panel / "public" / name / (s + ".json.gz"))
        for strategy in plan["solvers"]:
            for selector, picks in group["ranking"].items():
                label = strategy + "_" + selector
                if sorted(picks) != list(range(group["size"])):
                    raise ValueError("incomplete rank")
                for i in picks[: group["quota"]]:
                    path, e, t, _ = observed[strategy][i][0]
                    desc = reference[i]["meta"]
                    if "parent" not in reference[i] or desc["height"] != 0:
                        raise ValueError("expected an unwitnessed proposal")
                    u = dict(
                        n=1,
                        solved=int(bool(path)),
                        expanded=e,
                        tested=t,
                        closed=int(not public[i][1]),
                        direct=int(desc["direct"]),
                        indirect_win=int(bool(path) and not desc["direct"]),
                    )
                    diversity[label].add((name, group["shapes"][i]))
                    if path:
                        novel[label].add((name, group["shapes"][i]))
                    for slot in (sums, systems[name], by_seed[s], types[desc["mode"]]):
                        slot[label].update(u)
    for k, x in sums.items():
        x.update(shapes=len(diversity[k]), solved_shapes=len(novel[k]))

    def values(k, field="solved"):
        return np.array([by_seed[s][k][field] for s in sorted(by_seed)])

    primary = {}
    for name in plan["primary"]:
        first, second = name.split("/")
        if not np.array_equal(values(first, "n"), values(second, "n")):
            raise ValueError("unmatched allocations")
        primary[name] = paired(values(first, "n"), values(first), values(second))
    holm(primary)
    result = dict(
        total=sums,
        systems=systems,
        by_mechanism=types,
        by_seed=by_seed,
        primary=primary,
        rank=checksum(a.out / "commit.json"),
        results=checksum(a.source / "complete.json"),
    )
    write(a.out / "summary.json.gz", result)
    for k, t in primary.items():
        print(k, t["n"], t["won"], t["reference"], t["ci"], t["holm"])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rank")
    for k in ("root", "models", "panel", "out"):
        r.add_argument(k, type=Path)
    r.add_argument("--portion", type=int, default=4)
    r.add_argument("--feedback", type=Path)
    check = sub.add_parser("join")
    for k in ("panel", "out", "source", "design"):
        check.add_argument(k, type=Path)
    a = p.parse_args()
    if a.cmd == "rank":
        if a.portion < 1:
            raise ValueError("nonpositive quota")
        rank(a)
    else:
        join(a)
