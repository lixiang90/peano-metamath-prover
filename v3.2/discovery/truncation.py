"""Post hoc prefix controls for the number of discoveries and exploration CPU.

All policies have already finished exploring when the two cut points are
calculated. The cut is blind to any benchmark outcomes. No reordering,
substitution or retroactive credit to an incomplete generation.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

from .balance import paired
from .contest import load_panel, prefix_bytes, process
from .horizon import read_world
from .records import EXE, checksum, guard, load, read, write

ARMS = ("short", "value")


def prefix_stats(rounds):
    n = 0
    cpu = 0.0
    history = [dict(generation=0, count=0, cpu=0.0)]
    for g in rounds:
        n += len(g["kept"])
        seconds = g["seconds"]
        counted = seconds["cpu_without_checks"]
        if (
            counted < 0
            or abs(
                sum(seconds["cpu_" + stage] for stage in ("generate", "infer", "solve", "screen"))
                - counted
            )
            > 1e-5
        ):
            raise ValueError("inconsistent exploration CPU record")
        cpu += counted
        history.append(dict(generation=g["generation"], count=n, cpu=cpu))
    return history


def choices(histories):
    count = min(h[-1]["count"] for h in histories.values())
    seconds = min(h[-1]["cpu"] for h in histories.values())
    decisions = {}
    for arm, history in histories.items():
        last = history[-1]
        complete = max((r for r in history if r["cpu"] <= seconds), key=lambda r: r["generation"])
        # At equal size this is the generation when the last retained rule
        # was first available. The two libraries need not be the same age.
        birth = next(r for r in history if r["count"] >= count)
        decisions[arm] = dict(
            original=last,
            count=dict(count=count, generation=birth["generation"], cpu=birth["cpu"]),
            cpu=complete,
        )
    return dict(max_count=count, max_cpu=seconds, decisions=decisions)


def plan(a):
    source = read(a.source / "plan.json")
    meta, _ = load_panel(a.panel)
    if not source["paired"] or meta["panel"] != source["panel"]:
        raise ValueError("need the sealed paired panel")
    arranged = defaultdict(dict)
    histories = {}
    for j in source["jobs"]:
        if j["arm"] not in ARMS:
            continue
        s, arm = j["seed"], j["arm"]
        if arm in arranged[s]:
            raise ValueError("multiple endpoints for one seed")
        arranged[s][arm] = j
        info = read_world(Path(j["world"]))
        if (
            len(info["rounds"]) != j["generation"]
            or info["rounds"][-1]["output"] != j["library"]
            or info["origin"] != meta["origin"]
        ):
            raise ValueError("changed historical parent")
        histories[s, arm] = prefix_stats(info["rounds"])
    references = {}
    jobs = {}
    if not arranged:
        raise ValueError("no paired histories")
    for s, pair in sorted(arranged.items()):
        if set(pair) != set(ARMS) or pair["short"]["groups"] != pair["value"]["groups"]:
            raise ValueError("unmatched seed or group")
        cut = choices({arm: histories[s, arm] for arm in ARMS})
        for arm, j in pair.items():
            rule = cut["decisions"][arm]
            for field in ("count", "cpu"):
                item = rule[field]
                n = item["count"]
                if n == rule["original"]["count"]:
                    item["source"] = j["name"]
                    item["library"] = j["library"]
                    continue
                name = f"{s}_{arm}_{n}"
                if name not in jobs:
                    raw = prefix_bytes(a.initial, Path(j["world"]), n)
                    jobs[name] = dict(j, name=name, prefix=n, library=sha256(raw).hexdigest())
                item["job"] = name
                item["library"] = jobs[name]["library"]
        references[str(s)] = cut
    return dict(
        panel=meta["panel"],
        source=checksum(a.source / "plan.json"),
        references=references,
        jobs=list(jobs.values()),
    )


def run(a):
    source = read(a.source / "plan.json")
    inputs = [
        a.base,
        a.initial,
        a.source,
        a.panel,
        a.out,
        EXE,
        *(Path(j["world"]) for j in source["jobs"] if j["arm"] in ARMS),
    ]
    guard(*inputs)
    a.out.mkdir(parents=True, exist_ok=a.resume)
    todo = plan(a)
    path = a.out / "plan.json"
    if path.exists() and read(path) != todo:
        raise ValueError("truncation plan changed")
    write(path, todo)
    jobs = []
    for j in todo["jobs"]:
        f = a.out / j["name"] / "result.json"
        if f.exists():
            prev = read(f)
            if (
                prev["job"] != j
                or prev["panel"] != todo["panel"]
                or prev["ledger"] != checksum(f.parent / "solutions.jsonl.gz")
            ):
                raise ValueError("invalid partial scores")
        else:
            jobs.append((a.base, a.initial, a.panel, a.out, j))
    with ProcessPoolExecutor(
        a.workers, max_tasks_per_child=1, initializer=guard, initargs=tuple(inputs)
    ) as pool:
        for status in pool.map(process, jobs):
            print(*status, flush=True)
    write(
        a.out / "complete.json",
        dict(
            plan=checksum(path),
            results={j["name"]: checksum(a.out / j["name"] / "result.json") for j in todo["jobs"]},
        ),
    )


def ledger(root, job, complete, expected):
    folder = root / job["name"]
    if complete["results"][job["name"]] != checksum(folder / "result.json"):
        raise ValueError("changed score")
    result = read(folder / "result.json")
    if (
        job != result["job"]
        or result["panel"] != expected
        or checksum(folder / "solutions.jsonl.gz") != result["ledger"]
    ):
        raise ValueError("changed scored prefix")
    if "prefix" in job and job["library"] != result["prefix_check"]["sha256"]:
        raise ValueError("prefix failed verification")
    rows = {
        r["id"]: (r["mechanism"], r["direct"], bool(r["steps"]))
        for r in load(folder / "solutions.jsonl.gz")
    }
    if len(rows) != result["attempted"] or sum(z[2] for z in rows.values()) != result["won"]:
        raise ValueError("invalid score ledger")
    return rows


def summarize(source, out):
    full = read(source / "plan.json")
    trunc = read(out / "plan.json")
    left = read(source / "complete.json")
    right = read(out / "complete.json")
    if (
        left["plan"] != trunc["source"]
        or checksum(source / "plan.json") != left["plan"]
        or right["plan"] != checksum(out / "plan.json")
        or full["panel"] != trunc["panel"]
    ):
        raise ValueError("changed paired experiment")
    direct = set()
    results = {}
    for j in full["jobs"]:
        hits = ledger(source, j, left, full["panel"])
        direct.update((j["seed"], k) for k, r in hits.items() if r[1])
        if j["arm"] in ARMS:
            results[j["name"]] = hits
    for j in trunc["jobs"]:
        results[j["name"]] = ledger(out, j, right, full["panel"])
    report = {}
    for method in ("count", "cpu"):
        stats = defaultdict(lambda: defaultdict(Counter))
        costs = defaultdict(Counter)
        for s, cut in trunc["references"].items():
            arms = {}
            for m in ARMS:
                entry = cut["decisions"][m][method]
                arms[m] = results[entry.get("job", entry.get("source"))]
                costs[m].update({k: entry[k] for k in ("count", "generation", "cpu")})
            if arms["short"].keys() != arms["value"].keys():
                raise ValueError("changed task set")
            for i, (mode, _, b) in arms["short"].items():
                mode2, _, w = arms["value"][i]
                if mode != mode2:
                    raise ValueError("changed mechanism")
                if (int(s), i) in direct or (0, i) in direct:
                    continue
                sections = [mode, "all"]
                if mode in ("mixed", "graph"):
                    sections.append("outside")
                for k in sections:
                    stats[k][s].update(
                        n=1,
                        reference=int(b),
                        won=int(w),
                        gain=int(w and not b),
                        loss=int(b and not w),
                    )
        report[method] = dict(costs=costs, comparisons={k: paired(c) for k, c in stats.items()})
        print(
            method,
            {
                k: (v["won"], v["reference"], v["n"])
                for k, v in report[method]["comparisons"].items()
            },
        )
    write(out / "analysis.json", report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    t = sub.add_parser("score")
    for k in ("base", "initial", "panel"):
        r.add_argument(k, type=Path)
    for s in (r, t):
        s.add_argument("source", type=Path)
        s.add_argument("out", type=Path)
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--resume", action="store_true")
    args = p.parse_args()
    if args.command == "run":
        run(args)
    else:
        summarize(args.source, args.out)
