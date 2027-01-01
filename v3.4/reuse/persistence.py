"""Independent use across four studies, each with a change of mechanism.

Follow one fixed portfolio at a time. Check all 28 pairs in each eight-use
witness. All outcome-conditioned diagnostics are retrospective.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from itertools import combinations
from .evidence import unrelated

from evolution.ledger import checksum, stop, write
from .common import HERE, PREV, SYSTEMS, load_base
from .four import clique, fields, load_periods
from .lock import load_lock
from .transfer import reference

FOLLOW = {
    "reuse": (6, 8, 10, 11),
    "count": (6, 8, 10, 11),
    "extended": (6, 8, 10, 11),
    "role": (10, 11),
    "evidence": (10, 11),
}
LEVELS = (
    ("raw", "raw", False, False),
    ("local", "local", False, False),
    ("clean", "clean", False, False),
    ("varied", "clean", True, False),
    ("structural", "clean", True, True),
    ("deep", "deep", False, False),
    ("essential", "essential", False, False),
)


def cohort(g, studies, arm):
    identity = []
    qs = []
    starts = []
    common = None
    batch = 0
    for stage in studies:
        cfg = stage["plan"]["config"]
        identity.append(
            (
                reference(cfg, arm),
                cfg["variants"][arm]["shelf"],
                cfg["budget"],
                cfg["stress"],
                cfg.get("revised") if arm in ("role", "evidence") else None,
            )
        )
        starts.append((len(qs), batch))
        qs.extend(stage["qs"])
        batch += stage["plan"]["generation"]["batches"]
        here = set(stage["roles"].get(arm, {}))
        common = here if common is None else common & here
    if any(x != identity[0] for x in identity) or len({q.tag() for q in qs}) != len(qs):
        raise ValueError("changed portfolio or overlapping problems")
    counts = Counter(shared=len(common))
    results = {}
    for j in sorted(common, key=int):
        stop()
        parts = [fields(d, arm, j, *base) for d, base in zip(studies, starts, strict=True)]
        cases = {}
        for label, match, distinct, core in LEVELS:
            halves = [cohort for pair in parts for cohort in pair[match]]
            witness = clique(g, qs, halves, distinct, core)
            if witness:
                if not all(x in h for x, h in zip(witness, halves, strict=True)) or any(
                    not unrelated(g, qs, left, right) for left, right in combinations(witness, 2)
                ):
                    raise ValueError("incomplete or dependent cohort")
                cases[label] = [e.target - starts[k // 2][0] for k, e in enumerate(witness)]
                counts[label] += 1
        if cases:
            results[j] = cases
    return dict(counts=counts, uses=results)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--data", type=Path, default=HERE / "evidence")
    p.add_argument("--root", type=Path, default=PREV)
    a = p.parse_args()
    if a.out.exists():
        raise FileExistsError(a.out)
    for k in ("future", "selection", "balance"):
        load_lock(a.data / k)
    lock = checksum(a.data / "future/lock.json")
    revision = checksum(a.data / "selection/lock.json")
    scans = {}
    by_arm = defaultdict(Counter)
    unique = defaultdict(lambda: defaultdict(set))
    for n in SYSTEMS:
        g = load_base(a.root, n)
        studies = {i: load_periods(a.data, i, n, lock) for i in (6, 8, 10, 11)}
        if any(studies[i]["plan"]["config"]["revised"] != revision for i in (10, 11)):
            raise ValueError("changed readout")
        scans[n] = {}
        for arm, sequence in FOLLOW.items():
            record = cohort(g, [studies[k] for k in sequence], arm)
            scans[n][arm] = record
            by_arm[arm].update(record["counts"])
            for j, views in record["uses"].items():
                for field in views:
                    unique[str(2 * len(sequence))][field].add((n, j))
        print(
            n, [sum(r["counts"].get(f, 0) for r in scans[n].values()) for f in ("raw", "local", "clean")]
        )
    digests = {str(i): s["digest"] for i, s in studies.items()}
    counts = {k: {f: len(xs) for f, xs in v.items()} for k, v in unique.items()}
    write(
        a.out,
        dict(
            bank=lock,
            revision=revision,
            digests=digests,
            arms=FOLLOW,
            totals=by_arm,
            distinct=counts,
            systems=scans,
        ),
    )
    print(by_arm, counts)
