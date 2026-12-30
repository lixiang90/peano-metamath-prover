"""Matched admission choices after a self-play refresh of the common value head."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

import numpy as np

from .dataset import load_arrays
from .decks import restore
from .estimate import select_prediction
from .ledger import checksum, read, seed_of, stop, write
from .predict import Portable
from .slates import holm, joint_counts
from .stats import paired
from .study import basis, validate_receipt


def same_policy(a, b):
    if set(a.w) != {k for k in b.w if not k.startswith("prospect.")}:
        return False
    for name in a.w:
        if name == "prior" or name.startswith(("condition.", "value.", "mix.", "interaction.")):
            continue
        if not np.array_equal(a.w[name], b.w[name]):
            return False
    return True


def choose(data, first, h0, second, h1):
    inputs = [data["x"], data["ctx"]]
    p0 = h0.lookup(data["tag"])
    p = h1.lookup(data["tag"])
    y0, z0 = first.game(*inputs, p0, data["edge"])
    y, z = second.game(*inputs, p, data["edge"])
    scaled = p[:, :, :6] + np.repeat(2.0 / (2.0 + p[:, :, 6:]), 3, -1) * (y - p[:, :, :6])
    fixed = select_prediction(data, p, y, z, 0.5)
    choices = {"solo": fixed["solo"], "joint": fixed["joint"]}
    result = {}
    for group, weight in (("background", 0.0), ("extension", 1.0)):
        old = select_prediction(data, p0, y0, z0, weight)
        new = select_prediction(data, p, y, z, weight)
        mixed = select_prediction(data, p, scaled, z, weight)
        result[group] = dict(
            choices,
            short=new["short"],
            history=new["table_mean"],
            old_table=old["table_mean"],
            previous=old["mean"],
            updated=new["mean"],
            smoothed=mixed["mean"],
            only=new["solo"],
            corrected=new["joint"],
            base=np.zeros(len(y), dtype=int),
            all=np.full(len(y), 15, dtype=int),
        )
    return result


def cases(a, name):
    pre = a.previous / name
    post = a.updated / name
    first, h0, old = Portable.load(pre)
    second, h1, new = Portable.load(post)
    if new["cycle"]["parent"] != checksum(pre / "model.json") or not same_policy(first, second):
        raise ValueError("not a pure admission change")
    if old["source"] != checksum(a.fit / name / "summary.json"):
        raise ValueError("foreign observations")
    if new["cycle"]["observations"] != checksum(a.extra / name / "summary.json"):
        raise ValueError("foreign feedback")
    info, data = load_arrays(a.data / name)
    if info["source"] != checksum(a.source / "complete.json"):
        raise ValueError("foreign questions")
    for source in (a.fit, a.extra):
        with np.load(source / name / "arrays.npz", allow_pickle=False) as train:
            if not set(train["seed"]).isdisjoint(data["seed"]):
                raise ValueError("holdout leakage")
    masks = choose(data, first, h0, second, h1)
    offset = read(basis(a.root, name) / "origin.json")["logic"]
    jobs = read(a.source / "plan.json")["jobs"]
    index = 0
    groups = {}
    for task in jobs:
        if task["name"] != name:
            continue
        stop()
        seed = task["seed"]
        validate_receipt(a.source, task, True)
        if task["feedback"]["model"] != new["cycle"]["parent"]:
            raise ValueError("different scoring policy")
        raw = read(a.source / name / str(seed) / "episode.json.gz")
        buckets = groups[seed] = defaultdict(lambda: defaultdict(Counter))
        for r, windows in zip(restore(raw["trace"]), raw["outcomes"], strict=True):
            proposals = [r["pool"][k].q.tag() for k in r["chosen"]]
            labels = [k.decode() for k in data["tag"][index]]
            if seed != data["seed"][index] or labels != proposals:
                raise ValueError("permuted trajectory")
            current = offset + len(r["history"])
            for w, table in zip(r["windows"], windows, strict=True):
                f = w["draws"]["fusion"]
                open_slots = [i for i, (code, _) in enumerate(w["batch"]) if code == "extension"]
                rng = Random(seed_of(seed, "mix", r["generation"], w["lag"]))
                marked = set(rng.sample(open_slots, f["requested"])[: f["replaced"]])
                for pos, ((code, x), row) in enumerate(zip(w["batch"], table, strict=True)):
                    component = "fusion" if pos in marked else "usual" if code == "extension" else code
                    slot = current + len(w["common"])
                    cache = {}
                    for strategy, options in masks[code].items():
                        m = int(options[index])
                        if m not in cache:
                            if m in (0, 15):
                                hit = int(row["responses"][m][0] >= 0)
                                counts = dict(n=1, win=hit)
                            else:
                                counts = joint_counts(row, m, slot)
                            cache[m] = counts
                        buckets[component][strategy].update(cache[m])
                        buckets[component + "_" + str(w["lag"])][strategy].update(cache[m])
            index += 1
    if index != len(data["seed"]):
        raise ValueError("missing history")
    return groups


def pool(all_runs, family):
    all_systems = list(all_runs)
    seeds = sorted(next(iter(all_runs.values())))
    overall = defaultdict(lambda: defaultdict(Counter))
    by_system = {n: defaultdict(lambda: defaultdict(Counter)) for n in all_systems}
    by_seed = {s: defaultdict(lambda: defaultdict(Counter)) for s in seeds}
    for name, data in all_runs.items():
        if sorted(data) != seeds:
            raise ValueError("mismatched seeds")
        for s, parts in data.items():
            for component, arms in parts.items():
                for k, t in arms.items():
                    overall[component][k].update(t)
                    by_system[name][component][k].update(t)
                    by_seed[s][component][k].update(t)
    primary = {}
    for request in family:
        scope, m1, m2 = request.split("/")

        def series(k, field="win"):
            return [by_seed[s][scope][k][field] for s in seeds]

        primary[request] = paired(series(m1, "n"), series(m1), series(m2))
    holm(primary)
    return dict(totals=overall, systems=by_system, by_seed=by_seed, primary=primary)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for n in ("root", "fit", "extra", "previous", "updated", "source", "data", "config", "out"):
        p.add_argument(n, type=Path)
    a = p.parse_args()
    design = read(a.config)
    output = {}
    for name in design["theories"]:
        output[name] = cases(a, name)
        print(name, len(output[name]))
    summary = pool(output, design["primary"])
    summary["design"] = checksum(a.config)
    summary["run"] = checksum(a.source / "complete.json")
    write(a.out, summary)
    for n, r in summary["primary"].items():
        print(n, r["n"], r["net"], r["ci"], r["holm"])
