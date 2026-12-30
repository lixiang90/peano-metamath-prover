"""Credit the source rules of decisions with verified, feasible alternatives."""

from collections import Counter
import argparse
from pathlib import Path

from .core import Arena
from .pack import validated
from .records import checksum, read, guard, write
from .rollout import read_trials


def credit(rows, cap):
    if len(rows) < 2:
        return 0.0
    values = [(1 - r["expanded"] / (2 * cap)) if r["won"] else 0.0 for r in rows]
    default = next(v for v, r in zip(values, rows, strict=True) if r["proposed"])
    return 0.5 * (max(values) - min(values)) + 0.5 * (max(values) - default)


def estimate(a):
    guard(a.base, a.extra, a.trials, a.panel, a.out, *a.graphs)
    lib = Arena(a.base, a.extra)
    meta = read(a.trials / "summary.json")
    if meta["library"] != lib.base or meta["queries"] != checksum(a.panel / "questions.jsonl.gz"):
        raise ValueError("wrong source observations")
    scores = read_trials(a.trials)
    audit = read(a.panel / "audit.json")
    hits = Counter()
    rewards = Counter()
    seen = set()
    total = 0.0
    for f in a.graphs:
        for row in validated(f):
            k = row["id"]
            if k in seen or k not in scores or row["seed"] != audit[k]["seed"]:
                continue
            seen.add(k)
            r = credit(scores[k], meta["limit"])
            total += r
            for rule in set(row["steps"]):
                if not rule.startswith("@"):
                    hits[rule] += 1
                    rewards[rule] += r
    if seen != set(scores):
        raise ValueError("untraceable outcomes")
    mean = total / max(1, len(seen))
    factor = {s: ((rewards[s] + a.shrink * mean) / (hits[s] + a.shrink)) ** 2 for s in lib.labels}
    norm = sum(factor.values()) / len(lib.labels)
    weights = {s: (a.floor + (1 - a.floor) * q / norm if norm else 1.0) for s, q in factor.items()}
    write(
        a.out,
        dict(
            weights=weights,
            observations=hits,
            rewards=rewards,
            mean=mean,
            n=len(seen),
            source=meta["sha256"],
            library=meta["library"],
            shrink=a.shrink,
            floor=a.floor,
            graphs={str(f): checksum(f / "summary.json") for f in a.graphs},
        ),
    )
    print(
        "cases",
        len(seen),
        "mean",
        mean,
        "rules",
        len(hits),
        "range",
        min(weights.values()),
        max(weights.values()),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "extra", "trials", "panel", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("graphs", type=Path, nargs="+")
    p.add_argument("--floor", type=float, default=0.25)
    p.add_argument("--shrink", type=float, default=12.0)
    estimate(p.parse_args())
