"""Intersect fixed rule IDs across two independent ledgers, with the same theory and arm."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from evolution.ledger import checksum, read, write
from evolution.proof import Derivation
from .common import HERE, require
from .lock import load_lock


def grade(first, second, inventory, rows):
    per = Counter()
    detail = {}
    for j in inventory:
        label = str(j)
        x = first.get(label, dict(cases=[], pairs={}))
        y = second.get(label, dict(cases=[], pairs={}))
        old = "independent" in x["pairs"]
        new = "independent" in y["pairs"]
        active = bool(y["cases"])
        per.update(
            slots=1,
            first=int(old),
            second=int(new),
            both=int(old and new),
            previously_critical=int(bool(x["cases"])),
            now_critical=int(active),
            new_repeat=int(new and not old),
            repeated_after_critical=int(new and bool(x["cases"])),
            previously_absent=int(new and not x["cases"]),
            observed_again=int(old and active),
            prior_use_second=int(old) * len(y["cases"]),
            uses=len(y["cases"]),
        )
        if old and new:
            d = Derivation.read(rows[j]["derivation"])
            per.update(
                fresh=int(rows[j]["fresh"]),
                closed=int(not d.q.premises),
                larger=int(sum(v >= 0 for v in d.path) >= 3),
                distinct_in_both=int("different" in x["pairs"] and "different" in y["pairs"]),
                strong_both=int("strong" in x["pairs"] and "strong" in y["pairs"]),
                detour_both=int("detour" in x["pairs"] and "detour" in y["pairs"]),
            )
            detail[label] = [x["pairs"]["independent"], y["pairs"]["independent"]]
    return per, detail


def main():
    p = ArgumentParser(description=__doc__)
    for k in ["out", "first", "second"]:
        p.add_argument(k, type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    a = p.parse_args()
    if a.out.exists():
        raise FileExistsError(a.out)
    ref = load_lock(a.lock)
    lock = checksum(a.lock / "lock.json")
    left, right = [read(f / "plan.json") for f in (a.first, a.second)]
    if any(v["lock"] != lock for v in (left, right)) or left["source"] == right["source"]:
        raise ValueError("wrong experiments")
    if any(
        left["experiment"][k] != right["experiment"][k]
        for k in ("quota", "prior", "budget", "decisions", "guide", "access", "cap")
    ):
        raise ValueError("changed inference conditions")
    totals = {}
    systems = {}
    pairs = {}
    for n in ref["systems"]:
        require(a.first, n)
        require(a.second, n)
        rows = read(a.lock / "banks" / (n + ".json.gz"))["bank"]
        choices = read(a.lock / "admit" / (n + ".json"))
        x, y = [read(src / n / "evidence.json.gz")["by_rule"] for src in (a.first, a.second)]
        systems[n] = {}
        pairs[n] = {}
        for name in right["experiment"]["arms"]:
            report, samples = grade(x[name], y[name], choices[name], rows)
            systems[n][name] = report
            totals.setdefault(name, Counter()).update(report)
            pairs[n][name] = samples
    write(
        a.out,
        dict(
            lock=lock,
            first=checksum(a.first / "complete.json"),
            second=checksum(a.second / "complete.json"),
            totals=totals,
            systems=systems,
            pairs=pairs,
        ),
    )
    for name, r in totals.items():
        print(
            name, *[r[k] for k in ("first", "second", "both", "observed_again", "fresh", "strong_both")]
        )
