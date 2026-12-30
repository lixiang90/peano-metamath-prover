"""Unseen histories: compare forecasts and actual choices in complete games."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np

from .dataset import load_arrays
from .ledger import checksum, guard, read, stop, write
from .predict import Portable
from .signals import NITEM
from .stats import auc, paired


def choice_scores(h, single, pairs, weight, correction):
    """Three knowledge values and two-body departures, using no target data."""
    if not 0 <= weight <= 1:
        raise ValueError("invalid distribution mix")
    mix = np.array([1.0 - weight, weight], dtype=np.float32)
    prior = h[..., :NITEM].reshape(*h.shape[:-1], 2, 3)
    y = single.reshape(*single.shape[:-1], 2, 3)
    z = pairs.reshape(*pairs.shape[:-1], 2, 2)
    return (
        prior.swapaxes(-1, -2) @ mix,
        y.swapaxes(-1, -2) @ mix,
        correction * (z.swapaxes(-1, -2) @ mix),
    )


def select_prediction(data, prior, pred, edge, mix, correction=1.0):
    short = data["short"]
    pairs = np.array(list(combinations(range(short.shape[1]), 2)))
    x, y = pairs.T
    masks = (1 << x) + (1 << y)
    p, s, z = choice_scores(prior, pred, edge, mix, correction)

    def totals(score):
        return score[:, x] + score[:, y]

    tie = totals(2.0 ** (-short))
    choices = {
        "short": tie,
        "history": totals(p[:, :, 0]),
        "table_mean": totals(p[:, :, 1]),
        "solo": totals(s[:, :, 0]),
        "mean": totals(s[:, :, 1]),
        "last": totals(s[:, :, 2]),
    }
    choices["joint"] = choices["solo"] + z[:, :, 0]
    choices["combined"] = choices["solo"] + 0.5 * (z[:, :, 0] + z[:, :, 1])
    return {k: masks[np.lexsort((-tie, -v), axis=1)[:, 0]] for k, v in choices.items()}


def decisions(data, selection):
    """Record exact action choices and measured answers by episode and population."""
    result = {}
    rows = np.arange(len(data["seed"]))
    seeds = np.unique(data["seed"])
    sid = np.searchsorted(seeds, data["seed"])
    cols = np.arange(data["wins"].shape[-1])
    allowed = cols[[int(i).bit_count() == 2 for i in cols]]

    def aggregate(a):
        return np.bincount(sid, weights=a, minlength=len(seeds))

    for idx, pop in enumerate(("background", "extension")):
        counts = data["count"][:, idx]
        win_counts = np.rint(data["wins"][:, idx, :] * counts[:, None]).astype(int)
        costs = data["cost"][:, idx]
        best = allowed[np.argmax(win_counts[:, allowed], axis=1)]
        table = dict(n=aggregate(counts).astype(int).tolist(), seeds=seeds.tolist(), methods={})
        groups = dict(selection, base=0, all=cols[-1], best_in_hindsight=best)
        for name, mask in groups.items():
            w = win_counts[rows, mask]
            utility = data["u"][rows, idx, mask] * counts
            work = costs[rows, mask, :]
            table["methods"][name] = dict(
                wins=aggregate(w).astype(int).tolist(),
                utility=aggregate(utility).tolist(),
                expansions=int(work[:, 0].sum()),
                tests=int(work[:, 1].sum()),
            )
        result[pop] = table
    return result


def accuracy(data, prior, pred, edge, public):
    """Same-round comparisons between items. Include cold and unexposed pairs."""
    x, y = np.array(list(combinations(range(pred.shape[1]), 2))).T
    never = np.logical_not(np.isin(data["tag"], np.array(public["statements"], dtype="S32")))
    newshape = np.logical_not(np.isin(data["shape"], np.array(public["shapes"], dtype="S32")))
    out = {}
    for i, scope in enumerate(("background", "extension")):
        index = 3 * i + 1
        target = data["y"][:, :, index]
        scores = {"short": -data["short"], "history": prior[:, :, index], "model": pred[:, :, index]}
        typed = prior[:, :, NITEM + i] < 1
        res = {}
        for name, filtering in (
            ("all", np.ones_like(never)),
            ("cold", typed),
            ("public_unseen", never),
            ("shape_unseen", newshape),
        ):
            keep = filtering & (data["valid"][:, i, None] > 0)
            # Only count non-negligible differences. A tiny work change alone
            # does not establish a strict preference between two theorems.
            diff = target[:, x] - target[:, y]
            eligible = keep[:, x] & keep[:, y] & (np.abs(diff) > 0.001)
            row = dict(
                records=int(keep.sum()),
                pairs=int(eligible.sum()),
                positive=int((target[keep] > 0.001).sum()),
                negative=int((target[keep] < -0.001).sum()),
                methods={},
            )
            for k, v in scores.items():
                delta = v[:, x] - v[:, y]
                correct = np.sign(diff[eligible]) * np.sign(delta[eligible])
                row["methods"][k] = dict(
                    mse=float(np.mean((v[keep] - target[keep]) ** 2))
                    if k != "short" and keep.any()
                    else None,
                    auc=auc(target[keep] > 0.001, v[keep]),
                    right=int((correct > 0).sum()),
                    tied=int((correct == 0).sum()),
                    agreement=float((correct.mean() + 1) * 0.5) if correct.size else None,
                )
            res[name] = row
        z = data["z"][:, :, 2 * i]
        k = data["valid"][:, i] > 0
        r = edge[:, :, 2 * i]
        res["joint"] = dict(
            pairs=int(k.sum() * z.shape[1]),
            positive=int((z[k] > 0.001).sum()),
            negative=int((z[k] < -0.001).sum()),
            mse=float(((z[k] - r[k]) ** 2).mean()),
            zero_mse=float((z[k] ** 2).mean()),
            positive_auc=auc(z[k] > 0.001, r[k]),
            negative_auc=auc(z[k] < -0.001, -r[k]),
        )
        out[scope] = res
    return out


def retrieve(data, runtime):
    result = []
    ranks = []
    for j in range(0, len(data["qi"]), 512):
        s = slice(j, j + 512)
        y = runtime.compare(data["qx"][s], data["x"][data["qi"][s]], data["qr"][s])
        result.append(runtime.events(y))
    for j in range(0, len(data["am"]), 512):
        s = slice(j, j + 512)
        moves = data["am"][s]
        y = runtime.compare(data["aq"][s], data["av"][moves.clip(min=0)], data["ar"][s])[:, :, 3]
        y[moves < 0] = -np.inf
        ranks.append(
            np.stack(((moves >= 0).sum(1), (y > y[:, :1]).sum(1), (y == y[:, :1]).sum(1)), axis=1)
        )
    score = np.vstack(result)
    rank = np.vstack(ranks)
    stats = {}
    for i, label in enumerate(("background", "extension")):
        ix = data["qt"][:, 0] == i
        reports = {}
        for j, n in enumerate(("gain", "harm", "cited")):
            truth = data["qy"][ix, :, j]
            reports[n] = dict(
                positive=int((truth > 0).sum()), n=int(truth.size), auc=auc(truth > 0, score[ix, :, j])
            )
        stats[label] = reports
    stats["policy"] = dict(
        n=len(rank),
        chance=float((1 / rank[:, 0]).mean()),
        top1=float(((rank[:, 1] == 0) / rank[:, 2]).mean()),
    )
    return stats


def contrasts(rows, main, baseline):
    return {
        pop: paired(r["n"], r["methods"][main]["wins"], r["methods"][baseline]["wins"])
        for pop, r in rows.items()
    }


def evaluate(training, target, model, pilot=False, weights=(0, 0.25, 0.5, 0.75, 1.0)):
    meta, data = load_arrays(target, require=not pilot)
    src = read(training / "summary.json")
    runtime, rates, config = Portable.load(model, allow_pilot=pilot)
    if (
        config["source"] != checksum(training / "summary.json")
        or meta["base"] != config["base"]
        or meta["system"] != config["theory"]
        or src["public"] != checksum(training / "public.json.gz")
    ):
        raise ValueError("different theories or observations")
    if not pilot:
        with np.load(training / "arrays.npz", allow_pickle=False) as a:
            if not set(a["seed"]).isdisjoint(data["seed"]):
                raise ValueError("same history used twice")
    h = rates.lookup(data["tag"])
    y, z = runtime.game(data["x"], data["ctx"], h, data["edge"])
    scores = {}
    for w in weights:
        pick = select_prediction(data, h, y, z, w)
        table = decisions(data, pick)
        scores[str(float(w))] = dict(results=table, choice={k: v.tolist() for k, v in pick.items()})
    return dict(
        base=config["base"],
        model=checksum(model / "model.json"),
        source=checksum(target / "summary.json"),
        ranking=accuracy(data, h, y, z, read(training / "public.json.gz")),
        retrieval=retrieve(data, runtime),
        scores=scores,
    )


def display(name, report):
    print(name)
    print("top1", report["retrieval"]["policy"])
    for k, t in report["ranking"].items():
        print(
            k,
            [
                (
                    sub,
                    row["pairs"],
                    [
                        round(x["agreement"], 3) if x["agreement"] is not None else "-"
                        for x in row["methods"].values()
                    ],
                )
                for sub, row in t.items()
                if sub != "joint"
            ],
        )
    for w, x in report["scores"].items():
        print(w, {k: [sum(y["wins"]) for y in r["methods"].values()] for k, r in x["results"].items()})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("fitting", "target", "models", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--mixes", type=float, nargs="+", default=(0, 0.25, 0.5, 0.75, 1.0))
    a = p.parse_args()
    guard(a.fitting, a.target, a.models, a.out)
    for name in a.names:
        stop()
        report = evaluate(a.fitting / name, a.target / name, a.models / name, a.pilot, a.mixes)
        write(a.out / (name + ".json.gz"), report)
        display(name, report)
