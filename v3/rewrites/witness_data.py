"""Measure symbolic plan costs on training polynomials only."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .generate import load
from .imitate import check_train
from .witnesses import OPTIONS, execute, flat, proposals

CAP = 192


def process(rows):
    features = []
    costs = []
    sizes = []
    groups = []
    stats = Counter()
    for row in rows:
        q = check_train(row)
        if not flat(q):
            continue
        start = len(costs)
        for end, vec in proposals(q):
            labels = []
            for method in OPTIONS:
                r = execute(q, CAP, end, method)
                if r["path"] is not None:
                    if len(r["path"]) > r["expanded"] or r["expanded"] > CAP:
                        raise ValueError("unaccounted proof cost")
                    labels.append(r["expanded"])
                else:
                    labels.append(CAP + 8)
            features.append(vec)
            costs.append(labels)
        sizes.append(len(costs) - start)
        groups.append(int(row["group"][:8], 16) % 20)
        stats[q.kind] += 1
        stats["plans"] += len(OPTIONS) * sizes[-1]
        stats["costs"] += costs[start][0]
        stats["min"] += min(min(r) for r in costs[start:])
    return features, costs, sizes, groups, stats


def build(root, split, tag, workers):
    start = perf_counter()
    folder = root / "data"
    info = read(folder / (split + ".json"))
    if info["split"] != "train" or (folder / (split + ".public.jsonl")).exists():
        raise ValueError("training set required")
    rows = load(folder, split)
    out = root / "packs" / tag
    out.mkdir(parents=True, exist_ok=False)
    stats = Counter()
    all_x, all_y, counts, groups = [], [], [], []
    with ProcessPoolExecutor(workers) as pool:
        jobs = (rows[i : i + 128] for i in range(0, len(rows), 128))
        for i, (x, y, s, g, c) in enumerate(pool.map(process, jobs)):
            all_x.extend(x)
            all_y.extend(y)
            counts.extend(s)
            groups.extend(g)
            stats.update(c)
            if i % 32 == 0:
                print(
                    i * 128,
                    len(counts),
                    len(all_y),
                    round(perf_counter() - start, 1),
                    flush=True,
                )
    if not counts or not min(counts) or sum(counts) != len(all_y):
        raise ValueError("invalid witness groups")
    dst = out / "data.npz"
    np.savez(
        dst,
        x=np.array(all_x, np.int32),
        y=np.array(all_y, np.int16),
        counts=np.array(counts, np.int16),
        groups=np.array(groups, np.int16),
    )
    report = dict(
        source=split,
        source_sha256=info["sha256"],
        sha256=checksum(dst),
        n=len(counts),
        variants=len(all_y),
        features=len(all_x[0]),
        cap=CAP,
        options=list(OPTIONS),
        holdout=groups.count(0),
        stats=stats,
        seconds=round(perf_counter() - start, 2),
    )
    save(out / "manifest.json", report)
    print(report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("tag")
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    build(a.root, a.split, a.tag, a.workers)
