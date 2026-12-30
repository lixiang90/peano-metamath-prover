"""Post-evaluation, on-policy mechanism checks over complete two-generation windows.

These labels are never used to fit the frozen model. Mere future citations
are separated from non-substitutable proof actions and from distinct goals.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from .delayed import credit, load_events
from .horizon import label
from .core import Claim
from .surface import undirected
from .records import checksum, guard, key, load, read, write


def verify_lag(rounds, path):
    """Join each withdrawal to the exact original target and citing action."""
    birth, decisions, returns, work, _ = credit(rounds, 2, 0)
    eligible = {
        (j, n, r["id"]): r for (j, n), rows in work.items() for r, cited, _ in rows if cited
    }
    if len(eligible) != sum(z["cited"] for slots in returns.values() for z in slots):
        raise ValueError("unresolved duplicated citation")
    critical = set()
    blocked = set()
    proved = set()
    for g in rounds:
        for r in g["records"]:
            flags = decisions[g["generation"], r["id"]]
            if any(flags[k] != r[k] for k in flags):
                raise ValueError("maturity flags changed")
            if r["steps"] and r["mode"] != "direct" and not flags["repeated"]:
                proved.add((g["generation"], r["id"]))
    for alt in load(path / "without.jsonl.gz"):
        j, n, i = alt["g"], alt["hidden"], alt["target"]
        prior = eligible.pop((j, n, i))
        if (
            alt["lag"] != j - birth[n]
            or not alt["cited"]
            or alt["audit"]
            or alt["original"] != len(prior["steps"])
            or n in alt["steps"]
        ):
            raise ValueError("unlinked withdrawal")
        slot = returns[n][j - birth[n] - 1]
        if alt["steps"]:
            slot.update(replaceable=1, saved=len(alt["steps"]) - alt["original"])
        else:
            slot.update(
                needed=1,
                needed_structural=int(prior["mode"] == "structural"),
                needed_kept=int(label(prior) in rounds[j - 1]["kept"]),
            )
            critical.add((j, i))
        blocked.add((j, i))
    if eligible or not critical <= blocked <= proved:
        raise ValueError("not all observed citations were tested")
    return returns, critical, blocked, proved


def inspect(path, history):
    meta = read(path / "report.json")
    if (meta["horizon"], meta["controls"], meta["source"]) != (2, 0, history["name"]):
        raise ValueError("wrong post-exploration source")
    rounds = load_events(path)
    counts = Counter()
    expected = {n["name"]: n for n in history["discoveries"]}
    returns, critical, blocked, proved = verify_lag(rounds, path)
    counts.update(
        fresh_proofs=len(proved),
        distinct_citing_targets=len(blocked),
        distinct_critical_targets=len(critical),
        trials=meta["trials"],
        seconds=meta["seconds"],
    )
    if set(returns) != {k for k, v in expected.items() if v["full_window"]}:
        raise ValueError("wrong exposure window")
    details = []
    positions = {}
    for position, proposal in enumerate(rounds[0]["pool"], 1):
        positions.setdefault(undirected(Claim.read(proposal["q"])), position)
    for g in rounds:
        for r in g["records"]:
            if not r["mature"]:
                continue
            n = label(r)
            slots = returns[n]
            if (
                list(map(dict, slots)) != r["returns"]
                or key(expected[n]["statement"]) != key(r["q"])
                or g["generation"] != expected[n]["generation"]
            ):
                raise ValueError("unrecognized post-evaluation observation")
            z = Counter()
            for y in slots:
                z.update(y)
            late = not slots[0]["needed"] and slots[1]["needed"] > 0
            if z["needed"] + z["replaceable"] != z["cited"]:
                raise ValueError("partial withdrawal")
            discovered = expected[n]
            counts.update(
                mature=1,
                opportunities=z["opportunities"],
                used=z["cited"],
                replaceable=z["replaceable"],
                critical=z["needed"],
                late=int(late),
                any_cited=int(bool(z["cited"])),
                any_needed=int(bool(z["needed"])),
                new_formula=int(discovered["new_formula"]),
                new_needed=int(bool(discovered["new_formula"] and z["needed"])),
                new_label_needed=int(bool(discovered["new_label"] and z["needed"])),
                critical_admissions=z["needed_kept"],
            )
            details.append(
                dict(
                    name=n,
                    generation=g["generation"],
                    returns=slots,
                    critical=z["needed"],
                    late=late,
                    novel=discovered["new_formula"],
                    family=undirected(Claim.read(r["q"])),
                    first_rank=positions.get(undirected(Claim.read(r["q"])))
                    if g["generation"] == 1
                    else None,
                )
            )
    if counts["trials"] != counts["used"]:
        raise ValueError("unlinked replay")
    return dict(source=checksum(path / "report.json"), counts=counts, records=details)


def run(a):
    guard(a.audit, a.source, a.out)
    audit = read(a.audit)
    report = read(a.source / "summary.json")
    by_arm = defaultdict(dict)
    totals = defaultdict(Counter)
    families = defaultdict(lambda: defaultdict(Counter))
    promoted = defaultdict(lambda: defaultdict(Counter))
    for arm in ("short", "value"):
        for seed, world in audit["worlds"][arm].items():
            p = a.source / world["name"]
            if report["worlds"][p.name] != checksum(p / "report.json"):
                raise ValueError("changed removal report")
            result = inspect(p, world)
            for item in result["records"]:
                if item["generation"] == 1:
                    n = audit["worlds"]["short"][seed]["trace"][0]["committed"]
                    tag = "in_short_prefix" if item["first_rank"] <= n else "beyond_short_prefix"
                    promoted[arm][tag].update(
                        count=1, critical=item["critical"], positive=int(item["critical"] > 0)
                    )
                families[arm][item["family"]].update(
                    count=1,
                    critical=item["critical"],
                    positive=int(item["critical"] > 0),
                    cited=sum(x.get("cited", 0) for x in item["returns"]),
                )
            by_arm[arm][seed] = result
            totals[arm].update(result["counts"])
        print(arm, totals[arm])
    if len(report["worlds"]) != 2 * len(audit["seeds"]):
        raise ValueError("missing pair or unexpected policy")
    write(
        a.out,
        dict(
            audit=checksum(a.audit),
            source=checksum(a.source / "summary.json"),
            totals=totals,
            families=families,
            first_round=promoted,
            worlds=by_arm,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("audit", "source", "out"):
        p.add_argument(k, type=Path)
    run(p.parse_args())
