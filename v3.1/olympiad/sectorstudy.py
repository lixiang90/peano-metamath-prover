"""Full-tree evaluation, including unfinished attempts and independent checks."""

import argparse
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path
from time import perf_counter
import torch

from .coach import restore
from .fit import sha, record
from .sectordata import panels
from .sectorfit import SectorNet, policy
from .sectors import Exhausted, solve
from .maximum import optimize

BUDGETS = (32, 64, 128, 256, 512)
HANDS = ("side", "slope", "diagonal", "cone", "look", "teacher")


def reference(coeff, lo, hi):
    """Independent numerical reference, no proof object. Solve in y for every x."""
    c, lx, ly, a, b, d = coeff
    out = []
    for x in range(lo[0], hi[0] + 1):
        g = c + x * (lx + a * x)
        f = ly + b * x
        if d:
            det = f * f - 4 * d * g
            if det < 0 or (z := isqrt(det)) ** 2 != det:
                continue
            ys = {(v - f) // (2 * d) for v in (-z, z) if (v - f) % (2 * d) == 0}
        elif f:
            ys = () if g % f else (-g // f,)
        else:
            ys = () if g else range(lo[1], hi[1] + 1)
        for y in ys:
            if lo[1] <= y <= hi[1]:
                out.append((x, y))
    return sorted(out)


def measure(cases, truth, ranking):
    hits = []
    nodes = decisions = 0
    t = perf_counter()
    for case, expected in zip(cases, truth, strict=True):
        try:
            _, pts, stats = solve(*case, ranking, BUDGETS[-1])
        except Exhausted as exc:
            stats = exc.args[0]
            hits.append(0)
        else:
            if pts != expected:
                raise ArithmeticError("solution set mismatch")
            hits.append(stats["nodes"])
        decisions += stats["decisions"]
        nodes += stats["nodes"]
    return dict(
        success={k: sum(0 < v <= k for v in hits) for k in BUDGETS},
        nodes=nodes,
        decisions=decisions,
        seconds=round(perf_counter() - t, 5),
    ), hits


def compare(a, b):
    return {
        k: dict(
            gain=sum(0 < x <= k and not 0 < y <= k for x, y in zip(a, b, strict=True)),
            loss=sum(0 < y <= k and not 0 < x <= k for x, y in zip(a, b, strict=True)),
        )
        for k in BUDGETS
    }


def public(strategy):
    try:
        _, info = optimize(
            (0, 0, 0, -1, -1, 1), 1, (1, 1), (1981, 1981), 3, strategy, 2048, 160
        )
        return dict(
            nodes=info["nodes"],
            count=info["count"],
            answer=info["maximum"],
            decisions=[t["measures"] for t in info["trees"]],
        )
    except Exhausted as exc:
        return dict(failed_branch=exc.args[0])


def evaluate(out, checkpoints, per=512, seed=501130):
    torch.set_num_threads(1)
    cases, _ = panels(per, seed)
    models = {p.parent.name: policy(restore(SectorNet, p)) for p in checkpoints}
    from .sectorlabels import label

    def expert(row):
        return int(label(row, 5).argmin())

    strategies = {h: h for h in HANDS} | {"teacher": expert} | models
    result = dict(
        per=per,
        seed=seed,
        hashes={p.parent.name: sha(p) for p in checkpoints},
        public={k: public(v) for k, v in strategies.items()},
        panels={},
    )
    for name, problems in cases.items():
        t = perf_counter()
        truth = [reference(*case) for case in problems]
        ref_s = round(perf_counter() - t, 6)
        measures = {}
        traces = {}
        for k, v in strategies.items():
            measures[k], traces[k] = measure(problems, truth, v)
        oracle = [
            min((z for z in counts if z), default=0)
            for counts in zip(*(traces[k] for k in HANDS), strict=True)
        ]
        comparisons = {
            k: {h: compare(traces[k], traces[h]) for h in HANDS}
            | dict(hand_oracle=compare(traces[k], oracle))
            for k in models
        }
        group = dict(
            n=len(problems),
            fingerprint=sha256(json.dumps(problems).encode()).hexdigest(),
            numeric_reference_s=ref_s,
            nonempty=sum(bool(p) for p in truth),
            measures=measures,
            comparisons=comparisons,
        )
        result["panels"][name] = group
        record(out, result)
        print(
            name,
            {k: list(v["success"].values()) for k, v in measures.items()},
            flush=True,
        )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("checkpoints", nargs="+", type=Path)
    p.add_argument("--per", type=int, default=512)
    p.add_argument("--seed", type=int, default=501130)
    evaluate(**vars(p.parse_args()))
