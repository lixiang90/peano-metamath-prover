"""Counterfactual removal/sufficiency tests for each called acquisition."""

import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path

from .cascade import attempt
from .core import Arena, Claim, Game, export, freeze, label_for
from .finite import Agenda
from .interfaces import Tools
from .mutate import Proposal
from .records import guard, read, write, load, dump, checksum, check_time
from .sieve import visible


def run(a):
    guard(a.base, a.before, a.after, a.trial, a.check, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    before = Arena(a.base, a.before)
    after = Arena(a.base, a.after)
    inputs = read(a.trial / "analysis.json")
    checked = read(a.check)
    if (
        inputs["libraries"][1:] != [before.base, after.base]
        or inputs["groups"] != checked["groups"]
        or checksum(a.trial / "distinct.jsonl.gz") != checked["data"]
    ):
        raise ValueError("unconfirmed comparison")
    sg = inputs["groups"]["fresh"]
    gained = set(sg["gained"])
    lost = set(sg["lost"])
    delta = frozenset(set(after.labels) - set(before.labels))
    if delta != set(inputs["prefix"]) or any(after.arities[n] for n in delta):
        raise ValueError("supports only new closed judgments")
    cfg = inputs["config"]
    maps = Tools(before).maps

    @lru_cache(maxsize=128)
    def policy(added):
        return Agenda(Tools(visible(after, set(before.labels) | set(added)), maps=maps))

    log = []
    matrix = {n: Counter() for n in sorted(delta)}
    registrations = {}
    counts = Counter()
    for r in load(a.trial / "distinct.jsonl.gz"):
        if r["id"] not in gained | lost:
            continue
        check_time()
        target = Claim.read(r["q"])
        claim = Claim.read(r["raw"])
        item = Proposal(**{k: freeze(v) for k, v in r["source"].items()})
        job = (target, claim, r["expose"])
        used = delta & set(r["after"]["steps"])
        cases = {}

        def once(subset):
            subset = frozenset(subset)
            if subset not in cases:
                arm = policy(subset)
                result = attempt(arm, job, item, cfg["cap"], cfg["rounds"])
                result.pop("inside", None)
                if result["steps"]:
                    path = result["steps"]
                    name = label_for(target, path)
                    if set(path) - set(arm.tools.lib.labels) or not Game(
                        arm.tools.lib, target
                    ).complete(path):
                        raise ValueError("unknown dependency")
                    registrations[name] = (name, target, path)
                    result["label"] = name
                cases[subset] = result
            return bool(cases[subset]["steps"])

        for name, subset in (("before", frozenset()), ("after", delta)):
            once(subset)
            if (
                tuple(cases[subset]["steps"]) != tuple(r[name]["steps"])
                or cases[subset]["mode"] != r[name]["mode"]
            ):
                raise ValueError(f"failed to replicate {name} {r['id']}")
        if r["id"] in gained:
            counts["gained"] += 1
            counts["sufficient_joint"] += once(used)
            for n in sorted(used):
                m = matrix[n]
                m["used"] += 1
                leave = once(delta - {n})
                only = once({n})
                m["still_solved_without"] += leave
                m["required_in_search"] += int(not leave)
                m["sufficient_alone"] += only
                m["both"] += int(not leave and only)
        else:
            counts["lost"] += 1
            for n in sorted(delta):
                matrix[n]["loss_recovered_without"] += once(delta - {n})
                matrix[n]["loss_reproduced_alone"] += int(not once({n}))
        log.append(
            dict(
                id=r["id"],
                q=r["q"],
                gained=r["id"] in gained,
                used=sorted(used),
                cases=[dict(subset=sorted(k), **v) for k, v in cases.items()],
            )
        )
        if len(log) % 50 == 0:
            print(len(log), len(registrations), flush=True)
    if counts["gained"] != len(gained) or counts["lost"] != len(lost):
        raise ValueError("unexamined contrast")
    file = a.out / "trials.jsonl.gz"
    dump(file, log)
    cert = export(after, a.out / "proofs.mm", registrations.values())
    write(
        a.out / "summary.json",
        dict(
            counts=counts,
            by_rule=matrix,
            library=after.base,
            experiment=checksum(a.check),
            attempts=sum(len(r["cases"]) for r in log),
            ledger=checksum(file),
            certificate=cert,
        ),
    )
    print(counts, sorted(matrix.items(), key=lambda p: -p[1]["used"])[:2], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "before", "after", "trial", "check", "out"):
        p.add_argument(k, type=Path)
    run(p.parse_args())
