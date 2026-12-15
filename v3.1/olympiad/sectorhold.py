"""Reserved synthetic evaluation described in SECTOR-PROTOCOL.md."""

import argparse
from hashlib import sha256
import json
from math import gcd
from pathlib import Path
import random
from time import perf_counter_ns

import numpy as np
from scipy.stats import binomtest
import torch

from .coach import restore
from .fit import record, sha
from .sectorfit import SectorNet
from .sectordata import canonical
from .sectors import start, choice, solve, Exhausted
from .sectorstudy import reference, BUDGETS
from .compact import Fast, agreement
from .sectorlabels import label

SEED = 310074
COUNT = 512
CLOCK = (5, 25, 100)


def draw():
    rng = random.Random(SEED)
    seen = set()
    for kind in ["ordinary", "large", "homogeneous", "planted"]:
        out = []
        while len(out) < COUNT:
            a, b, d = (rng.randint(-160, 160) for _ in range(3))
            if max(abs(a), abs(b), abs(d)) <= 96:
                continue
            x, y = (rng.randint(-320, 320) for _ in range(2))
            c = rng.randint(-1280, 1280)
            lo = (rng.randrange(4), rng.randrange(4))
            if kind == "homogeneous":
                x = y = 0
                c = rng.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6])
                lo = (1, 1)
            elif x == y == 0:
                continue
            if kind == "planted":
                u = rng.randint(lo[0], 16)
                v = rng.randint(lo[1], 16)
                c = -u * (x + a * u + b * v) - v * (y + d * v)
            hi = tuple(
                rng.randint(1024, 4096) if kind == "large" else rng.randint(24, 96)
                for _ in range(2)
            )
            f = (c, x, y, a, b, d)
            if gcd(*f) != 1:
                continue
            item = (f, lo, hi)
            key = canonical(f)
            if key in seen or choice(start(*item)) != -1:
                continue
            seen.add(key)
            out.append(item)
        yield kind, out


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def statistics(entries):
    res = {}
    for name, results in entries.items():
        nodes = np.asarray([r[0] for r in results])
        times = np.asarray([r[1] for r in results])
        res[name] = dict(
            n=len(results),
            solved={n: int(((0 < nodes) & (nodes <= n)).sum()) for n in BUDGETS},
            by_ms={n: int(((nodes > 0) & (times <= n * 10**6)).sum()) for n in CLOCK},
            wall_s=round(float(times.sum() / 1e9), 5),
            median_ms=round(float(np.median(times) / 1e6), 5),
            p90_ms=round(float(np.percentile(times, 90) / 1e6), 5),
        )
        if name != "teacher":
            a = entries["teacher"]
            res[name]["paired256"] = dict(
                gain=sum(
                    0 < i <= 256 and not 0 < j <= 256
                    for (i, _), (j, _) in zip(results, a, strict=True)
                ),
                loss=sum(
                    0 < j <= 256 and not 0 < i <= 256
                    for (i, _), (j, _) in zip(results, a, strict=True)
                ),
            )
    return res


def evaluate(out, checkpoints):
    torch.set_num_threads(1)
    if out.exists() or out.with_suffix(".traces.json").exists():
        raise FileExistsError(out)
    models = {p.parent.name: restore(SectorNet, p) for p in checkpoints}
    if set(models) != {"t05", "t06", "t07", "t08"} or len(checkpoints) != 4:
        raise ValueError("expected fixed methods t05 to t08")

    def predict(model):
        def choose(s):
            return int(model(torch.tensor([s], dtype=torch.int64)).argmax(1))

        return choose

    methods = {
        "teacher": lambda s: int(label(s, 5).argmin()),
        "deeper": lambda s: int(label(s, 7).argmin()),
        "diagonal": "diagonal",
        "cone": "cone",
        "look": "look",
        **{
            k: Fast(v) if v.config.features == "compact" else predict(v)
            for k, v in models.items()
        },
    }
    names = list(methods)
    data = dict(
        seed=SEED,
        count=COUNT,
        hashes={p.parent.name: sha(p) for p in checkpoints},
        panels={},
    )
    traces = {}
    all_results = {k: [] for k in names}
    warm = start((5, -3, 4, -1, 3, 1), (1, 2), (80, 80))
    for v in methods.values():
        if callable(v):
            for _ in range(16):
                v(warm)
    for panel, items in draw():
        reference_answers = [reference(*case) for case in items]
        check = np.array([start(*case) for case in items], dtype=np.int64)
        consistency = {
            k: agreement(v, check)
            for k, v in models.items()
            if v.config.features == "compact"
        }
        here = {k: [] for k in names}
        for i, case in enumerate(items):
            offset = i % len(names)
            for k in names[offset:] + names[:offset]:
                t0 = perf_counter_ns()
                try:
                    plan, pts, stats = solve(*case, methods[k], 512, 160)
                except Exhausted:
                    ok = 0
                else:
                    ok = stats["nodes"]
                    del plan
                elapsed = perf_counter_ns() - t0
                if ok and pts != reference_answers[i]:
                    raise ArithmeticError("wrong solution set")
                here[k].append((ok, elapsed))
        for k, v in here.items():
            all_results[k].extend(v)
        traces[panel] = here
        data["panels"][panel] = dict(
            sha=digest(items),
            answer_sha=digest(reference_answers),
            nonempty=sum(bool(z) for z in reference_answers),
            consistency=consistency,
            methods=statistics(here),
        )
        print(
            panel,
            {k: m["solved"][256] for k, m in data["panels"][panel]["methods"].items()},
            flush=True,
        )
    data["all"] = statistics(all_results)
    pair = data["all"]["t05"]["paired256"]
    n = sum(pair.values())
    data["primary"] = dict(
        candidate="t05",
        baseline="teacher",
        budget=256,
        **pair,
        p_two_sided=float(binomtest(pair["gain"], n).pvalue) if n else 1.0,
    )
    data["trace_sha"] = digest(traces)
    record(out.with_suffix(".traces.json"), traces)
    record(out, data)
    print(data["primary"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("checkpoints", type=Path, nargs="+")
    with torch.inference_mode():
        evaluate(**vars(p.parse_args()))
