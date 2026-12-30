"""Audit proof diversity, exact specializations and unseen reasoning patterns.

This is an analysis pass on committed results. It cannot influence the ranking.
Newness is computed against entire recorded training paths, not all possible
subtrees, logically equivalent theorems, or the mathematics literature.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from .archive_patterns import skeleton
from .experiment import cohort
from .known import Inventory
from .ledger import checksum, key, read, stop, write
from .lineage import LibraryCost
from .proof import Derivation, replay
from .study import basis, grammar
from .terms import Clause


def pilot(paths, system, g, with_open):
    note = read(paths / system / "inventory.json")
    data = paths / system / "patterns.json.gz"
    opened = paths / system / "open.json.gz"
    if (
        checksum(paths / system / "inventory.json") != read(paths / "complete.json")["systems"][system]
        or checksum(data) != note["proofs"]
        or checksum(opened) != note["fresh"]
    ):
        raise ValueError("altered inventory")
    old = {tuple(k) for k, t, u in read(data) if t or (with_open and u)}
    additional = Inventory(g, [Clause.read(x) for x in read(opened)] if with_open else [])
    return old, additional


def method_order(path):
    ids = {}
    return tuple(-1 if s < 0 else ids.setdefault(s, len(ids)) for s in path)


def category(info, record):
    totals = Counter()
    seen = set()
    family = Counter()
    depths = []
    for row in record:
        k = row["pattern"]
        family[k] += 1
        unseen = row["unknown"] and not row["direct"]
        if unseen:
            seen.add(k)
        depths.append(row["depth"])
        totals.update(
            solved=1,
            prior=int(not row["unknown"]),
            direct=int(row["direct"]),
            novel=int(unseen),
            newshape=int(unseen and row["newshape"]),
            newclosed=int(unseen and row["closed"]),
            deep=int(unseen and row["depth"] >= 5),
        )
    return dict(
        totals,
        unique=len(family),
        unique_novel=len(seen),
        maximum=max(family.values(), default=0),
        max_depth=max(depths, default=0),
        top10=sum(c for k, c in family.most_common(10)),
        effective=(len(record) ** 2 / sum(v * v for v in family.values()) if record else 0),
        nameless=len({row["tree"] for row in record}),
    )


def evaluate(a):
    summary = read(a.summary)
    ranks = read(a.ranks / "ranking.json.gz")
    commit = read(a.ranks / "commit.json")
    if (
        commit["rows"] != checksum(a.ranks / "ranking.json.gz")
        or summary["rank"] != checksum(a.ranks / "commit.json")
        or summary["run"] != checksum(a.search / "complete.json")
        or summary["panel"] != checksum(a.panel / "complete.json")
    ):
        raise ValueError("different measurements")
    planned = read(a.panel / "plan.json")["systems"]
    results = defaultdict(list)
    by_name = defaultdict(lambda: defaultdict(list))
    by_seed = defaultdict(Counter)
    lookups = defaultdict(dict)
    registry = read(a.panel / "complete.json")
    for n, config in planned.items():
        stop()
        book = read(a.panel / n / "panel.json")
        if checksum(a.panel / n / "panel.json") != registry["systems"][n]:
            raise ValueError("different panel")
        g = grammar(basis(a.root, n))
        old, idx = pilot(a.history, n, g, config["config"].get("partition") == "test")
        known = LibraryCost(g, [])
        for t, receipt in cohort(a.search, "search"):
            if t["name"] != n:
                continue
            s = str(t["seed"])
            if "verifier" not in receipt["check"]:
                raise ValueError("unverified")
            group = ranks[n]["problems"][s]
            path = a.panel / "public" / n / (s + ".json.gz")
            hidden = a.panel / "hidden" / n / (s + ".json.gz")
            if (
                checksum(path) != t["job"]["public"]
                or group["public"] != t["job"]["public"]
                or checksum(hidden) != book["files"][s]["hidden"]
            ):
                raise ValueError("different trial")
            qlist = read(path)
            source = read(hidden)["samples"]
            solved = read(a.search / n / s / "answers.json.gz")["results"]
            for arm in a.methods:
                if t["plan"]["arms"][arm]["using"] != "base":
                    raise ValueError("need primitive actions")
                for j, ((steps, *_), _) in enumerate(solved[arm]):
                    if not steps:
                        continue
                    q = Clause.read(qlist[j])
                    if not all(-i - 1 in steps for i in range(len(q.premises))):
                        continue
                    meta = source[j]["meta"]
                    if q.tag() != meta["tag"]:
                        raise ValueError("different statement")
                    proof = Derivation(q, tuple(steps))
                    replay(g, g.blueprints, proof)
                    costs = known.compute(proof)
                    if costs.calls > read(a.history / "plan.json")["max_calls"]:
                        raise ValueError("truncated archive")
                    pattern = skeleton(steps)
                    letter = key((n, pattern))
                    row = dict(
                        system=n,
                        seed=int(s),
                        index=j,
                        mechanism=meta["mode"],
                        closed=not q.premises,
                        unknown=pattern not in old,
                        direct=idx.prior(q) is not None,
                        newshape=meta["newshape"],
                        calls=costs.calls,
                        depth=costs.depth,
                        pattern=letter,
                        tree=key(method_order(pattern)),
                    )
                    labels = [arm, arm + "." + meta["mode"]]
                    for mode, seq in group["ranking"].items():
                        if j in seq[: group["quota"]]:
                            labels.append(arm + "_" + mode)
                    for label in labels:
                        by_name[n][label].append(row)
                        results[label].append(row)
                        by_seed[s][label] += int(row["unknown"] and not row["direct"])
                    lookups[n][letter] = pattern
    for k in a.methods:
        if summary["total"][k]["complete"] != len(results[k]):
            raise ValueError("incomplete results")
    return dict(
        totals={k: category(k, c) for k, c in results.items()},
        systems={n: {k: category(k, c) for k, c in group.items()} for n, group in by_name.items()},
        by_seed=by_seed,
        examples={k: results[k] for k in a.methods},
        codes=lookups,
        summary=checksum(a.summary),
        archive=checksum(a.history / "complete.json"),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for field in ("root", "history", "panel", "search", "summary", "ranks", "out"):
        p.add_argument(field, type=Path)
    p.add_argument("--methods", nargs="+", default=["policywide", "freqwide"])
    a = p.parse_args()
    result = evaluate(a)
    write(a.out, result)
    for k, t in result["totals"].items():
        if k.startswith("policywide"):
            print(k, t["solved"], t["unique"], t["novel"], t["unique_novel"], t["direct"])
