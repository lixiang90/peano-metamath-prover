"""Publish a local, searchable index of measured uses. All data are inline.

One example pair per rule and study, never combining evidence from two arms.
Only stages 6–11 share the withdrawal and single-addition protocol used here.
"""

from argparse import ArgumentParser
from collections import defaultdict
import json
from pathlib import Path

from evolution.ledger import checksum, read, stop
from evolution.proof import Derivation

from .case import show
from .common import HERE, PREV, SYSTEMS, load_base, questions, require
from .diagnostics import Event
from .evidence import unrelated
from .lock import load_lock
from .strengthen import STUDIES
from .transfer import reference

LAYOUT = {
    6: ("prospective", "transfer", "renewed", "challenged"),
    7: ("offspring", "offspring", "descendants", "offspring-score"),
    8: ("shelter", "shelter", "guarded", "safe-score"),
    9: ("strata", "strata", "ladder", "strata-score"),
    10: ("renewaltest", "renewaltest", "qualified-trial", "quality-score"),
    11: ("horizon", "horizon", "weighted-trial", "balance-score"),
}
ORDER = (
    "alternative",
    "host",
    "branch",
    "essential_cross",
    "essential",
    "hard_cross",
    "hard",
    "original_cross",
    "original",
)


def choose(arms):
    """Choose an actual joint witness at the most demanding supported grade."""
    candidates = []
    for arm, info in sorted(arms.items()):
        for k, field in enumerate(("both", "new", "distinct")):
            for at, tier in enumerate(ORDER):
                pair = info["grades"].get(field, {}).get(tier)
                if pair:
                    candidates.append((k, at, arm, pair))
    if not candidates:
        return min(arms), None
    _, _, arm, pair = min(candidates)
    return arm, pair


def describe(g, qs, j, arm, pair, events, ledger, roles, cfg, position):
    base = reference(cfg, arm)
    group = events[arm][str(j)]
    lookup = {e[0]: (Event(*e), stable, cyclic) for e, stable, cyclic in group["events"]}
    if pair is None:
        grades = group["sets"]["raw"]["grades"]
        pair = grades.get("replicated", grades["independent"])
    a, b = [lookup[i][0] for i in pair]
    if not unrelated(g, qs, a, b):
        raise ValueError("dependent showcase")
    cases = []
    for t in sorted(pair, key=lambda i: lookup[i][0].batch):
        ev, hard, cycle = lookup[t]
        record = roles["events"][str(t)]
        before, full = [ledger["answers"][k][t] for k in (base, arm)]
        controls, large = ledger["interventions"][str(t)]
        omit, solo = controls[arm][str(position)]
        if (
            before[0]
            or omit[0]
            or not full[0]
            or not solo[0]
            or hard != (not any(x[0] for x in large[base]))
        ):
            raise ValueError("unsubstantiated gain")
        cases.append(
            dict(
                t=t,
                batch=ev.batch,
                mode=ev.mode,
                question=show(g, qs[t]),
                costs=[r[1:3] for r in (before, full, omit, solo)],
                pressure=[bool(x[0]) for x in large[base]],
                merged=not record["distinct"],
                direct=not record["new"],
                cycle=ev.cycle or cycle,
                archive=bool(ev.prior),
                overlap=ev.overlap,
            )
        )
    cross = (a.batch < cfg["split"]) != (b.batch < cfg["split"])
    valid = all(not (x["merged"] or x["direct"] or x["cycle"] or x["archive"]) for x in cases)
    hard = all(not any(x["pressure"]) for x in cases)
    return dict(
        cases=cases,
        base=base,
        cross=cross,
        clean=valid,
        hard=hard,
        changed=a.instance != b.instance,
        qualified=all(x["t"] in group.get("qualified", []) for x in cases),
    )


