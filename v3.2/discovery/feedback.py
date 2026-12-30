"""Credit anonymous rules for recent progress on independent training-side graphs."""

import argparse
from collections import Counter
from math import exp
from pathlib import Path

from .core import Arena
from .official import confirmed
from .records import read, write, checksum, load, guard
from .produce import combined


def scores(folder, name):
    meta = read(folder / "summary.json")
    if confirmed(folder / "solutions.mm")["sha256"] != meta["certificate"]["sha256"]:
        raise ValueError("unverified probes")
    path = folder / (name + ".jsonl.gz")
    if checksum(path) != meta["results"][name]["sha"]:
        raise ValueError("modified probe results")
    return {r["id"]: r for r in load(path)}


def feedback(root, n):
    base = root / "base"
    out = root / f"credit{n}"
    new = root / f"measure{n}"
    old = root / f"measure{n - 1}" if n > 1 else new
    history = [root / "S0", *[root / f"adapt{i}" for i in range(2, n + 1)]]
    guard(base, out, new, old, root / "probe", root / "signals", root / "dev", *history)
    out.mkdir(parents=True, exist_ok=False)
    lib = Arena(base)
    previous = scores(old, "latest" if n > 1 else "heuristic")
    current = scores(new, "latest")
    probes = {r["id"] for r in load(root / "signals" / "questions.jsonl.gz")}
    if set(previous) != probes or set(current) != probes:
        raise ValueError("mismatched measurement")
    seen = set()
    coverage = Counter()
    for f in history:
        for r in combined([f]):
            if f == root / "S0" and r["seed"] >= 3201008:
                continue
            if r["eligible"] and r["id"] not in seen and r["id"] not in probes:
                for label in set(r["steps"]):
                    if not label.startswith("@"):
                        coverage[label] += 1
            seen.add(r["id"])
    hits = Counter()
    progress = Counter()
    edge = Counter()
    gains = losses = 0
    for r in combined([root / "probe"]):
        k = r["id"]
        if k not in probes or not r["eligible"]:
            continue
        now, prior = current[k], previous[k]
        delta = int(now["won"]) - int(prior["won"])
        gains += delta > 0
        losses += delta < 0
        for label in set(r["steps"]):
            if label.startswith("@"):
                continue
            hits[label] += 1
            progress[label] += delta
            edge[label] += int(not now["won"])
    # A positive floor; no hand-selected rule or subject. Beta-like shrinkage
    # for small counts, plus a mild inverse-frequency exploration bonus.
    scores_q = {}
    for lab in lib.labels:
        k = hits[lab]
        learn = progress[lab] / (k + 4)
        difficulty = (edge[lab] + 2) / (k + 4)
        scores_q[lab] = (
            exp(3.5 * learn + 5 * difficulty * (1 - difficulty)) / (1 + coverage[lab]) ** 0.35
        )
    mean = sum(scores_q.values()) / len(scores_q)
    weights = {lab: 0.25 + 0.75 * w / mean for lab, w in scores_q.items()}
    block = seen | probes | {r["id"] for r in combined([root / "dev"])}
    write(out / "exclude.json", sorted(block))
    summary = dict(
        round=n,
        probes=len(probes),
        gains=gains,
        losses=losses,
        previous=sum(r["won"] for r in previous.values()),
        current=sum(r["won"] for r in current.values()),
        min_weight=min(weights.values()),
        max_weight=max(weights.values()),
        effective=sum(weights.values()) ** 2 / sum(w * w for w in weights.values()),
        blocked=len(block),
    )
    write(out / "policy.json", summary | dict(weights=weights, counts=hits, delta=progress))
    print(summary, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("round", type=int, choices=(1, 2, 3))
    a = p.parse_args()
    feedback(a.root, a.round)
