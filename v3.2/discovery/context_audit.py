"""Does a value scorer beat memorizing the empirical return of a formula?

A second diagnostic keeps the public candidate fixed while changing past
libraries, sibling candidates and future sampling noise. That is a harder
task than choosing among different claims at the same time.
"""

import argparse
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

from .compass import Compass, inference, utility
from .forecast_report import auc
from .records import checksum, guard, read, write


def empirical(family, amount, train):
    # One pseudocount of the unconditional training mean. No validation labels.
    sample = defaultdict(list)
    for i in np.flatnonzero(train):
        sample[family[i]].append(amount[i])
    if not sample:
        raise ValueError("no labeled training admissions")
    avg = amount[train].mean()
    table = {n: (sum(v) + avg) / (len(v) + 1) for n, v in sample.items()}
    return np.asarray([table.get(n, avg) for n in family])


def combine(ids):
    groups = defaultdict(list)
    for i, k in ids:
        groups[k].append(i)
    return groups


def concordance(scores, target, groups, seed, between=False):
    selected = []
    clusters = set()
    counts = defaultdict(int)
    for k, items in groups.items():
        for i, j in combinations(items, 2):
            if target[i] == target[j] or (between and seed[i] == seed[j]):
                continue
            if target[i] < target[j]:
                i, j = j, i
            selected.append((i, j))
            clusters.add(k)
            counts[int(seed[i])] += 1
            counts[int(seed[j])] += 1
    methods = {}
    if selected:
        a, b = np.array(selected).T
        for name, p in scores.items():
            win = (1 + np.sign(p[a] - p[b])) / 2
            methods[name] = dict(
                accuracy=float(win.mean()),
                wins=int((win == 1).sum()),
                ties=int((win == 0.5).sum()),
                losses=int((win == 0).sum()),
            )
    return dict(groups=len(clusters), worlds=len(counts), pairs=len(selected), methods=methods)


def details(d, pred, field):
    held = d["held"]
    counts = d["counts"]
    seen = counts[:, field] >= 0
    fit = ~held & seen
    y = counts[:, field]
    unique = d["family"]
    known = np.isin(unique, unique[fit])
    ids = np.flatnonzero(held & seen)
    before = [(i, (int(d["seed"][i]), int(d["generation"][i]))) for i in ids]

    def short_key(i):
        return d["words"][i], -d["variables"][i], d["steps"][i], d["identity"][i]

    # The same formula and proof length tie even across distinct worlds.
    ordered = {k: -j for j, k in enumerate(sorted({short_key(i) for i in ids}))}
    rank = np.zeros(len(d["words"]))
    rank[ids] = [ordered[short_key(i)] for i in ids]
    scores = dict(
        short=rank,
        coverage=d["x"][:, 11],
        average=empirical(unique, (y > 0).astype(float), fit),
        immediate=pred[:, 0],
        value=np.asarray([utility(v, "cited") for v in pred]),
        withdraw=np.asarray([utility(v, "needed") for v in pred]),
    )
    results = {}
    for name, mask in (
        ("all", seen & held),
        ("seen_label", seen & held & known),
        ("unseen_label", seen & held & ~known),
    ):
        aucs = {m: auc(p[mask], y[mask] > 0) for m, p in scores.items()}
        results[name] = dict(
            n=int(mask.sum()),
            positive=int((y[mask] > 0).sum()),
            auc=aucs,
            within=concordance(scores, y, combine((i, g) for i, g in before if mask[i]), d["seed"]),
        )
    for name in ("identity", "family"):
        groups = combine((i, d[name][i]) for i in ids)
        group_by_age = combine((i, (d[name][i], int(d["generation"][i]))) for i in ids)
        results["same_" + name] = dict(
            count=concordance(scores, y, groups, d["seed"], True),
            same_age=concordance(scores, y, group_by_age, d["seed"], True),
            rate=concordance(scores, y / counts[:, 4].clip(min=1), groups, d["seed"], True),
        )
    return results


def audit(data, model):
    guard(data, model)
    net = Compass(model)
    meta = read(model / "model.json")
    if meta["training"] != checksum(data / "data.npz"):
        raise ValueError("mismatched training data")
    with np.load(data / "data.npz", allow_pickle=False) as f:
        rows = {k: np.array(f[k]) for k in f.files}
    p = np.concatenate(
        [
            inference(
                net.state, rows["x"][j : j + 512], rows["z"][j : j + 512], rows["mask"][j : j + 512]
            )
            for j in range(0, len(rows["x"]), 512)
        ]
    )
    return dict(
        model=net.identity,
        training=meta["training"],
        cited=details(rows, p, 0),
        needed=details(rows, p, 1),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "model", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    report = audit(args.data, args.model)
    write(args.out, report)
    for name in ("cited", "needed"):
        print(name, report[name]["all"]["auc"])
        print("unlabeled", report[name]["unseen_label"]["auc"])
        print("same formula", report[name]["same_identity"]["count"])
