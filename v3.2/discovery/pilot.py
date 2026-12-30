"""Measure useful choices before fitting a network, using only public queries."""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from time import perf_counter

from .core import Arena, Claim, Game, export, label_for
from .records import check_time, checksum, dump, load, read, write, guard
from .search import decision, run
from .official import confirmed


def roster(folder, out, n, seed):
    info = read(folder / "summary.json")
    checked = confirmed(folder / "generated.mm")
    if checked["sha256"] != info["certificate"]["sha256"]:
        raise ValueError("unverified graph")
    out.mkdir(parents=True, exist_ok=False)
    pools = defaultdict(list)
    if checksum(folder / "private.jsonl.gz") != info["files"]["private"]:
        raise ValueError("modified graph")
    for row in load(folder / "private.jsonl.gz"):
        if row["eligible"] and row["status"] in ("closed", "witness"):
            pools[row["seed"]].append(row)
    rng = Random(seed)
    for pool in pools.values():
        rng.shuffle(pool)
    picked = []
    while len(picked) < n and any(pools.values()):
        groups = [p for p in pools if pools[p]]
        rng.shuffle(groups)
        for g in groups:
            picked.append(pools[g].pop())
            if len(picked) >= n:
                break
    dump(out / "trial.jsonl.gz", ({"id": r["id"], "q": r["q"]} for r in picked))
    # Keep the audit fields out of solver inputs.
    write(out / "audit.json", {r["id"]: [r["seed"], r["status"], r["depth"]] for r in picked})
    print("selected", len(picked), flush=True)


def setup(base, extrapath=None):
    global LIB
    guard(base, *([extrapath] if extrapath else []))
    LIB = Arena(base, extrapath)


def answers(query):
    a, guess, large = query
    game = Game(LIB, Claim.read(a["q"]))
    base = run(game)
    results = {"standard": base.row()}
    if guess:
        return a["id"], results
    rng = Random(int(a["id"][:16], 16))
    state, opts, initial = decision(game, rng)
    results["first"] = state.path
    results["candidate_work"] = initial
    results["branches"] = []
    for o in opts:
        sub = run(game, o.after, limit=23, work=15999)
        b = dict(
            action=o.step, won=sub.won, path=sub.path, expanded=1 + sub.expanded, work=1 + sub.work
        )
        if large:
            if sub.won:
                b["wide"] = sub.row() | dict(expanded=1 + sub.expanded, work=1 + sub.work)
            else:
                r = run(game, o.after, limit=95, work=63999)
                b["wide"] = r.row() | dict(expanded=1 + r.expanded, work=1 + r.work)
        results["branches"].append(b)
    return a["id"], results


def stats(rows, audit, wide=False):
    c = Counter()
    seeds = set()
    for k, x in rows.items():
        c["n"] += 1
        c["baseline"] += x["standard"]["won"]
        cand = x["branches"]
        if len(cand) < 2:
            c["forced_or_dead"] += 1
            continue
        c["choice"] += 1
        if wide:
            cand = [v["wide"] for v in cand]
        successes = [b["expanded"] for b in cand if b["won"]]
        if not successes:
            c["all_missed"] += 1
            continue
        if len(successes) < len(cand):
            c["different_outcomes"] += 1
        elif max(successes) >= 2 * min(successes):
            c["different_cost"] += 1
        else:
            c["similar"] += 1
            continue
        seeds.add(audit[k][0])
        c["useful"] += 1
        c[audit[k][1]] += 1
    c["independent_graphs"] = len(seeds)
    return c


def play(a):
    start = perf_counter()
    guard(a.base, a.roster, a.out, a.guesses)
    a.out.mkdir(parents=True, exist_ok=False)
    claims = list(load(a.roster))
    guesses = list(load(a.guesses))
    tasks = [(r, i >= len(claims), True) for i, r in enumerate(claims + guesses)]
    responses = {}
    proposals = {}
    with ProcessPoolExecutor(a.workers, initializer=setup, initargs=(a.base,)) as pool:
        for i, (k, result) in enumerate(pool.map(answers, tasks, chunksize=6)):
            if i % 128 == 0:
                check_time(a.out)
            if i % 512 == 0:
                print("scored", i, round(perf_counter() - start, 1), flush=True)
            if i < len(claims):
                responses[k] = result
            else:
                proposals[k] = result
    lib = Arena(a.base)
    proofs = {}
    for r in claims + guesses:
        k = r["id"]
        q = Claim.read(r["q"])
        ans = (responses | proposals)[k]
        parts = ans.get("branches", [])
        for c in [ans["standard"], *parts, *[p["wide"] for p in parts]]:
            if c["won"]:
                tag = label_for(q, c["path"])
                proofs[tag] = (tag, q, c["path"])
                c["label"] = tag
    cert = export(lib, a.out / "solved.mm", proofs.values())
    write(a.out / "replay.json", dict(certificate=cert, seconds=round(perf_counter() - start, 3)))
    dump(a.out / "scores.jsonl.gz", ({"id": k, **r} for k, r in responses.items()))
    dump(a.out / "attempts.jsonl.gz", ({"id": k, **r} for k, r in proposals.items()))
    print(
        "closed paths",
        len(proofs),
        "guesses",
        sum(r["standard"]["won"] for r in proposals.values()),
        flush=True,
    )


def report(a):
    checked = confirmed(a.out / "solved.mm")
    if checked["sha256"] != read(a.out / "replay.json")["certificate"]["sha256"]:
        raise ValueError("proof file changed")
    rows = {r["id"]: r for r in load(a.out / "scores.jsonl.gz")}
    audit = read(a.roster.parent / "audit.json")
    if set(rows) != set(audit):
        raise ValueError("missing or extra rows")
    r = dict(normal=stats(rows, audit), wide=stats(rows, audit, True))
    res = {x["id"]: x["standard"] for x in load(a.out / "attempts.jsonl.gz")}
    unknown = list(load(a.input / "unknown.jsonl.gz"))
    if set(res) != {x["id"] for x in unknown if x["eligible"]}:
        raise ValueError("missing guesses")
    for method in ("mutation", "syntax"):
        c = Counter()
        for x in unknown:
            if (x["parent"] is None) != (method == "syntax"):
                continue
            c["total"] += 1
            if not x["eligible"]:
                c["counterexample" if x["status"] == "counterexample" else "excluded"] += 1
                continue
            d = res[x["id"]]
            c["tested"] += 1
            c["solved" if d["won"] else "unresolved"] += 1
            if d["won"]:
                c["closed"] += not bool(x["q"][1])
                c["multi"] += sum(not v.startswith("@") for v in d["path"]) > 1
        r[method] = c
    write(a.out / "report.json", r)
    print(r)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("op", choices=["sample", "solve", "report"])
    p.add_argument("root", type=Path)
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    a.input = a.root / "pilot"
    a.base = a.root / "base"
    a.roster = a.root / "panel/trial.jsonl.gz"
    a.guesses = a.input / "guesses.jsonl.gz"
    a.out = a.root / "branches"
    if a.op == "sample":
        roster(a.input, a.roster.parent, 512, 3212307)
    elif a.op == "solve":
        play(a)
    else:
        report(a)
