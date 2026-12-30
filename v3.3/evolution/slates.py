"""Aggregate four-way games with matched seed-level resampling and held-out strata."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

from .dataset import load_arrays
from .estimate import choice_scores
from .ledger import checksum, read, seed_of, stop, write
from .predict import Portable
from .stats import paired
from .study import basis, validate_receipt

POPS = ("background", "extension")


def holm(entries):
    names = sorted(entries, key=lambda k: entries[k]["flip"])
    upper = 0.0
    for i, k in enumerate(names):
        upper = max(upper, entries[k]["flip"] * (len(names) - i))
        entries[k]["holm"] = min(1.0, upper)


def score_choices(data, records, weight, pop):
    first = next(iter(records.values()))["scores"][weight]["results"][pop]
    seeds = first["seeds"]
    size = np.zeros(len(seeds), dtype=np.int64)
    wins = {k: np.zeros_like(size) for k in first["methods"]}
    systems = {}
    costs = {}
    for name, r in records.items():
        table = r["scores"][weight]["results"][pop]
        if table["seeds"] != seeds:
            raise ValueError("unpaired")
        size += table["n"]
        row = {}
        for k, s in table["methods"].items():
            wins[k] += s["wins"]
            row[k] = sum(s["wins"])
            costs.setdefault(k, Counter()).update(
                expansions=s["expansions"], tests=s["tests"], utility=sum(s["utility"])
            )
        systems[name] = dict(n=sum(table["n"]), wins=row)
    result = dict(
        n=int(size.sum()),
        seeds=seeds,
        exposure=size.tolist(),
        systems=systems,
        wins={k: int(v.sum()) for k, v in wins.items()},
        costs=costs,
        by_seed={k: v.tolist() for k, v in wins.items()},
    )
    data.setdefault(weight, {})[pop] = result
    return size, wins


def aggregate(records):
    panel = {}
    family = {}
    other = {}
    for w in ("0.0", "0.5", "1.0"):
        for idx, pop in enumerate(POPS):
            n, s = score_choices(panel, records, w, pop)
            if w == str(float(idx)):
                for ref in ("short", "table_mean", "base"):
                    target = family if ref != "base" else other
                    target[pop + "_mean_" + ref] = paired(n, s["mean"], s[ref])
            if w == "0.5":
                family[pop + "_joint_solo"] = paired(n, s["joint"], s["solo"])
                for other_method in ("last", "mean", "short", "history"):
                    other[pop + "_joint_" + other_method] = paired(n, s["joint"], s[other_method])
    holm(family)
    return dict(panel=panel, primary=family, secondary=other)


def ranking(records):
    acc = {}
    for pop in POPS:
        rows = [r["ranking"][pop] for r in records.values()]
        counts = {}
        for name in ("all", "cold", "public_unseen", "shape_unseen"):
            group = [r[name] for r in rows]
            n = sum(t["pairs"] for t in group)
            result = {}
            for method in group[0]["methods"]:
                correct = sum(t["methods"][method]["right"] for t in group)
                ties = sum(t["methods"][method]["tied"] for t in group)
                result[method] = dict(
                    correct=correct, ties=ties, accuracy=(correct + 0.5 * ties) / n if n else None
                )
            counts[name] = dict(
                n=n,
                positive=sum(t["positive"] for t in group),
                negative=sum(t["negative"] for t in group),
                methods=result,
            )
        joint = [r["joint"] for r in rows]
        total = sum(x["pairs"] for x in joint)
        edges = {k: sum(t[k] for t in joint) for k in ("positive", "negative")}
        for key in ("mse", "zero_mse"):
            edges[key] = sum(t[key] * t["pairs"] for t in joint) / total
        counts["interaction"] = dict(n=total, **edges)
        acc[pop] = counts
    return acc


def confidence(q):
    # Half credit for ties. Reuse the same bootstrap sampling unit as for wins.
    n = np.array(q["n"])
    model = 0.5 * np.array(q["model"])
    short = 0.5 * np.array(q["short"])
    return dict(
        vs_half=paired(n, model, 0.5 * n, integer=False), vs_short=paired(n, model, short, integer=False)
    )


def new_pairs(data, history, pred, prior, ref):
    keys = np.unique(data["seed"])
    index = np.searchsorted(keys, data["seed"])
    x, y = np.array(list(combinations(range(data["x"].shape[1]), 2))).T
    report = {}
    for j, pop in enumerate(POPS):
        target = data["y"][:, :, 3 * j + 1]
        diff = target[:, x] - target[:, y]
        mask = (np.abs(diff) > 0.001) & (data["valid"][:, j, None] > 0)
        for category, tag in (("public_unseen", "tag"), ("shape_unseen", "shape"), ("cold", None)):
            if tag:
                tokens = "statements" if tag == "tag" else "shapes"
                heldout = ~np.isin(data[tag], np.asarray(ref[tokens], dtype="S32"))
            else:
                heldout = history[:, :, 6 + j] < 1
            use = mask & heldout[:, x] & heldout[:, y]

            def by_seed(v):
                return np.bincount(index, weights=v.sum(1), minlength=len(keys)).astype(int).tolist()

            row = dict(n=by_seed(use))
            for method, v in (("short", -data["short"]), ("model", pred[:, :, 3 * j + 1])):
                agree = 1 + np.sign(v[:, x] - v[:, y]) * np.sign(diff)
                row[method] = by_seed(agree * use)
            if sum(row["n"]) != prior[pop][category]["pairs"]:
                raise ValueError("eligibility changed")
            report.setdefault(pop, {})[category] = row
    return report


def pair_audit(data, estimates, edge, history, reference):
    """Freeze singletons. Marginalize over 64 random within-slate shuffles of pair credits."""
    x, y = np.array(list(combinations(range(4), 2))).T
    markers = (1 << x) + (1 << y)
    p, s, z = choice_scores(history, estimates, edge, 0.5, 1.0)
    bare = s[:, x, 0] + s[:, y, 0]
    priority = 2.0 ** (-data["short"][:, x]) + 2.0 ** (-data["short"][:, y])
    result = {}
    rng = np.random.default_rng(seed_of("shuffle", reference["base"]))
    reorder = rng.random((64, len(s), len(x))).argsort(axis=-1)
    shuffled = np.take_along_axis(z[None, :, :, 0], reorder, axis=-1)
    mixed = bare[None, :, :] + shuffled
    tie = np.broadcast_to(-priority, mixed.shape)
    order = np.lexsort((tie, -mixed), axis=-1)[:, :, 0]
    choose = markers[order]
    true = np.array(reference["scores"]["0.5"]["choice"]["joint"])
    solo = np.array(reference["scores"]["0.5"]["choice"]["solo"])
    rows = np.arange(len(true))
    for k, pop in enumerate(POPS):
        counts = np.rint(data["wins"][:, k] * data["count"][:, k, None]).astype(int)
        shuf = counts[rows, choose].sum(1)
        result[pop] = dict(
            swaps=int(np.sum(true != solo)),
            slates=len(rows),
            shuffled=shuf.tolist(),
            uniform_sixths=int(counts[:, markers].sum()),
            chosen=int(counts[rows, true].sum()),
            solo=int(counts[rows, solo].sum()),
        )
    return result


def data_diagnostics(a, records):
    maps = {}
    each = {}
    combined = {}
    for name, report in records.items():
        stop()
        meta, data = load_arrays(a.data / name)
        if report["source"] != checksum(a.data / name / "summary.json") or report["model"] != checksum(
            a.models / name / "model.json"
        ):
            raise ValueError("different results")
        net, table, cfg = Portable.load(a.models / name)
        if cfg["source"] != checksum(a.fit / name / "summary.json"):
            raise ValueError("another model")
        history = table.lookup(data["tag"])
        y, z = net.game(data["x"], data["ctx"], history, data["edge"])
        new = new_pairs(data, history, y, report["ranking"], read(a.fit / name / "public.json.gz"))
        each[name] = pair_audit(data, y, z, history, report)
        for pop, cat in new.items():
            for k, row in cat.items():
                cols = maps.setdefault(pop, {}).setdefault(k, {})
                for key, v in row.items():
                    cols.setdefault(key, np.zeros(len(v), dtype=np.int64))
                    cols[key] += v
    for pop, cat in maps.items():
        combined[pop] = {k: confidence(v) for k, v in cat.items()}
    return dict(order=combined, shuffle=each)


def joint_counts(outcome, mask, offset):
    """Strong complement requires the pair, AND both citations in the same proof."""
    a, b = [i for i in range(4) if mask & (1 << i)]
    responses = outcome["responses"]
    empty = responses[0][0] >= 0
    first = responses[1 << a][0] >= 0
    second = responses[1 << b][0] >= 0
    idx = responses[mask][0]
    w = idx >= 0
    cites = 0
    if w:
        path = outcome["paths"][idx]
        cites = int(offset + a in path) + int(offset + b in path)
    complement = w and not empty and not first and not second
    return dict(
        n=1,
        win=int(w),
        base=int(empty),
        gain=int(w and not empty),
        loss=int(empty and not w),
        cites=int(cites >= 1),
        both=int(cites >= 2),
        gained_using=int(w and not empty and cites > 0),
        complementary=int(complement),
        strong=int(complement and cites == 2),
        interference=int(not w and (first or second)),
        substitute=int(w and first and second and not empty),
        interaction=int(w) - int(first) - int(second) + int(empty),
    )


def decomposition(a, records):
    """Use no training labels. Join the unique choices to stored search outcomes."""
    jobs = read(a.source / "plan.json")["jobs"]
    system = {}
    overall = {}
    arm_options = ("short", "table_mean", "mean", "solo", "joint", "last")
    for n, r in records.items():
        current = system[n] = {}
        offset0 = read(basis(a.root, n) / "origin.json")["logic"]
        step = 0
        for task in jobs:
            if task["name"] != n:
                continue
            stop()
            meta = validate_receipt(a.source, task, True)
            data = read(a.source / n / str(task["seed"]) / "episode.json.gz")
            if meta["totals"] != data["totals"]:
                raise ValueError("receipt")
            prior = 0
            for turn, rows in zip(data["trace"], data["outcomes"], strict=True):
                masks = {}
                for j, pop in enumerate(POPS):
                    selected = {}
                    for method in arm_options:
                        bucket = "0.5" if method in ("solo", "joint", "last") else str(float(j))
                        k = method if method in ("short", "table_mean", "mean") else "mixed_" + method
                        selected[k] = r["scores"][bucket]["choice"][method][step]
                    masks[pop] = selected
                for w, window in zip(turn["windows"], rows, strict=True):
                    off = offset0 + prior + len(w["common"])
                    for (pop, _), obs in zip(w["batch"], window, strict=True):
                        key = pop + "_" + str(w["lag"])
                        groups = current.setdefault(key, {})
                        cache = {}
                        for method, mask in masks[pop].items():
                            if mask not in cache:
                                cache[mask] = joint_counts(obs, mask, off)
                            groups.setdefault(method, Counter()).update(cache[mask])
                prior += len(turn["keep"])
                step += 1
        if step != len(r["scores"]["0.5"]["choice"]["joint"]):
            raise ValueError("action sequence")
        for group, by_method in current.items():
            for k, c in by_method.items():
                overall.setdefault(group, {}).setdefault(k, Counter()).update(c)
        for j, pop in enumerate(POPS):
            for label in ("short", "table_mean", "mean", "mixed_joint", "mixed_solo", "mixed_last"):
                w = "0.5" if label.startswith("mixed") else str(float(j))
                result = r["scores"][w]["results"][pop]
                original = result["methods"][label.replace("mixed_", "")]["wins"]
                measured = sum(c[label]["win"] for g, c in current.items() if g.startswith(pop + "_"))
                if sum(original) != measured:
                    raise ValueError("unaligned prospective choices")
    return dict(systems=system, overall=overall)


def run(a):
    names = read(a.source / "complete.json")["systems"]
    records = {n: read(a.scores / (n + ".json.gz")) for n in names}
    summary = aggregate(records)
    summary["ranking"] = ranking(records)
    summary["diagnostics"] = data_diagnostics(a, records)
    summary["trace"] = decomposition(a, records)
    summary["sources"] = {n: checksum(a.scores / (n + ".json.gz")) for n in names}
    for k, v in summary["primary"].items():
        print(k, v["net"], round(v["delta"] * 100, 3), v["ci"], v["holm"])
    for k, v in summary["ranking"].items():
        print(k, v["public_unseen"])
    write(a.out, summary)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("root", "fit", "source", "data", "models", "scores", "out"):
        p.add_argument(name, type=Path)
    run(p.parse_args())
