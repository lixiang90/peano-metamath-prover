"""Fork a completed experiment without changing its first four generations.

No external problem or model score is an input. Both arms continue from the
precise chronological prefix, including all pool and outcome ledgers.
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path

from .horizon import World, read_world
from .records import checksum, guard, read, write


def continuation(spec, decision, extra=2):
    old = World(**spec)
    new = World(**decision)
    if extra <= 0 or replace(old, generations=old.generations + extra) != new:
        raise ValueError("improper continuation")
    return new


def fork(root, plan, out, *, check=False):
    guard(root, plan, out)
    sources = {}
    for directory in ("main0", "main1"):
        for row in read(root / directory / "plan.json"):
            key = row["name"]
            if key in sources:
                raise ValueError("ambiguous name")
            if key.endswith(("_short", "_value")):
                sources[key] = root / directory / key
    branches = read(plan)
    if (
        not sources
        or len(branches) != len(sources)
        or {r["name"] for r in branches} != set(sources)
    ):
        raise ValueError("continue all paired arms exactly once")
    if not check:
        out.mkdir(parents=True, exist_ok=False)
    receipts = {}
    for record in branches:
        source = sources[record["name"]]
        old = read_world(source)
        new = continuation(old["spec"], record)
        old_gen = old["spec"]["generations"]
        target = out / new.name
        prefix = dict(
            spec=new.public(), origin=old["origin"], model=old["model"], rounds=old["rounds"]
        )
        if check:
            done = read_world(target)
            if (
                done["resumed_rounds"] != old_gen
                or done["rounds"][:old_gen] != old["rounds"]
                or any(done[k] != prefix[k] for k in ("spec", "model", "origin"))
            ):
                raise ValueError("prefix changed")
        else:
            target.mkdir(exist_ok=False)
            for j in range(1, old_gen + 1):
                for kind in ("p", "g"):
                    p = source / f"{kind}{j}.jsonl.gz"
                    with (target / p.name).open("xb") as f:
                        f.write(p.read_bytes())
            write(target / "progress.json", prefix)
        receipts[new.name] = checksum(source / "world.json")
    if check:
        if receipts != read(out / "fork.json"):
            raise ValueError("changed parent run")
    else:
        write(out / "fork.json", receipts)
    print("checked" if check else "prepared", len(receipts), "continuations")


def summarize(audit, report, original=None):
    # A signed comparison with the four-generation result must reproduce every
    # score that was already mature there. No old score is updated in place.
    if set(audit["seeds"]) != {int(k) for k in report["worlds"]["short"]}:
        raise ValueError("wrong cohort")
    out = {}
    for arm in ("short", "value"):
        groups = defaultdict(Counter)
        distinct = defaultdict(set)
        novel = []
        for seed, w in audit["worlds"][arm].items():
            disclosures = report["worlds"][arm][seed]["records"]
            obs = {r["name"]: r for r in disclosures}
            if original is not None:
                old = original["worlds"][arm][seed]["records"]
                early = [r for r in disclosures if r["generation"] <= 2]
                if early != old:
                    raise ValueError("inconsistent history for already observed outcomes")
            if {d["name"] for d in w["discoveries"] if d["full_window"]} != set(obs):
                raise ValueError("unexpected return coverage")
            for d in w["discoveries"]:
                if not d["full_window"]:
                    continue
                r = obs[d["name"]]
                if d["new_formula"] != r["novel"] or d["generation"] != r["generation"]:
                    raise ValueError("mismatched maturity label")
                birth = "first" if r["generation"] <= 2 else "next"
                seen = "unseen" if r["novel"] else "seen"
                counts = Counter()
                for slot in r["returns"]:
                    counts.update(slot)
                additions = dict(
                    admissions=1,
                    opportunities=counts["opportunities"],
                    cited=counts["cited"],
                    needed=counts["needed"],
                    direct_children=counts["kept"],
                    critical_children=counts["needed_kept"],
                    cited_any=int(counts["cited"] > 0),
                    needed_any=int(counts["needed"] > 0),
                    late=int(r["late"]),
                )
                for tag in (birth, birth + "_" + seen, seen, "all"):
                    groups[tag].update(additions)
                    distinct[tag].add(r["family"])
                if r["novel"]:
                    novel.append(
                        dict(
                            seed=int(seed),
                            name=r["name"],
                            statement=d["statement"],
                            generation=r["generation"],
                            family=r["family"],
                            returns=r["returns"],
                        )
                    )
        for k, v in groups.items():
            v["families"] = len(distinct[k])
        out[arm] = dict(groups=groups, novel=novel)
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("fork")
    for k in ("root", "plan", "out"):
        c.add_argument(k, type=Path)
    c.add_argument("--check", action="store_true")
    z = sub.add_parser("inspect")
    z.add_argument("root", type=Path)
    z.add_argument("prefix", choices=("tail", "switch", "shuffle"))
    a = p.parse_args()
    if a.cmd == "fork":
        fork(a.root, a.plan, a.out, check=a.check)
    else:
        guard(a.root)

        def source(n):
            return a.root / f"{n}.json"

        study = source(a.prefix + "Audit")
        credit = source(a.prefix + "Post")
        old = source("postAudit") if a.prefix == "tail" else None
        post = read(credit)
        if post["audit"] != checksum(study):
            raise ValueError("unlinked reports")
        summary = summarize(read(study), post, read(old) if old else None)
        for arm, v in summary.items():
            print(arm, v["groups"].get("unseen", {}))
        write(source(a.prefix + "Exposure"), summary)
