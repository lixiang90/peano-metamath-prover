"""Inspect learning-free proof and budget invariants along each discovery history.

Uses no benchmark results. A citation and a transitive ancestor count once per
distinct freshly proved target. Neither implies causal necessity.
"""

import argparse
from collections import Counter, defaultdict
from math import exp, log
from pathlib import Path

from .core import Claim
from .horizon import World, label, rank, read_world, select
from .records import check_time, checksum, guard, key, read, write
from .surface import undirected
from .time_data import skeleton
from .vintage import history

SEARCH = ("queries", "pops", "finite_nodes")


def counting(c):
    """Number of classes, inverse concentration and entropy effective count."""
    n = sum(c.values())
    if not n:
        return dict(total=0, unique=0, effective=0, inverse=0, top_share=0)
    return dict(
        total=n,
        unique=len(c),
        effective=exp(-sum((x / n) * log(x / n) for x in c.values() if x)),
        inverse=n * n / sum(x * x for x in c.values()),
        top_share=max(c.values()) / n,
    )


def initial_exposure(events):
    seen, mature, shapes = set(), set(), set()
    for root in events:
        for path in sorted(root.glob("*/report.json")):
            from .delayed import load_events
            from .peers import validation

            if validation(read(path)["seed"]):
                continue
            for g in load_events(path.parent):
                for r in g["pool"]:
                    q = Claim.read(r["q"])
                    seen.add(undirected(q))
                    shapes.add(skeleton(q))
                for r in g["records"]:
                    if r["mature"]:
                        mature.add(undirected(Claim.read(r["q"])))
    return seen, mature, shapes


def amounts(g, spec, ag):
    search = sum(g["search"].get(k, 0) for k in SEARCH)
    screen = sum(g["screening"].get(k, 0) for k in SEARCH)
    if (
        not g["attempted"] <= g["committed"] <= spec.budget * spec.graphs
        or len(g["kept"]) > spec.quota
        or spec.search_limit
        and search > spec.search_limit
        or spec.screen_limit
        and screen > spec.screen_limit
    ):
        raise ValueError("exploration limit exceeded")
    actual = sum(
        details.get("random", details.get("attempts", 0))
        for graph in g["reports"]
        for details in graph
    )
    allowance = spec.samples * spec.graphs
    if actual > allowance or (spec.generator != "mixed" and actual != allowance):
        raise ValueError("inconsistent random generation budget")
    if g["search_cut"] != (g["outcomes"].get("budget", 0) == 1):
        raise ValueError("unreported interruption")
    complete = g["attempted"] - int(g["search_cut"])
    ag.update(
        search=search,
        screen=screen,
        draws=actual,
        draw_cap=allowance,
        committed=g["committed"],
        attempted=g["attempted"],
        finished=complete,
        structural=g["outcomes"].get("structural", 0),
        added=len(g["kept"]),
        solved=g["solved"],
        trials=g["trials"],
        public=g["hypotheses"],
        added_bytes=g["added_bytes"],
        cut=int(g["search_cut"]),
        screen_cut=int(g["screen_cut"]),
    )
    ag.update(
        {
            "cpu_" + k: g["seconds"].get("cpu_" + k, 0)
            for k in ("generate", "infer", "solve", "screen", "without_checks")
        }
    )
    ag.update(
        verify_seconds=g["seconds"]["verify_proposals"] + g["seconds"]["verify_snapshot_and_log"]
    )


