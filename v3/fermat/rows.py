"""Local equations used to assemble a recurrence proof without expanding all words."""

import argparse
from pathlib import Path

from v3.rewrites.algebra import expanded
from v3.rewrites.examples import T
from v3.rewrites.generate import public, load
from v3.rewrites.terms import Question, group
from v3.generic.study import save
from v3.reuse.assets import write, checksum


def equations():
    a, b, c, d, e = map(T, "abcde")
    patterns = {
        "collect": ((a + d * c + b) + d * e, (a + b) + d * (c + e)),
        "grow": ((a + d) * (a * b + c), a * ((a * b + c) + d * b) + c * d),
        "merge": ((a * b + c) + (a * d + e), a * (b + d) + (c + e)),
        "scale": (a * (b * c + d), b * (a * c) + a * d),
        "swap": (a * (b * c), b * (a * c)),
        "edge": ((a * b + c) + a * d, a * (b + d) + c),
        "top": (a * b + (a * c + d), a * (b + c) + d),
        "assoc": ((a + b) + c, a + (b + c)),
        "spread": (a * (b + c), a * b + a * c),
        "plus": (a + b, b + a),
        "times": (a * b, b * a),
    }
    result = {}
    for name, (x, y) in patterns.items():
        if expanded(x) != expanded(y):
            raise ValueError("different polynomials")
        result[name] = Question("equal", str(x), str(y))
    if len({q.key() for q in result.values()}) != len(result):
        raise ValueError("repeated lemma")
    return result


def publish(root):
    data = root / "data"
    rows = equations()
    exposure = {}
    for tag in (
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
        groups, ids = set(), set()
        for r in load(data, tag):
            groups.add(r["group"])
            ids.add(r["id"])
        exposure[tag] = dict(
            same_group=[k for k, q in rows.items() if group(q.start) in groups],
            same_problem=[k for k, q in rows.items() if q.key() in ids],
        )
        if tag.lower().endswith("test") and exposure[tag]["same_group"]:
            raise ValueError("reserved polynomial group " + str(exposure[tag]))
    path = data / "pascal.public.jsonl"
    if path.exists():
        raise ValueError("existing illustrations")
    write(path, map(public, rows.values()))
    info = dict(
        split="illustrations",
        n=len(rows),
        labels=list(rows),
        public=checksum(path),
        exposure=exposure,
    )
    save(data / "pascal.json", info)
    print(info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    publish(parser.parse_args().root)
