"""Independent public probes for measuring value hidden by self-filtering.

The sites producing these questions must be different training worlds. Donor
search results, chosen additions and weights are never a source of questions.
Only actually attempted *public* goals from the corresponding later round are
re-proved. A donor may never belong to a different fitting fold.
"""

import argparse
import gc
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter

from .chronicle import agenda_for, checked_blocks, verify_blocks
from .core import Arena, Claim, Game
from .delayed import observed
from .records import EXE, check_time, checksum, dump, guard, read, write
from .revisit import solve_task
from .sieve import visible
from .surface import undirected
from .vintage import history


def validation(seed):
    # Partition by the complete world, before any peer exchange or training.
    return (seed // 100) % 5 == 4


def stream(rounds):
    return [
        [{k: r[k] for k in ("id", "q", "source", "seed", "index")} for r in g["records"]]
        for g in rounds
    ]


def choose(rounds, bank, count):
    seed = rounds[0]["seed"]
    seen = set()
    plan = {}
    for g in rounds:
        j = g["generation"]
        if j > 1:
            pool = []
            for src, groups in sorted(bank.items()):
                if src != seed and validation(src) == validation(seed) and len(groups) >= j:
                    pool.extend(groups[j - 1])
            rng = Random(90_000_000 + seed + j)
            rng.shuffle(pool)
            asked = []
            for p in pool:
                if len(asked) == count:
                    break
                ident = undirected(Claim.read(p["q"]))
                if ident in seen:
                    continue
                seen.add(ident)
                asked.append(p)
            plan[j] = asked
        seen.update(undirected(Claim.read(p["q"])) for p in g["records"])
    return plan


def panel(base, prefix, parent, samples, valid, bank, g, work):
    if checksum(prefix) != parent:
        raise ValueError("peer probe with unexpected parent")
    lib = Arena(base, prefix, strict=False)
    full = agenda_for(lib)
    masked = {}
    records = []
    triples = []
    for p in samples:
        check_time(work.parent.parent)
        if p["id"] != Claim.read(p["q"]).identity():
            raise ValueError("invalid donated target")
        params = dict(p, config=g["records"][0]["config"])
        ordinary = solve_task(full, params, allow_missing=True)
        steps = ordinary["steps"]
        q = Claim.read(p["q"])
        if steps:
            triples.append(("peer." + p["id"], q, steps))
        without = {}
        if ordinary["trials"][-1] != "direct":
            for n, lag in valid.items():
                slot = bank[n][lag - 1]
                slot["opportunities"] += 1
                if n not in steps:
                    continue
                if n not in masked:
                    view = visible(lib, set(lib.labels) - {n})
                    masked[n] = agenda_for(view, full.tools.maps)
                ag = masked[n]
                alt = solve_task(ag, params, allow_missing=True)
                if alt["steps"]:
                    a = alt["steps"]
                    if n in a or not Game(ag.tools.lib, q).complete(a):
                        raise ValueError("restored a masked action")
                    triples.append((f"again{len(triples)}." + p["id"], q, a))
                    slot["replaceable"] += 1
                else:
                    slot["needed"] += 1
                slot["cited"] += 1
                without[n] = alt
        records.append(dict(params, result=ordinary, without=without, generation=g["generation"]))
    certs = verify_blocks(lib, work, checked_blocks(lib, triples))
    lib.compile.cache_clear()
    return records, certs


def evaluate(job):
    base, initial, path, out, samples, horizon = job
    begin = perf_counter()
    dest = out / path.name
    if (dest / "report.json").exists():
        raise FileExistsError("completed peer replay")
    dest.mkdir(exist_ok=True)
    rounds, blocks = history(path, initial)
    admissions, _ = observed(rounds, horizon)
    bank = {
        n: [Counter() for _ in range(horizon)]
        for n, i in admissions.items()
        if i + horizon <= len(rounds)
    }
    body = initial.read_bytes()
    results = []
    checks = []
    with TemporaryDirectory(dir=dest) as tmp:
        tmp = Path(tmp)
        prefix = tmp / "prefix.mm"
        for g in rounds:
            j = g["generation"]
            valid = {n: j - admissions[n] for n in bank if 1 <= j - admissions[n] <= horizon}
            if valid and samples[j]:
                prefix.write_bytes(body)
                rows, certs = panel(base, prefix, g["parent"], samples[j], valid, bank, g, tmp)
                gc.collect()
                results.extend(rows)
                checks.append(dict(parent=g["parent"], g=j, parts=certs))
            body += b"".join(blocks[n] for n in g["kept"])
    ledger = dest / "peers.jsonl.gz"
    dump(ledger, results)
    counts = Counter()
    for slots in bank.values():
        for s in slots:
            counts.update(s)
        counts["any_needed"] += any(s["needed"] for s in slots)
        counts["any_cited"] += any(s["cited"] for s in slots)
        counts["observed"] += all(s["opportunities"] > 0 for s in slots)
    write(
        dest / "report.json",
        dict(
            seed=rounds[0]["seed"],
            horizon=horizon,
            checks=checks,
            ledger=checksum(ledger),
            n=len(results),
            totals=counts,
            returns=bank,
            seconds=perf_counter() - begin,
        ),
    )
    return path.name, len(results), counts


def run(a):
    inputs = [a.base, a.initial, a.out, EXE, *a.worlds]
    guard(*inputs)
    a.out.mkdir(parents=True, exist_ok=a.resume)
    bank = {}
    sources = {}
    for p in a.worlds:
        rs, _ = history(p, a.initial)
        s = rs[0]["seed"]
        if not 3500000 <= s < 3600000 or s in bank:
            raise ValueError("peer donors must have unique training seeds")
        bank[s] = stream(rs)
        sources[p] = rs
    jobs = [
        (a.base, a.initial, p, a.out, choose(rs, bank, a.probes), a.horizon)
        for p, rs in sources.items()
    ]
    options = dict(
        donors={p.name: rs[0]["seed"] for p, rs in sources.items()},
        probes=a.probes,
        horizon=a.horizon,
    )
    plan = a.out / "plan.json"
    if plan.exists() and read(plan) != options:
        raise ValueError("changed peer configuration")
    write(plan, options)
    totals = Counter()
    remaining = []
    for job in jobs:
        dest = a.out / job[2].name
        if (dest / "report.json").exists():
            info = read(dest / "report.json")
            if checksum(dest / "peers.jsonl.gz") != info["ledger"]:
                raise ValueError("partial peer probe")
            totals.update(info["totals"])
        else:
            remaining.append(job)
    jobs = remaining
    with ProcessPoolExecutor(
        a.workers, max_tasks_per_child=1, initializer=guard, initargs=tuple(inputs)
    ) as pool:
        for name, n, counts in pool.map(evaluate, jobs):
            totals.update(counts)
            print(name, n, counts["cited"], counts["needed"], flush=True)
    write(
        a.out / "summary.json",
        dict(
            totals=totals,
            worlds={p.name: checksum(a.out / p.name / "report.json") for p in a.worlds},
        ),
    )
    print(totals, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("worlds", type=Path, nargs="+")
    p.add_argument("--horizon", type=int, default=2)
    p.add_argument("--probes", type=int, default=24)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
