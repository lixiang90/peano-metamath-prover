"""Tensorize complete rewrite trajectories, optionally shortening them on training only."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write

from .features import FEATURES, encode
from .generate import load, partition, question
from .terms import advance, group


def teach(q, path):
    """Try several short, independently replayable plans under a common bound."""
    from .hand import search

    best = path
    origin = "walk"
    for method in ("align", "match", "context"):
        if len(best) <= 2:
            break
        answer = search(q, method, min(24, len(best) + 5), 95)["path"]
        if answer and len(answer) < len(best):
            best = answer
            origin = method
    if origin != "walk":
        t = q.start
        for j, code in enumerate(best, 1):
            t = advance(t, code)
            if q.done(t):
                return best[:j], origin
        raise ValueError("shortening did not solve the question")
    return best, origin


def block(job):
    prefix, index, rows, split, improve = job
    outfile = prefix / f"{index:04d}.npz"
    stats = Counter()
    data = defaultdict(bytearray)
    labels = defaultdict(list)
    demos = []
    for r in rows:
        q = question(r)
        tag = group(q.start)
        if tag != r["group"] or partition(tag) != split:
            raise ValueError("cross-split task")
        original = r["path"]
        path, name = teach(q, original) if improve else (original, "walk")
        stats[name] += 1
        stats["length"] += len(path)
        stats["initial_length"] += len(original)
        if improve:
            demos.append({"id": r["id"], "path": path})
        t = q.start
        for i, code in enumerate(path):
            if q.done(t):
                raise ValueError("path continues beyond a terminal state")
            features = encode(q, t)
            node, law = divmod(code, 10)
            a = FEATURES * (node + 1) + 6
            if not (features[a] + 256 * features[a + 1]) & (1 << law):
                raise ValueError("masked reference action")
            bucket = (len(features) // FEATURES + 15) // 16 * 16
            data[bucket].extend(features)
            data[bucket].extend(bytes(bucket * FEATURES - len(features)))
            labels[bucket].append((code, len(path) - i))
            t = advance(t, code)
        if not q.done(t):
            raise ValueError("failed replay")
    arrays = {}
    for n, raw in data.items():
        arrays[f"x{n}"] = np.frombuffer(raw, np.uint8).reshape(-1, n, FEATURES)
        arrays[f"y{n}"] = np.asarray(labels[n], dtype=np.int16)
    np.savez(outfile, **arrays)
    out = {"name": outfile.name, "sha256": checksum(outfile), "stats": stats}
    if improve:
        log = outfile.with_suffix(".jsonl")
        write(log, demos)
        out["demos"] = checksum(log)
    return out


def pack(root, split, name, workers, improve=False):
    folder = root / "data"
    meta = read(folder / f"{split}.json")
    mode = meta["split"]
    if mode not in ("train", "dev") or (improve and mode != "train"):
        raise ValueError("only training trajectories may be improved")
    rows = load(folder, split)
    out = root / "packs" / name
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("choose an empty destination for this pack")
    batch = 2048
    jobs = (
        (out, i // batch, rows[i : i + batch], mode, improve)
        for i in range(0, len(rows), batch)
    )
    summaries = []
    total = Counter()
    with ProcessPoolExecutor(workers) as pool:
        for header in pool.map(block, jobs):
            summaries.append(header)
            total.update(header["stats"])
            if len(summaries) % 10 == 0:
                print(name, len(summaries), dict(total), flush=True)
    save(
        out / "manifest.json",
        {
            "name": name,
            "data": split,
            "sha256": meta["sha256"],
            "split": mode,
            "improve": improve,
            "n": len(rows),
            "stats": total,
            "chunks": summaries,
        },
    )
    print(name, len(rows), dict(total), flush=True)


def arrays(root, tag, role):
    folder = root / "packs" / tag
    plan = read(folder / "manifest.json")
    if plan["split"] != role or plan["sha256"] != checksum(
        root / "data" / (plan["data"] + ".jsonl")
    ):
        raise ValueError("wrong underlying data")
    pieces = defaultdict(list)
    for entry in plan["chunks"]:
        file = folder / entry["name"]
        if entry["sha256"] != checksum(file):
            raise ValueError("tensor file changed")
        with np.load(file, allow_pickle=False) as chunk:
            for key in chunk:
                pieces[key].append(chunk[key])
    if (
        sum(len(a) for k in pieces if k.startswith("y") for a in pieces[k])
        != plan["stats"]["length"]
    ):
        raise ValueError("missing labels")
    for n in sorted(int(k[1:]) for k in pieces if k.startswith("x")):
        yield tuple(np.concatenate(pieces.pop(f"{k}{n}")) for k in ("x", "y"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("source")
    p.add_argument("name")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--improve", action="store_true")
    a = p.parse_args()
    pack(a.root, a.source, a.name, a.workers, a.improve)
