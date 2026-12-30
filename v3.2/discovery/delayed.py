"""Mature, per-admission delayed returns and finite-budget rule withdrawals.

Rows with no actual exposure do not receive an outcome. A right-censored
admission keeps its metadata, but never turns into a supervised zero. A rule
withdrawal removes one action from search, not theorems previously proved with
that action. 'needed' always refers to this particular search and budget.
"""

import argparse
import gc
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter

from .chronicle import agenda_for, checked_blocks, verify_blocks
from .core import Arena, Claim, Game
from .horizon import label
from .records import EXE, check_time, checksum, dump, guard, load, read, write
from .revisit import solve_task
from .sieve import visible
from .vintage import history


def observed(rounds, horizon):
    """For each goal keep only the first encounter in chronological order."""
    if horizon < 1:
        raise ValueError("positive horizon required")
    admissions = {}
    prior = set()
    choices = {}
    for g in rounds:
        j = g["generation"]
        kept = set(g["kept"])
        for r in g["records"]:
            name = label(r)
            if name in kept:
                if name in admissions:
                    raise ValueError("repeated admission")
                admissions[name] = j
            choices[j, r["id"]] = dict(
                repeated=r["id"] in prior,
                admitted=name in kept,
                mature=name in kept and j + horizon <= len(rounds),
            )
            prior.add(r["id"])
    return admissions, choices


def requests(rounds, admissions, choices, horizon, controls):
    """Plan replays before seeing withdrawal outcomes.

    For a prespecified uniform sample of mature admissions, re-solve *all*
    fresh goals including logged failures, for a bias diagnostic.
    """
    mature = [n for n, j in admissions.items() if j + horizon <= len(rounds)]
    rng = Random(rounds[0]["seed"] + 108_000_000)
    controls = set(rng.sample(sorted(mature), min(controls, len(mature))))
    work = defaultdict(list)
    for g in rounds:
        j = g["generation"]
        for r in g["records"]:
            if choices[j, r["id"]]["repeated"] or r["mode"] in {"direct", "budget"}:
                continue
            steps = set(r["steps"])
            for n in mature:
                lag = j - admissions[n]
                if 1 <= lag <= horizon:
                    work[j, n].append((r, n in steps, n in controls))
    return work, controls


def credit(rounds, horizon, controls=0):
    admissions, choices = observed(rounds, horizon)
    work, audit = requests(rounds, admissions, choices, horizon, controls)
    by_name = {
        n: [Counter() for _ in range(horizon)]
        for n, j in admissions.items()
        if j + horizon <= len(rounds)
    }
    for (j, n), rows in work.items():
        slot = by_name[n][j - admissions[n] - 1]
        for r, used, selected in rows:
            slot["opportunities"] += 1
            if used:
                slot["cited"] += 1
                slot["structural"] += int(r["mode"] == "structural")
                slot["kept"] += int(label(r) in rounds[j - 1]["kept"])
                slot["steps"] += r["steps"].count(n)
    return admissions, choices, by_name, work, audit


def withdraw(base, initial, rounds, blocks, counter, work, admissions, out):
    """Reconstruct the then-current prefix, hide one action, and solve again."""
    records = []
    certificates = []
    body = initial.read_bytes()
    meter = Counter()
    with TemporaryDirectory(dir=out) as tmp:
        tmp = Path(tmp)
        for g in rounds:
            j = g["generation"]
            selected = [
                n
                for (i, n) in work
                if i == j and any(cited or audit for r, cited, audit in work[i, n])
            ]
            if selected:
                check_time(out.parent)
                prefix = tmp / "parent.mm"
                prefix.write_bytes(body)
                if checksum(prefix) != g["parent"]:
                    raise ValueError("not the actual historic prefix")
                # Strictness is provided by history(), exact digest above,
                # token_mm during Arena() and by the official check of replays.
                lib = Arena(base, prefix, strict=False)
                transforms = agenda_for(lib).tools.maps
                triples = []
                for n in sorted(selected):
                    check_time(out.parent)
                    lag = j - admissions[n]
                    slot = counter[n][lag - 1]
                    if n not in lib.rules or lag <= 0:
                        raise ValueError("withdrawal outside the opportunity window")
                    restricted = visible(lib, set(lib.labels) - {n})
                    ag = agenda_for(restricted, transforms, meter)
                    for r, cited, audit in work[j, n]:
                        if not cited and not audit:
                            continue
                        check_time(out.parent)
                        q = Claim.read(r["q"])
                        if cited and not Game(lib, q).complete(r["steps"]):
                            raise ValueError("unverified original path")
                        alt = solve_task(ag, r, allow_missing=True)
                        steps = alt["steps"]
                        if n in steps or (steps and not Game(restricted, q).complete(steps)):
                            raise ValueError("withdrawn rule returned to the proof")
                        if steps:
                            triples.append((f"without{len(records)}." + r["id"], q, steps))
                        if cited:
                            if not steps:
                                slot["needed"] += 1
                                slot["needed_structural"] += int(r["mode"] == "structural")
                                slot["needed_kept"] += int(label(r) in g["kept"])
                            else:
                                slot["replaceable"] += 1
                                slot["saved"] += len(steps) - len(r["steps"])
                        if audit:
                            slot["audited"] += 1
                            slot["gain"] += int(bool(r["steps"]) and not steps)
                            slot["loss"] += int(bool(steps) and not r["steps"])
                        records.append(
                            dict(
                                g=j,
                                target=r["id"],
                                hidden=n,
                                lag=lag,
                                cited=cited,
                                audit=audit,
                                original=len(r["steps"]),
                                **alt,
                            )
                        )
                checks = verify_blocks(lib, tmp, checked_blocks(lib, triples))
                certificates.append(dict(g=j, parent=g["parent"], parts=checks))
                lib.compile.cache_clear()
                del lib, ag, transforms, restricted
                gc.collect()
            body += b"".join(blocks[n] for n in g["kept"])
    return records, certificates, meter


