"""Measure exact product-subproblem overlap with supervision in the three fits.

The test groups are assigned at the full polynomial level. A projected product
can still be an equality seen during specialist training. Index current state
versus target at *every* supervised step, up to renaming and side reversal.
The index is computed without access to evaluation items.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .generate import load, partition, question
from .pack import trajectory
from .terms import Question, group

ARMS = {"raw": "productWalk", "self": "productSelf", "paired": "productPaired"}


def index_one(args):
    root, output, name = args
    folder = root / "packs" / name
    config = read(folder / "manifest.json")
    data = config["data"]
    if config["split"] != "train" or config["improve"] or config["name"] != name:
        raise ValueError("expected an unmodified training pack")
    rows = load(root / "data", data)
    if config["sha256"] != checksum(root / "data" / (data + ".jsonl")) or config[
        "n"
    ] != len(rows):
        raise ValueError("wrong training data")
    paired = config.get("paired", False)
    roots = set()
    views = set()
    count = 0
    backward = 0
    for i, row in enumerate(rows, 1):
        q = question(row)
        if (
            q.kind != "equal"
            or partition(group(q.start)) != "train"
            or "+" in q.start + q.target
        ):
            raise ValueError("unexpected product")
        roots.add(bytes.fromhex(q.key()))
        for view, t, action, rev in trajectory(q, row["path"], paired):
            key = Question("equal", t, view.target).key()
            views.add(bytes.fromhex(key))
            count += 1
            backward += rev
        if i % 20000 == 0:
            print(name, i, count, flush=True)
    if (
        len(roots) != len(rows)
        or not roots <= views
        or count != config["stats"]["length"]
        or backward != config["stats"].get("reverse", 0)
    ):
        raise ValueError("different supervision")
    out = output / (name + ".bin")
    out.write_bytes(b"".join(sorted(views)))
    return dict(
        name=name,
        manifest=checksum(folder / "manifest.json"),
        roots=len(roots),
        root_digest=checksum(output / "roots.bin"),
        observations=count,
        unique=len(views),
        sha256=checksum(out),
        backward=backward,
    )


def index(root, output):
    output.mkdir(parents=True, exist_ok=False)
    sets = []
    for data in ("productWalk", "productSelf"):
        sets.append({bytes.fromhex(q["id"]) for q in load(root / "data", data)})
    if sets[0] != sets[1]:
        raise ValueError("changed product questions")
    (output / "roots.bin").write_bytes(b"".join(sorted(sets[0])))
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(index_one, [(root, output, k) for k in ARMS.values()]))
    save(output / "manifest.json", {r["name"]: r for r in rows})
    print([(r["name"], r["unique"]) for r in rows], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("folder", type=Path)
    a = p.parse_args()
    index(a.root, a.folder)
