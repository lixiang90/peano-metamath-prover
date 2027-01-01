"""Reconstruct the retrospective rule counts in RESULTS.md from the published traces."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from evolution.ledger import checksum, read, write
from .common import HERE, SYSTEMS, require
from .strengthen import STUDIES


def inventory(root):
    audit = root / "critique/audited"
    plan = read(audit / "plan.json")
    frequency = Counter()
    seen = defaultdict(set)
    results = {}
    for n in SYSTEMS:
        require(audit, n)
        original = read(audit / n / "strength.json.gz")
        count = Counter()
        for stage, (folder, bank) in STUDIES.items():
            roles = root / folder / ("roles" + str(stage))
            if checksum(roles / "complete.json") != plan["roles"][str(stage)]:
                raise ValueError("different measurement")
            require(roles, n)
            selected = set()
            for arm, entries in read(roles / n / "roles.json.gz")["uses"].items():
                for j, rec in entries.items():
                    k = bank + "/" + j
                    selected.add(int(j))
                    status = original[k]["summary"]
                    label = n + "/" + k
                    seen["independent"].add(label)
                    for tier in rec["grades"].get("both", {}):
                        seen[tier].add(label)
                        if not status["recovered"]:
                            seen[tier + "_unrecovered"].add(label)
            if sorted(selected) != plan["selection"][str(stage)][n]:
                raise ValueError("incomplete population")
            frequency[str(stage)] += len(selected)
        for j, record in original.items():
            if n + "/" + j not in seen["independent"]:
                raise ValueError("unselected lemma")
            count.update(record["summary"])
        results[n] = count
    combined = sum(results.values(), Counter())
    if combined != Counter(read(audit / "totals.json")["unique"]):
        raise ValueError("mismatched totals")
    return dict(
        studies=frequency,
        systems=results,
        total=combined,
        joint={k: len(v) for k, v in sorted(seen.items())},
        entries={k: sorted(v) for k, v in sorted(seen.items()) if len(v) <= 20},
    )


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--data", type=Path, default=HERE / "evidence")
    a = p.parse_args()
    result = inventory(a.data)
    write(a.out, result)
    print(result["total"], result["joint"])
