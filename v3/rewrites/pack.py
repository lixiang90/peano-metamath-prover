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
from .terms import Question, advance, group, inverse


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


def trajectory(q, path, paired):
    """Generate one label per move, using moving endpoints for equations."""
    t = q.start
    if not paired or q.kind != "equal":
        for action in path:
            if q.done(t):
                raise ValueError("path continues beyond a terminal state")
            yield q, t, action, False
            t = advance(t, action)
        if not q.done(t):
            raise ValueError("failed replay")
        return
    states = [t]
    for code in path:
        t = advance(t, code)
        states.append(t)
    if not q.done(t) or len(set(states)) != len(states):
        raise ValueError("expected a simple equality path")
    i, j = 0, len(path)
    for step in range(len(path)):
        left, right = states[i], states[j]
        backward = (
            bool(step % 2)
            if abs(len(left) - len(right)) <= 6
            else len(left) < len(right)
        )
        if backward:
            j -= 1
            code = inverse(path[j])
            if advance(right, code) != states[j]:
                raise ValueError("invalid reversed move")
            yield Question("equal", right, left), right, code, True
        else:
            yield Question("equal", left, right), left, path[i], False
            i += 1
    if i != j:
        raise ValueError("endpoints failed to meet")


def block(job):
    prefix, index, rows, split, improve, *options = job
    paired = options[0] if options else False
    if paired and split != "train":
        raise ValueError("paired training requires training trajectories")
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
        for i, (view, t, code, backward) in enumerate(trajectory(q, path, paired)):
            if paired and q.kind == "equal":
                stats["reverse" if backward else "forward"] += 1
            features = encode(view, t)
            node, law = divmod(code, 10)
            a = FEATURES * (node + 1) + 6
            if not (features[a] + 256 * features[a + 1]) & (1 << law):
                raise ValueError("masked reference action")
            bucket = (len(features) // FEATURES + 15) // 16 * 16
            data[bucket].extend(features)
            data[bucket].extend(bytes(bucket * FEATURES - len(features)))
            labels[bucket].append((code, len(path) - i))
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


def pack(root, split, name, workers, improve=False, paired=False):
    folder = root / "data"
    meta = read(folder / f"{split}.json")
    mode = meta["split"]
    if mode not in ("train", "dev") or ((improve or paired) and mode != "train"):
        raise ValueError("only training trajectories may be improved")
    rows = load(folder, split)
    out = root / "packs" / name
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("choose an empty destination for this pack")
    batch = 2048
    jobs = (
        (out, i // batch, rows[i : i + batch], mode, improve, paired)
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
            **({"paired": True} if paired else {}),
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
    p.add_argument("--paired", action="store_true")
    a = p.parse_args()
    pack(a.root, a.source, a.name, a.workers, a.improve, a.paired)