def inspect(path, initial, training, distributions):
    info = read_world(path)
    spec = World(**info["spec"])
    rounds, _ = history(path, initial)
    seen, mature, shapes = training
    first = set()
    completed = set()
    ancestors = {}
    depth = {}
    birth = {}
    citations = Counter()
    indirect = Counter()
    c = Counter()
    admitted = []
    trace = []
    horizon = spec.generations
    pool_key = None
    for g, r in zip(info["rounds"], rounds, strict=True):
        check_time()
        j = g["generation"]
        local = Counter()
        amounts(g, spec, local)
        records = r["records"]
        pool = r["pool"]
        pool_labels = [u["id"] for u in pool]
        scores = {u["id"]: u["prediction"] for u in pool if "prediction" in u}
        if j == 1:
            pool_key = key(pool_labels)
        if spec.graphs == 1:
            # Multi-graph pools intentionally do not store duplicate incidence.
            reconstructed = select([pool], spec, g["seed"], scores)
            if [u["id"] for u in reconstructed[: len(records)]] != [
                u["id"] for u in records
            ] or len(reconstructed) != g["committed"]:
                raise ValueError("recorded proposal order is not reproducible")
        if g["ranking"] != rank(records, spec, g["seed"], scores):
            raise ValueError("recorded admission order is not reproducible")
        rows = {label(u): u for u in records}
        for index, u in enumerate(records):
            if u["mode"] == "budget":
                if index != len(records) - 1 or u["steps"]:
                    raise ValueError("invalid interrupted attempt")
                continue
            q = Claim.read(u["q"])
            local["words_attempted"] += q.words()
            distributions["goals"][undirected(q)] += 1
            distributions["goal_shapes"][skeleton(q)] += 1
            if u["id"] in completed:
                continue
            completed.add(u["id"])
            local["fresh"] += 1
            if not u["steps"] or u["mode"] == "direct":
                continue
            local["fresh_proofs"] += 1
            deps = set(u["steps"]) & birth.keys()
            local["direct_reuse"] += bool(deps)
            local["reusing_late"] += any(j - birth[p] >= 2 for p in deps)
            upstream = {p for n in deps for p in ancestors[n]} - deps
            local["indirect_reuse"] += bool(upstream)
            citations.update(deps)
            indirect.update(upstream)
            for p in deps:
                if p not in first:
                    if j - birth[p] >= 2:
                        local["first_late"] += 1
                    first.add(p)
        for n in g["kept"]:
            row = rows[n]
            q = Claim.read(row["q"])
            k = undirected(q)
            shape = skeleton(q)
            deps = set(row["steps"]) & birth.keys()
            depth[n] = 1 + max((depth[p] for p in deps), default=0)
            ancestors[n] = deps | {x for p in deps for x in ancestors[p]}
            birth[n] = j
            local.update(
                reusing_in_shelf=int(bool(deps)),
                words_kept=q.words(),
                outside_fit_pool=int(k not in seen),
                outside_fit_labels=int(k not in mature),
                outside_fit_shapes=int(shape not in shapes),
                depth_sum=depth[n],
            )
            distributions["names"][n] += 1
            distributions["families"][k] += 1
            distributions["shapes"][shape] += 1
            admitted.append(
                dict(
                    name=n,
                    generation=j,
                    statement=q.public(),
                    words=q.words(),
                    first_opportunity=j < horizon,
                    full_window=j + 2 <= horizon,
                    depth=depth[n],
                    parents=sorted(deps),
                    steps=len(row["steps"]),
                    new_formula=k not in seen,
                    new_shape=shape not in shapes,
                    new_label=k not in mature,
                    prediction=scores.get(row["id"]),
                )
            )
        c.update(local)
        trace.append(dict(generation=j, **local, max_depth=max(depth.values(), default=0)))
    for item in admitted:
        n = item["name"]
        item.update(citations=citations[n], ancestor_only=indirect[n])
        c.update(
            with_opportunity=int(item["first_opportunity"]),
            full_window=int(item["full_window"]),
            cited_any=int(bool(citations[n])),
            indirect_only=int(not citations[n] and bool(indirect[n])),
            new_cited=int(bool(item["new_formula"] and citations[n])),
        )
    c.update(max_depth=max(depth.values(), default=0))
    return dict(
        seed=spec.seed,
        name=spec.name,
        config=spec.config,
        model=info["model"],
        origin=info["origin"],
        trajectory=checksum(path / "world.json"),
        seconds=info["seconds"],
        first_pool=pool_key,
        stats=c,
        trace=trace,
        discoveries=admitted,
    )


def run(a):
    guard(a.initial, a.out, *a.runs, *a.events)
    exposure = initial_exposure(a.events)
    reports = defaultdict(dict)
    distributions = defaultdict(lambda: defaultdict(Counter))
    totals = defaultdict(Counter)
    start = {}
    model = {}
    by_gen = defaultdict(lambda: defaultdict(Counter))
    for root in a.runs:
        expected = read(root / "plan.json")
        if {r["name"] for r in expected} != {p.parent.name for p in root.glob("*/world.json")}:
            raise ValueError("unreported world")
        for spec in expected:
            path = root / spec["name"]
            if read(path / "world.json")["spec"] != spec:
                raise ValueError("world does not match registered plan")
            arm = spec["name"].split("_", 1)[1]
            result = inspect(path, a.initial, exposure, distributions[arm])
            seed = result["seed"]
            if start.setdefault(seed, result["first_pool"]) != result["first_pool"]:
                raise ValueError("different initial public pools")
            if model.setdefault(spec["config"], result["model"]) != result["model"]:
                raise ValueError("changed weights within a configuration")
            if seed in reports[arm]:
                raise ValueError("duplicate policy trajectory")
            reports[arm][seed] = result
            totals[arm].update(result["stats"])
            for g in result["trace"]:
                by_gen[arm][g["generation"]].update(
                    {k: v for k, v in g.items() if k != "generation"}
                )
    if any(set(v) != set(start) for v in reports.values()):
        raise ValueError("incomplete paired trajectories")
    divers = {m: {k: counting(c) for k, c in row.items()} for m, row in distributions.items()}
    write(
        a.out,
        dict(
            origin=checksum(a.initial),
            models=model,
            seeds=sorted(start),
            train_exposure=list(map(len, exposure)),
            totals=totals,
            diversity=divers,
            generations=by_gen,
            worlds=reports,
        ),
    )
    print("paired seed count", len(start))
    for arm, z in totals.items():
        print(
            arm,
            z["draws"],
            z["finished"],
            z["added"],
            z["direct_reuse"],
            divers[arm].get("families", {}).get("unique", 0),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("initial", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("runs", nargs="+", type=Path)
    p.add_argument("--events", type=Path, nargs="+", required=True)
    run(p.parse_args())
