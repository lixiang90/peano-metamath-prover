"""Paired, bounded completion search. Record hits and misses at four budgets."""

import argparse
from time import perf_counter
from pathlib import Path
from functools import lru_cache

import numpy as np
import torch

from .factorfit import FactorNet
from .coach import restore
from .fit import record, sha
from .completion import complete, datasets, evaluation_filter, factors, priority, search
from .residues import fingerprint

CAPS = (1, 4, 16, 64)


def counts(ranks, called):
    ranks = np.asarray(ranks)
    return dict(
        n=len(ranks),
        hits={k: int(((ranks > 0) & (ranks <= k)).sum()) for k in CAPS},
        calls_at_max=int(sum(called)),
    )


def paired(left, right):
    a = np.array(left)
    b = np.array(right)
    return {
        k: dict(
            gain=int(((a > 0) & (a <= k) & ((b == 0) | (b > k))).sum()),
            loss=int(((b > 0) & (b <= k) & ((a == 0) | (a > k))).sum()),
        )
        for k in CAPS
    }


@torch.inference_mode()
def evaluate(out, checkpoints, probe=512):
    torch.set_num_threads(2)
    _, dev = datasets(517902, 10, probe)
    models = {p.parent.name: restore(FactorNet, p) for p in checkpoints}
    methods = ["size", "points", "wide", *models, *[k + "_points" for k in models]]
    if len(set(methods)) != 3 + 2 * len(checkpoints):
        raise ValueError("pass one path per experiment")
    result = {
        "hashes": {p.parent.name: sha(p) for p in checkpoints},
        "panels": {},
        "public": {},
    }
    for k, model in models.items():
        result["public"][k] = {
            s: search([1, 0, 0, 0], 2, s, model)
            for s in ("size", "points", "wide", "neural", "joint")
        }

    for name, groups in dev.items():
        start = perf_counter()
        ranks = {k: [] for k in methods}
        work = {k: [] for k in methods}
        for x, _ in groups:
            scores = {k: net(torch.as_tensor(x)).numpy() for k, net in models.items()}
            for i, row in enumerate(x.tolist()):
                d, e = row[:2]
                obs = row[2 : 2 + d + e]
                bank = factors(d)
                ok = evaluation_filter(obs, d)
                mask = np.zeros(len(bank), dtype=bool)
                mask[ok] = True
                orders = {
                    "size": np.arange(len(bank)),
                    "points": ok,
                    "wide": evaluation_filter(obs, d, points=(17, -17)),
                }
                for k, z in scores.items():
                    order = priority(z[i], d)
                    orders[k] = order
                    orders[k + "_points"] = order[mask[order]]

                @lru_cache(None)
                def valid(j):
                    return complete(obs, tuple(bank[j].tolist())) is not None

                for k, order in orders.items():
                    found = tried = 0
                    for idx in order[: CAPS[-1]]:
                        tried += 1
                        if valid(int(idx)):
                            found = tried
                            break
                    ranks[k].append(found)
                    work[k].append(tried)
        scores = {k: counts(ranks[k], work[k]) for k in methods}
        contrasts = {k: paired(ranks[k], ranks["points"]) for k in methods[3:]}
        result["panels"][name] = dict(
            data_sha=fingerprint(groups),
            scores=scores,
            versus_points=contrasts,
            versus_wide={k: paired(ranks[k], ranks["wide"]) for k in methods[3:]},
            elapsed_s=round(perf_counter() - start, 3),
        )
        record(out, result)
        print(name, {k: list(scores[k]["hits"].values()) for k in methods}, flush=True)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("checkpoints", nargs="+", type=Path)
    p.add_argument("--probe", type=int, default=512)
    a = p.parse_args()
    evaluate(a.out, a.checkpoints, a.probe)
