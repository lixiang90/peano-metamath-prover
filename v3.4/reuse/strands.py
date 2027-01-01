"""Inspect genuinely shared proof cores and trace second-generation dependencies."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from evolution.ledger import checksum, key, read, write
from evolution.proof import Derivation, replay, rules
from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    require,
    seal,
)
from .diagnostics import Event, classify
from .lock import load_lock
from .panel import load_shelves
from .topology import skeleton


def joint(g, qs, detail, arm, label, checks, half):
    events = []
    for i in detail["by_rule"][arm][label]["cases"]:
        e = Event(*detail["uses"][str(i)][label])
        v = checks["cases"][str(i)]
        if (
            any(v[t][0] is not None for t in ("symbolic", "long"))
            or e.prior
            or e.cycle
            or v["prior"] is not None
            or any(y[0] is not None for y in v["drop"][arm])
        ):
            continue
        events.append(e)
    return classify(g, qs, events, half)


def measure(job):
    a, n, plan = job
    g = load_base(a.root, n)
    for src, key_ in [(a.score, "scored"), (a.pressure, "pressure")]:
        if checksum(src / "complete.json") != plan[key_] or require(src, n)["base"] != g.info["sha"]:
            raise ValueError("different inputs")
    if checksum(a.source / n / "questions.json.gz") != plan["questions"][n]:
        raise ValueError("other targets")
    qs = questions(a.source, n)
    detail = read(a.score / n / "evidence.json.gz")
    checks = read(a.pressure / n / "checks.json.gz")
    arity = [len(r.statement.premises) for r in g.blueprints]
    inventory = read(a.lock / "banks" / (n + ".json.gz"))
    bank = inventory["bank"]
    old = [Derivation.read(x) for x in inventory["prior"]]
    previous = plan["experiment"].get("committed", 0)
    db = rules(g, old)
    prior_ids = []
    if previous:
        foreground, committed, _, prior_ids = load_shelves(a.ancestor, n, ["distinct"])
        if old != foreground + committed:
            raise ValueError("surprising ancestor")
    choices = read(a.lock / "admit" / (n + ".json"))
    output = {}
    tables = {}
    offset = len(arity) + len(old) - previous
    audited = require(a.pressure, n)["counts"]
    for name, group in detail["by_rule"].items():
        count = Counter()
        shapes = set()
        links = set()
        selected = choices[name]
        cells = {}
        for tag in selected:
            label = str(tag)
            r = bank[tag]
            d = Derivation.read(r["derivation"])
            isnew = previous and "original" not in r
            entry = group.get(label)
            count.update(reserve_selected=int("original" in r), new_selected=int(bool(isnew)))
            if not entry or "independent" not in entry["pairs"]:
                continue
            shape, info = skeleton(arity, d.path)
            shapes.add(shape)
            lineage = r.get("lineage")
            parents = set()
            dependent = False
            used = False
            if lineage is not None and lineage[1][0] == r["derivation"][0]:
                deriv = Derivation.read(lineage[1])
                replay(g, db, deriv)
                parents = {prior_ids[t - offset] for t in deriv.path if t >= offset}
                dependent = bool(lineage[2])
                used = any(t >= offset for t in r["compact"])
                links.update(parents)
            count.update(
                repeated=1,
                joining=int(info["join"] > 0),
                balanced=int(info["balanced"] > 0),
                new_repeated=int(bool(isnew)),
                lineage=int(bool(parents)),
                enabled=int(dependent),
                compact_ancestor=int(used),
                line_join=int(bool(parents) and info["join"] > 0),
            )
            measured = {
                "shape": key(shape),
                "details": info,
                "parents": sorted(parents),
                "enabled": dependent,
                "used": used,
            }
            if name in audited:
                grades = joint(g, qs, detail, name, label, checks, plan["experiment"]["split"])
                if "independent" in grades:
                    uncopied = checks["rule"][label] is None
                    count.update(
                        robust=1,
                        unseen=int(uncopied),
                        unseen_join=int(uncopied and info["join"] > 0),
                        unseen_fresh=int(uncopied and r["fresh"]),
                    )
                    measured.update(audit=grades, unseen=uncopied)
            cells[label] = measured
        count.update(distinct_cores=len(shapes), ancestors=len(links))
        if name in audited and (
            count["robust"] != audited[name].get("combined_independent", 0)
            or count["unseen"] != audited[name].get("fresh_independent", 0)
        ):
            raise ValueError("history recheck mismatch")
        output[name] = count
        tables[name] = cells
    folder = a.out / n
    write(folder / "paths.json.gz", tables)
    seal(folder, dict(system=n, plan=key(plan), base=g.info["sha"], counts=output), ["paths.json.gz"])
    return n, len(qs), sum(v["unseen"] for v in output.values())


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for key_ in ("source", "score", "pressure"):
        p.add_argument(key_, type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--ancestor", type=Path, default=HERE / "evidence/frozen")
    a = p.parse_args()
    ref = load_lock(a.lock)
    if ref.get("ancestor") and ref["ancestor"] != checksum(a.ancestor / "lock.json"):
        raise ValueError("missing prior")
    setup = read(a.score / "plan.json")
    if (
        setup["lock"] != checksum(a.lock / "lock.json")
        or setup["lock"] != read(a.pressure / "plan.json")["lock"]
    ):
        raise ValueError("different predecessor")
    plan = dict(
        origins=origins(a),
        lock=setup["lock"],
        experiment=setup["experiment"],
        scored=checksum(a.score / "complete.json"),
        pressure=checksum(a.pressure / "complete.json"),
        questions=read(a.pressure / "plan.json")["questions"],
    )
    declare(a.out, plan)
    paths = [*bases(a), a.out, a.source, a.score, a.pressure, a.lock, a.ancestor]
    parallel(measure, [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)], paths, a.workers)
    finish(a.out, a.systems)
    total = {name: Counter() for name in setup["experiment"]["arms"]}
    for n in a.systems:
        for name, counts in require(a.out, n)["counts"].items():
            total[name].update(counts)
    write(a.out / "summary.json", total)
    for k, v in total.items():
        print(
            k,
            *[
                v[x]
                for x in (
                    "repeated",
                    "new_repeated",
                    "distinct_cores",
                    "joining",
                    "lineage",
                    "enabled",
                    "unseen",
                )
            ],
        )
