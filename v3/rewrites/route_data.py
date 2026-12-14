"""Train-only cost labels for deciding when to use constructive rearrangement."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .algebra import expanded, target
from .features import FEATURES, encode
from .generate import load, partition, question
from .regroup import solve
from .terms import KINDS, Question, group

BUDGETS = (4, 8, 12, 16, 20, 24, 28, 32, 40, 48, 56, 64, 80, 96, 112, 128)
CUTOFF = BUDGETS[-1] + 1


def observe(q):
    """A polynomial rendering uses no information from the generating walk."""
    end = target(q)
    poly = expanded(q.start)
    normal = sum(map(len, poly))
    aux = [
        len(q.start),
        len(end),
        len(poly),
        normal,
        max(map(len, poly)),
        len(set(poly)),
        len(set(q.start) - set("*+")),
        int(len(q.start) == 2 * normal - 1),
        int(q.start[0] == end[0]),
    ]
    if len(end) <= 95:
        x = encode(Question("equal", q.start, end), q.start)
        x[0] = KINDS.index(q.kind) + 1
    else:
        x = encode(q, q.start)
    return x, aux


def batch(job):
    path, rows = job
    inputs = defaultdict(bytearray)
    targets = defaultdict(list)
    hist = Counter()
    for row in rows:
        q = question(row)
        signature = group(q.start)
        if signature != row["group"] or partition(signature) != "train":
            raise ValueError("unsafe route labels")
        x, features = observe(q)
        label = solve(q, BUDGETS[-1], 95)
        cost = label["expanded"] if label["path"] is not None else CUTOFF
        hist["n"] += 1
        hist["short"] += cost <= 32
        hist["long"] += cost <= 128
        n = (len(x) // FEATURES + 15) // 16 * 16
        inputs[n].extend(x)
        inputs[n].extend(bytes(n * FEATURES - len(x)))
        targets[n].append([cost, *features])
    pack = {}
    for n, buf in inputs.items():
        pack[f"x{n}"] = np.frombuffer(buf, np.uint8).reshape(-1, n, FEATURES)
        pack[f"y{n}"] = np.array(targets[n], dtype=np.int32)
    np.savez(path, **pack)
    return dict(file=path.name, sha256=checksum(path), stats=hist)


def generate(root, name, sources, workers):
    data = root / "data"
    out = root / "packs" / name
    out.mkdir(parents=True, exist_ok=False)
    seen = set()
    config = {}
    summaries = []
    stats = {}
    with ProcessPoolExecutor(workers) as pool:
        for tag in sources:
            if read(data / (tag + ".json"))["split"] != "train":
                raise ValueError("can only train on training partitions")
            raw = load(data, tag)
            if len(seen | {r["id"] for r in raw}) != len(seen) + len(raw):
                raise ValueError("duplicated training question")
            seen.update(r["id"] for r in raw)
            config[tag] = checksum(data / (tag + ".jsonl"))
            jobs = (
                (out / f"{tag}_{i}.npz", raw[i : i + 2048])
                for i in range(0, len(raw), 2048)
            )
            hist = Counter()
            for i, header in enumerate(pool.map(batch, jobs), 1):
                summaries.append(header)
                hist.update(header["stats"])
                if i % 16 == 0:
                    print(tag, i, dict(hist), flush=True)
            stats[tag] = hist
            print(tag, dict(hist), flush=True)
    save(
        out / "manifest.json",
        dict(
            sources=config, budgets=BUDGETS, stats=stats, n=len(seen), chunks=summaries
        ),
    )


def arrays(root, name):
    path = root / "packs" / name
    info = read(path / "manifest.json")
    if info["budgets"] != list(BUDGETS):
        raise ValueError("different threshold list")
    for tag, digest in info["sources"].items():
        if checksum(root / "data" / (tag + ".jsonl")) != digest:
            raise ValueError("changed source")
    items = defaultdict(list)
    for row in info["chunks"]:
        fp = path / row["file"]
        if checksum(fp) != row["sha256"]:
            raise ValueError("corrupted cost labels")
        with np.load(fp, allow_pickle=False) as npz:
            for k in npz:
                items[k].append(npz[k])
    if sum(len(r) for k in items if k.startswith("y") for r in items[k]) != info["n"]:
        raise ValueError("missing labels")
    for n in sorted(int(k[1:]) for k in items if k.startswith("x")):
        yield tuple(np.concatenate(items.pop(f"{k}{n}")) for k in ("x", "y"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("--sets", nargs="+", default=["raw", "broad", "dense"])
    p.add_argument("--workers", type=int, default=8)
    a = p.parse_args()
    generate(a.root, a.name, a.sets, a.workers)
