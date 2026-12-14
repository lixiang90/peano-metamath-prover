"""Analyze independent lower bounds on the visible expressions, never model inputs."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records, write
from .bounds import lower, strengthened, validate
from .generate import load, public, question

TEST = ("test", "distantTest", "flatTest")
DEV = ("dev", "distantDev", "flatDev")


def measure(item):
    q = question(item)
    if public(q) != item:
        raise ValueError("bounds expect the public question only")
    return dict(id=q.key(), kind=q.kind, raw=lower(q), limit=strengthened(q))


def analyze(root, split, workers):
    folder = root / "bounds" / split
    folder.mkdir(parents=True, exist_ok=False)
    items = load(root / "data", split, visible=True)
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(measure, items, chunksize=8))
    dest = folder / "limits.jsonl"
    write(dest, rows)
    info = dict(
        split=split,
        n=len(rows),
        hist=Counter(r["limit"] for r in rows),
        by_kind={
            k: Counter(r["limit"] for r in rows if r["kind"] == k)
            for k in sorted({r["kind"] for r in rows})
        },
        sha256=checksum(dest),
        public=checksum(root / "data" / (split + ".public.jsonl")),
    )
    save(folder / "manifest.json", info)
    print(split, info["hist"], flush=True)
    return info


def checked(root, split, items, answers):
    where = root / "bounds" / split
    source = where / "limits.jsonl"
    meta = read(where / "manifest.json")
    if (
        checksum(source) != meta["sha256"]
        or meta["split"] != split
        or checksum(root / "data" / (split + ".public.jsonl")) != meta["public"]
    ):
        raise ValueError("changed bounds or observations")
    rows = records(source)
    checks = Counter()
    for i, (q, r) in enumerate(zip(items, rows, strict=True)):
        if r["id"] != q["id"] or r["kind"] != q["kind"]:
            raise ValueError("unpaired bound")
        for name, path in [
            ("reference", q["path"]),
            *((k, v[i]["path"]) for k, v in answers.items()),
        ]:
            if path is None:
                continue
            if not validate(r["raw"], path) <= r["limit"] <= len(path):
                raise ValueError("an actual proof violates a proposed lower bound")
            checks[name] += 1
    return rows, dict(meta, checked=checks)


def bucket(k):
    return "0-3" if k < 4 else "4-7" if k < 8 else "8+"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("splits", nargs="+", choices=[*DEV, *TEST])
    p.add_argument("--workers", type=int, default=5)
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    info = {split: analyze(a.root, split, a.workers) for split in a.splits}
    if a.out:
        save(a.out, info)