def describe(rounds, choices, by_name, audit):
    counts = Counter()
    for g in rounds:
        for r in g["records"]:
            n = label(r)
            z = choices[g["generation"], r["id"]]
            counts["attempted"] += 1
            counts["repeated"] += z["repeated"]
            counts["structural"] += int(r["mode"] == "structural")
            counts["admitted"] += z["admitted"]
            counts["censored"] += z["admitted"] and not z["mature"]
            if not z["mature"]:
                continue
            counts["mature"] += 1
            slots = by_name[n]
            counts["audits"] += n in audit
            for field in ("cited", "needed", "structural", "kept", "needed_kept"):
                counts["any_" + field] += any(s[field] > 0 for s in slots)
                counts["late_" + field] += not slots[0][field] and any(s[field] for s in slots[1:])
            for s in slots:
                if s["needed"] + s["replaceable"] != s["cited"]:
                    raise ValueError("unaccounted replay")
                counts.update({"total_" + k: v for k, v in s.items()})
    return counts


def process(args):
    base, initial, folder, out, horizon, controls = args
    check_time(out)
    started = perf_counter()
    rounds, blocks = history(folder, initial)
    name = folder.name
    paths = out / name
    if (paths / "report.json").exists():
        raise FileExistsError("completed time window")
    paths.mkdir(exist_ok=True)
    admissions, choices, by_name, work, audit = credit(rounds, horizon, controls)
    ledger, certs, meter = withdraw(base, initial, rounds, blocks, by_name, work, admissions, paths)
    counts = describe(rounds, choices, by_name, audit)
    for g in rounds:
        for r in g["records"]:
            r.update(choices[g["generation"], r["id"]])
            r["returns"] = by_name[label(r)] if r["mature"] else None
    log = paths / "without.jsonl.gz"
    stream = paths / "events.jsonl.gz"
    dump(log, ledger)
    dump(stream, rounds)
    report = dict(
        source=name,
        seed=rounds[0]["seed"],
        horizon=horizon,
        controls=controls,
        audit=sorted(audit),
        totals=counts,
        trials=len(ledger),
        search=meter,
        without=checksum(log),
        events=checksum(stream),
        checks=certs,
        seconds=perf_counter() - started,
    )
    write(paths / "report.json", report)
    return name, counts


def load_events(path):
    report = read(path / "report.json")
    for name in ("events", "without"):
        if checksum(path / f"{name}.jsonl.gz") != report[name]:
            raise ValueError("changed delayed events")
    return list(load(path / "events.jsonl.gz"))


def run(a):
    inputs = [a.base, a.initial, a.out, EXE, *a.worlds]
    guard(*inputs)
    if len({p.name for p in a.worlds}) != len(a.worlds):
        raise ValueError("duplicate trajectory")
    if a.controls < 0:
        raise ValueError("invalid number of controls")
    a.out.mkdir(parents=True, exist_ok=a.resume)
    jobs = []
    for p in a.worlds:
        dest = a.out / p.name
        if a.resume and (dest / "report.json").is_file():
            old = read(dest / "report.json")
            if (old["controls"], old["horizon"]) != (a.controls, a.horizon):
                raise ValueError("changed configuration")
            load_events(dest)
            continue
        jobs.append((a.base, a.initial, p, a.out, a.horizon, a.controls))
    with ProcessPoolExecutor(
        a.workers, max_tasks_per_child=1, initializer=guard, initargs=tuple(inputs)
    ) as pool:
        for name, counts in pool.map(process, jobs):
            print(name, counts["mature"], counts["total_cited"], counts["total_needed"], flush=True)
    stats = Counter()
    for p in a.worlds:
        stats.update(read(a.out / p.name / "report.json")["totals"])
    write(
        a.out / "summary.json",
        dict(
            totals=stats,
            worlds={p.name: checksum(a.out / p.name / "report.json") for p in a.worlds},
        ),
    )
    print(stats, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("worlds", type=Path, nargs="+")
    p.add_argument("--horizon", type=int, default=2)
    p.add_argument("--controls", type=int, default=1)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
