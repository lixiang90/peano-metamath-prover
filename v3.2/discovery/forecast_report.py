"""Held-out trajectory diagnostics; all value comparisons use actual admissions."""

import argparse
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np

from .compass import Compass, inference, utility
from .records import checksum, guard, read, write


def auc(scores, labels):
    """Binary concordance with half credit for ties."""
    keep = np.asarray(labels, dtype=bool)
    if not keep.any() or keep.all():
        return None
    neg = np.sort(scores[~keep])
    count = np.searchsorted(neg, scores[keep], side="left") + np.searchsorted(
        neg, scores[keep], side="right"
    )
    return float(count.mean() / (2 * len(neg)))


def pairwise(score, reward, groups):
    pairs = []
    cases = []
    rank = []
    for ids in groups.values():
        if len(ids) < 2 or len(set(reward[ids])) == 1:
            continue
        best = max(reward[ids])
        selected = max(ids, key=lambda i: score[i])
        cases.append(reward[selected])
        rank.append(reward[selected] / best if best > 0 else 0)
        for i, j in combinations(ids, 2):
            if reward[i] != reward[j]:
                pairs.append(
                    (np.sign(score[i] - score[j]) * np.sign(reward[i] - reward[j]) + 1) / 2
                )
    return dict(
        pairs=len(pairs),
        choices=len(cases),
        accuracy=float(np.mean(pairs)) if pairs else None,
        top_total=int(sum(cases)),
        normalized=float(np.mean(rank)) if cases else None,
    )


def diagnostics(data, pred):
    held = data["held"]
    fit = ~held
    y = data["y"]
    counts = data["counts"]
    # The exact short-form tie break, including the stable statement ID.
    order = sorted(
        range(len(held)),
        key=lambda i: (
            data["words"][i],
            -data["variables"][i],
            data["steps"][i],
            data["identity"][i],
        ),
    )
    short = -np.argsort(order).astype(float)
    scores = {
        "short": short,
        **{
            mode: np.asarray([utility(z, mode) for z in pred])
            for mode in ("immediate", "cited", "needed", "peer", "delayed")
        },
    }
    subsets = {
        "all": held,
        "lottery": held & data["lottery"],
        "unlabeled_family": held & ~np.isin(data["family"], data["family"][fit & (y[:, 1] >= 0)]),
        "unseen_family": held & ~np.isin(data["family"], data["family"][fit]),
        "unseen_shape": held & ~np.isin(data["shape"], data["shape"][fit]),
    }
    out = {}
    for name, subset in subsets.items():
        metrics = {}
        for outcome, j in (
            ("cited", 0),
            ("needed", 1),
            ("later", 2),
            ("descendant", 3),
            ("peer", 5),
        ):
            mask = subset & (counts[:, j] >= 0)
            groups = defaultdict(list)
            for i in np.flatnonzero(mask):
                groups[int(data["seed"][i]), int(data["generation"][i])].append(i)
            reward = counts[:, j]
            values = {}
            for mode, score in scores.items():
                values[mode] = dict(
                    auc=auc(score[mask], reward[mask] > 0), **pairwise(score, reward, groups)
                )
            metrics[outcome] = dict(
                n=int(mask.sum()),
                positive=int((reward[mask] > 0).sum()),
                worlds=len(set(data["seed"][mask])),
                methods=values,
            )
        out[name] = metrics
    return out


def run(a):
    guard(a.data, a.model, a.out)
    source = a.data / "data.npz"
    model = Compass(a.model)
    meta = read(a.model / "model.json")
    if checksum(source) != meta["training"]:
        raise ValueError("wrong model/table")
    with np.load(source, allow_pickle=False) as src:
        data = {k: np.array(src[k]) for k in src.files}
    pred = np.concatenate(
        [
            inference(
                model.state,
                data["x"][j : j + 512],
                data["z"][j : j + 512],
                data["mask"][j : j + 512],
            )
            for j in range(0, len(data["x"]), 512)
        ]
    )
    result = diagnostics(data, pred)
    y = data["y"][data["held"], 0]
    now = pred[data["held"], 0]
    immediate = dict(n=len(y), auc=auc(now, y), brier=float(np.mean((y - now) ** 2)))
    write(
        a.out,
        dict(model=model.identity, table=meta["training"], immediate=immediate, validation=result),
    )
    print(immediate)
    for k, v in result["all"].items():
        print(
            k,
            v["n"],
            v["positive"],
            {
                m: [round(x.get(n) or 0, 3) for n in ("auc", "accuracy", "top_total")]
                for m, x in v["methods"].items()
            },
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("data", "model", "out"):
        p.add_argument(k, type=Path)
    run(p.parse_args())
