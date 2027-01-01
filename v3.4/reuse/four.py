"""Matched-bank persistence under a change of inference algorithm.

Select one independent event from each half of *both* prospective studies.
No scoring by total frequency or joining different admission strategies.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

from evolution.ledger import checksum, key, read, stop, write
from .burden import external_core
from .common import HERE, PREV, SYSTEMS, load_base, raw, questions, require
from .diagnostics import Event
from .evidence import unrelated
from .lock import load_lock
from .transfer import reference


def four(g, qs, parts, distinct=False, skeleton=False):
    """One consistent clique of four. Pairwise success on disjoint pairs won't do."""
    if len(parts) != 4:
        raise ValueError("exactly four periods required")
    return clique(g, qs, parts, distinct, skeleton)


def clique(g, qs, parts, distinct=False, skeleton=False):
    """Choose one per cohort, with the same witnesses for every constraint."""
    if not parts or not all(parts):
        return None
    arities = [len(q.premises) for q in raw(g)]

    @lru_cache(maxsize=65536)
    def structure(program):
        return external_core(arities, program)[0]

    @lru_cache(maxsize=65536)
    def compatible(u, v):
        if distinct and u.instance == v.instance:
            return False
        if skeleton and structure(u.context) == structure(v.context):
            return False
        return unrelated(g, qs, u, v)

    def find(todo, found):
        if not todo:
            return found
        k = min(todo, key=lambda j: len(todo[j]))
        for x in todo[k]:
            keep = {}
            for j, ys in todo.items():
                if j == k:
                    continue
                keep[j] = [v for v in ys if compatible(x, v)]
                if not keep[j]:
                    break
            else:
                result = find(keep, {**found, k: x})
                if result:
                    return result
        return None

    result = find(dict(enumerate(parts)), {})
    return [result[k] for k in range(len(parts))] if result else None


def load_periods(root, number, n, lock):
    names = {
        6: ("transfer", "challenged", "future-pressure"),
        8: ("shelter", "safe-score", "safe-pressure"),
        10: ("renewaltest", "quality-score", "quality-pressure"),
        11: ("horizon", "balance-score", "balance-pressure"),
    }
    source, score, pressure = names[number]
    if (root / score).is_dir():
        base = root
        audit = root
    elif number == 6:
        base = root / "prospective"
        audit = root / "prospective-roles"
    else:
        base = audit = root / source
    roles = audit / ("roles" + str(number))
    summary = base / score
    other = base / pressure
    for directory in (summary, other, roles):
        require(directory, n)
    plan = read(roles / "plan.json")
    public = base / source / "public"
    if (
        plan["score"] != checksum(summary / "complete.json")
        or plan["pressure"] != checksum(other / "complete.json")
        or plan["questions"][n] != checksum(public / n / "questions.json.gz")
        or plan["lock"] != lock
        or plan["limit"] is not None
        or plan["generation"]["stage"] != source
    ):
        raise ValueError("unmatched evidence")
    return dict(
        plan=plan,
        qs=questions(public, n),
        events=read(summary / n / "events.json.gz")["groups"],
        roles=read(roles / n / "roles.json.gz")["uses"],
        pressure=read(other / n / "details.json.gz")["groups"],
        digest=checksum(roles / "complete.json"),
    )


def fields(data, arm, j, first, begin):
    parts = defaultdict(lambda: [[], []])
    cfg = data["plan"]["config"]
    for row, stable, cycle in data["events"][arm][j]["events"]:
        x = Event(*row)
        t = str(x.target)
        half = int(x.batch >= cfg["split"])
        ev = replace(x, target=first + x.target, batch=begin + x.batch, context=tuple(x.context))
        cases = data["roles"][arm][j]["events"][t]
        hard = data["pressure"][arm][j]["events"][t]["levels"]
        parts["raw"][half].append(ev)
        if not (cases["distinct"] and cases["new"]):
            continue
        parts["local"][half].append(ev)
        if ev.prior or ev.cycle or cycle:
            continue
        parts["clean"][half].append(ev)
        if stable:
            parts["deep"][half].append(ev)
        if hard.get("essential"):
            parts["essential"][half].append(ev)
    return parts


def intersect(g, a, b, left, right):
    ca, cb = a["plan"]["config"], b["plan"]["config"]
    if (
        reference(ca, left) != reference(cb, right)
        or ca["variants"][left]["shelf"] != cb["variants"][right]["shelf"]
        or ca["budget"] != cb["budget"]
        or ca["stress"] != cb["stress"]
    ):
        raise ValueError("not paired on library and budget")
    offset = len(a["qs"])
    qs = a["qs"] + b["qs"]
    if {q.tag() for q in a["qs"]} & {q.tag() for q in b["qs"]}:
        raise ValueError("overlapping problems")
    shared = set(a["roles"].get(left, {})) & set(b["roles"].get(right, {}))
    output = {}
    counts = Counter()
    for j in sorted(shared, key=int):
        stop()
        x = fields(a, left, j, 0, 0)
        y = fields(b, right, j, offset, a["plan"]["generation"]["batches"])
        out = {}
        for label, group, distinct, skel in (
            ("raw", "raw", False, False),
            ("local", "local", False, False),
            ("clean", "clean", False, False),
            ("varied", "clean", True, False),
            ("structural", "clean", True, True),
            ("deep", "deep", False, False),
            ("essential", "essential", False, False),
        ):
            periods = x[group] + y[group]
            if label == "raw" and all(periods):
                counts["all_periods"] += 1
            selected = four(g, qs, periods, distinct, skel)
            if selected:
                out[label] = [e.target - (offset if i >= 2 else 0) for i, e in enumerate(selected)]
                counts[label] += 1
        if out:
            output[j] = out
    return dict(shared=len(shared), counts=counts, uses=output)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--data", type=Path, default=HERE / "evidence")
    p.add_argument("--lock", type=Path, default=HERE / "evidence/future")
    p.add_argument("--root", type=Path, default=PREV)
    a = p.parse_args()
    if a.out.exists():
        raise FileExistsError(a.out)
    load_lock(a.lock)
    lock = checksum(a.lock / "lock.json")
    pairings = {"reuse": "reuse", "count": "count", "extended": "extended"}
    combined = defaultdict(Counter)
    distinct = defaultdict(set)
    rows = {}
    for name in SYSTEMS:
        g = load_base(a.root, name)
        before, after = [load_periods(a.data, i, name, lock) for i in (6, 8)]
        rows[name] = {}
        for k, v in pairings.items():
            info = intersect(g, before, after, k, v)
            combined[k].update(info["counts"])
            combined[k].update(shared=info["shared"])
            for j, items in info["uses"].items():
                for level in items:
                    distinct[level].add((name, j))
            rows[name][k] = info
        print(name, [v["counts"].get("raw", 0) for v in rows[name].values()], flush=True)
    totals = {label: len(values) for label, values in distinct.items()}
    output = dict(
        lock=lock,
        digests=[before["digest"], after["digest"]],
        totals=combined,
        distinct=totals,
        systems=rows,
    )
    write(a.out, output)
    print(combined, totals, key(output))
