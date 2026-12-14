"""Small-prime illustrations. No reference solution is given to any search."""

import argparse
from pathlib import Path

from v3.generic.study import save
from v3.reuse.assets import write, checksum
from v3.rewrites.algebra import expanded
from v3.rewrites.examples import T, times
from v3.rewrites.generate import load, public
from v3.rewrites.terms import Question, group

PRIMES = (3, 5, 7)


def quotient(p, a, b):
    """The cross terms after removing p * b from (a+b)^p - a^p - b^p."""
    if p not in PRIMES:
        raise ValueError("unsupported exponent")
    k = a * (a + b)
    for _ in range((p - 3) // 2):
        k = k * (a * a + a * b + b * b)
    return k


def equations():
    a, b, c, d, e = map(T, "abcde")

    def eq(x, y):
        if expanded(x) != expanded(y):
            raise ValueError("incorrect equality")
        return Question("equal", str(x), str(y))

    rows = {"collect": eq((a + d * c + b) + d * e, (a + b) + d * (c + e))}
    for p in PRIMES:
        x = a + b
        h = quotient(p, a, b)
        rhs = (a**p + b**p) + times(p, b) * h
        rows[f"power{p}"] = eq(x**p, rhs)
        rows[f"step{p}"] = eq(x**p, b**p + (a**p + h * times(p, b)))
        rows[f"diff{p}"] = eq(x**p, a**p + (b**p + h * times(p, b)))
    return rows


def publish(root):
    data = root / "data"
    rows = equations()
    groups = {k: group(q.start) for k, q in rows.items()}
    exposure = {}
    for split in (
        "test",
        "flatTest",
        "distantTest",
        "dev",
        "flatDev",
        "distantDev",
        "raw",
        "broad",
        "dense",
        "distantTrain",
    ):
        keys = set()
        ids = set()
        for row in load(data, split):
            keys.add(row["group"])
            ids.add(row["id"])
        exposure[split] = dict(
            shared_group=[k for k, g in groups.items() if g in keys],
            identical=[k for k, q in rows.items() if q.key() in ids],
        )
        if split.lower().endswith("test") and exposure[split]["shared_group"]:
            raise ValueError(
                "overlap with reserved group " + split + str(exposure[split])
            )
    if len({q.key() for q in rows.values()}) != len(rows):
        raise ValueError("duplicate exercise")
    file = data / "fermat.public.jsonl"
    if file.exists():
        raise ValueError("do not overwrite questions")
    write(file, map(public, rows.values()))
    info = dict(
        split="illustrations",
        n=len(rows),
        public=checksum(file),
        labels=list(rows),
        exposure=exposure,
    )
    save(data / "fermat.json", info)
    print(info)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    publish(p.parse_args().root)