def study(data, system, g, stage, book, recovery):
    folder, source, observed, score = LAYOUT[stage]
    audit, bank = STUDIES[stage]
    root = data / folder
    roles = data / audit / ("roles" + str(stage))
    plan = read(roles / "plan.json")
    cfg = plan["config"]
    public = root / source / "public"
    for path in (root / observed, root / score, roles):
        if require(path, system)["base"] != g.info["sha"]:
            raise ValueError("mixed theories")
    if (
        plan["questions"][system] != checksum(public / system / "questions.json.gz")
        or plan["observed"] != checksum(root / observed / "complete.json")
        or plan["score"] != checksum(root / score / "complete.json")
        or plan["lock"] != checksum(data / bank / "lock.json")
    ):
        raise ValueError("different outcomes")
    groups = read(root / score / system / "events.json.gz")["groups"]
    ledger = read(root / observed / system / "ledger.json.gz")
    roles_ = read(roles / system / "roles.json.gz")["uses"]
    qs = questions(public, system)
    index = defaultdict(dict)
    for arm, collection in roles_.items():
        for j, row in collection.items():
            index[int(j)][arm] = row
    cut = len(book["installed"])
    if cfg.get("succession"):
        cut += len(read(data / "future/banks" / (system + ".json.gz"))["bank"])
    if not cfg.get("deferred"):
        admitted = read(data / bank / "admit" / (system + ".json"))
        ids = sorted({j for sub in admitted.values() for j in sub})
    for j, arms in sorted(index.items()):
        arm, pair = choose(arms)
        position = cut + (j if cfg.get("deferred") else ids.index(j))
        details = describe(g, qs, j, arm, pair, groups, ledger, arms[arm], cfg, position)
        item = book["bank"][j]
        proof = Derivation.read(item["derivation"])
        row = recovery.get(bank + "/" + str(j), {}).get("summary")
        entry = dict(
            system=system,
            bank=bank,
            stage=stage,
            j=j,
            arm=arm,
            arms=sorted(arms),
            inputs=len(proof.q.premises),
            formula=show(g, proof.q),
            steps=sum(v >= 0 for v in proof.path),
            method=item.get("method", ""),
            parents=item.get("parents", []),
            recovery=row,
            **details,
        )
        arguments = [bank, folder + "/" + source, folder + "/" + observed, folder + "/" + score]
        chosen = " ".join(str(e["t"]) for e in details["cases"])
        entry["command"] = (
            f"python v3.4/run.py show_transfer outputs/example-{stage}-{system}-{j} "
            + " ".join("v3.4/evidence/" + name for name in arguments)
            + f" {system} {j} --arm {arm} --grade independent --level raw --targets {chosen} --official"
        )
        yield entry


def records(root, data, stages, recheck):
    for label in sorted({STUDIES[i][1] for i in stages}):
        load_lock(data / label)
    if recheck:
        plan = read(recheck / "plan.json")
        for i in stages:
            path = data / STUDIES[i][0] / ("roles" + str(i)) / "complete.json"
            if checksum(path) != plan["roles"][str(i)]:
                raise ValueError("wrong premise audit")
    rows = []
    for n in SYSTEMS:
        g = load_base(root, n)
        recovery = {}
        if recheck:
            require(recheck, n)
            recovery = read(recheck / n / "strength.json.gz")
        for bank in ("future", "children"):
            book = read(data / bank / "banks" / (n + ".json.gz"))
            for stage in stages:
                if bank != STUDIES[stage][1]:
                    continue
                stop()
                rows.extend(study(data, n, g, stage, book, recovery))
        print(n, len(rows))
    return sorted(
        rows,
        key=lambda x: (
            -int(x["clean"] and x["hard"] and x["cross"] and x["changed"]),
            -int(x["clean"]),
            -int(x["cross"]),
            -int(x["hard"]),
            len(x["formula"]["statement"]),
            x["stage"],
            x["j"],
        ),
    )


def render(rows):
    text = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    tpl = (HERE / "reuse/gallery.html").read_text(encoding="utf8")
    if tpl.count("%%ROWS%%") != 1:
        raise ValueError("broken template")
    return tpl.replace("%%ROWS%%", text)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--data", type=Path, default=HERE / "evidence")
    p.add_argument("--root", type=Path, default=PREV)
    p.add_argument("--recheck", type=Path)
    p.add_argument("--studies", type=int, nargs="+", default=sorted(LAYOUT), choices=sorted(LAYOUT))
    a = p.parse_args()
    rows = records(a.root, a.data, a.studies, a.recheck)
    if not rows or len({(x["stage"], x["system"], x["j"]) for x in rows}) != len(rows):
        raise ValueError("missing or duplicate records")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_bytes(render(rows).encode("utf8"))
    print(len(rows), len({(x["bank"], x["system"], x["j"]) for x in rows}), checksum(a.out))
