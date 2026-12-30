"""Additional phase-clock control including certificate costs.

The paired time ceiling is empirical. Whole generations are indivisible.
Re-use a proof ledger only for the very same seed, groups, arm and prefix.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from .balance import evaluate, locate, paired
from .contest import prefix_bytes, process
from .horizon import read_world
from .outside_credit import eligible
from .records import EXE, checksum, guard, read, write
from .truncation import ledger

PHASES = ("generate", "infer", "solve", "verify_proposals", "screen", "verify_snapshot_and_log")


def phases(rounds):
    history = [dict(count=0, elapsed=0.0, generation=0)]
    for i, g in enumerate(rounds, 1):
        values = [g["seconds"][k] for k in PHASES]
        if any(v < 0 for v in values) or i != g["generation"]:
            raise ValueError("invalid elapsed cost")
        old = history[-1]
        history.append(
            dict(
                count=old["count"] + len(g["kept"]),
                elapsed=old["elapsed"] + sum(values),
                generation=i,
            )
        )
    return history


def limit(history):
    if set(history) != {"short", "value"}:
        raise ValueError("unmatched arm")
    cap = min(rows[-1]["elapsed"] for rows in history.values())
    return cap, {
        k: max((r for r in rows if r["elapsed"] <= cap), key=lambda r: r["generation"])
        for k, rows in history.items()
    }


def files(root, study):
    return (
        root / (study + "Scores"),
        root / ("cuts" if study == "main" else "switchCuts"),
        root / ("testPanel" if study == "main" else "switchPanel"),
        root / ("time" + study.title()),
    )


def plan(root, study, initial):
    full, older, panel, out = files(root, study)
    source = read(full / "plan.json")
    previous = read(older / "plan.json")
    existing = {(r["seed"], r["arm"], r["prefix"]): r for r in previous["jobs"]}
    if (
        previous["source"] != checksum(full / "plan.json")
        or previous["panel"] != source["panel"]
        or source["panel"] != read(panel / "summary.json")["panel"]
    ):
        raise ValueError("mismatched sources")
    cohorts = defaultdict(dict)
    for j in source["jobs"]:
        if j["arm"] in ("short", "value"):
            cohorts[j["seed"]][j["arm"]] = j
    refs = {}
    jobs = []
    for s, pair in sorted(cohorts.items()):
        history = {arm: phases(read_world(locate(j, root))["rounds"]) for arm, j in pair.items()}
        cap, decisions = limit(history)
        for arm, row in decisions.items():
            j = pair[arm]
            count = row["count"]
            raw = prefix_bytes(initial, locate(j, root), count)
            sha = sha256(raw).hexdigest()
            row.update(full=history[arm][-1]["elapsed"], library=sha)
            if count == history[arm][-1]["count"]:
                job = j
                origin = "full"
            else:
                job = dict(j, name=f"{s}_{arm}_{count}", library=sha, prefix=count)
                if (s, arm, count) in existing:
                    if job != existing[s, arm, count]:
                        raise ValueError("changed evaluated prefix")
                    origin = "prior"
                else:
                    jobs.append(job)
                    origin = "new"
            if job["library"] != sha:
                raise ValueError("different library")
            row.update(job=job["name"], origin=origin)
        refs[str(s)] = dict(ceiling=cap, arms=decisions)
    return dict(
        source=checksum(full / "plan.json"),
        prior=checksum(older / "plan.json"),
        panel=source["panel"],
        jobs=jobs,
        references=refs,
    )


def execute(a):
    full, older, panel, out = files(a.root, a.study)
    guard(a.base, a.initial, a.root, EXE)
    out.mkdir(exist_ok=True)
    todo = plan(a.root, a.study, a.initial)
    path = out / "plan.json"
    if path.exists() and read(path) != todo:
        raise ValueError("plan changed")
    write(path, todo)
    results = {}
    for j in todo["jobs"]:
        job_file = out / j["name"] / "result.json"
        if not job_file.exists():
            # Relocations occur only at score-only review time.
            if Path(j["world"]).resolve() != locate(j, a.root).resolve():
                raise ValueError("launch new solves under the original experiment root")
            print(*process((a.base, a.initial, panel, out, j)), flush=True)
        row = read(job_file)
        if row["job"] != j or row["ledger"] != checksum(job_file.parent / "solutions.jsonl.gz"):
            raise ValueError("changed clock prefix")
        results[j["name"]] = checksum(job_file)
    write(out / "complete.json", dict(plan=checksum(path), results=results))


def score(root, study):
    full, older, panel, out = files(root, study)
    base, answers, info = evaluate(full)
    tables = {}
    todo = read(out / "plan.json")
    if todo["source"] != checksum(full / "plan.json") or todo["prior"] != checksum(
        older / "plan.json"
    ):
        raise ValueError("incorrect exposure")
    for bucket, folder in (("prior", older), ("new", out)):
        stored = read(folder / "complete.json")
        tasks = read(folder / "plan.json")
        if stored["plan"] != checksum(folder / "plan.json") or tasks["panel"] != base["panel"]:
            raise ValueError("changed cutoff schedule")
        tables[bucket] = {
            j["name"]: ledger(folder, j, stored, base["panel"]) for j in tasks["jobs"]
        }
    costs = defaultdict(Counter)
    counts = defaultdict(lambda: defaultdict(Counter))
    for seed, ref in todo["references"].items():
        s = int(seed)
        shared = {m: v for (k, j, m), v in answers.items() if k == s}
        selected = {}
        for m, z in ref["arms"].items():
            if z["elapsed"] > ref["ceiling"]:
                raise ValueError("time cap exceeded")
            costs[m].update({k: z[k] for k in ("generation", "elapsed", "full", "count")})
            if z["origin"] == "full":
                selected[m] = {i: bool(r["steps"]) for i, r in shared[m].items()}
            else:
                selected[m] = {i: q[2] for i, q in tables[z["origin"]][z["job"]].items()}
            if selected[m].keys() != shared["short"].keys():
                raise ValueError("unknown target")
        for i in eligible(shared, answers[0, 0, "initial"]):
            a = selected["short"][i]
            b = selected["value"][i]
            mode = shared["short"][i]["mechanism"]
            tags = [mode, "all"]
            if mode in ("graph", "mixed"):
                tags.append("outside")
            for k in tags:
                counts[k][s].update(
                    n=1, reference=int(a), won=int(b), gain=int(b and not a), loss=int(a and not b)
                )
    comparison = {k: paired(v) for k, v in counts.items()}
    for k, row in comparison.items():
        if row["n"] != read(older / "analysis.json")["cpu"]["comparisons"][k]["n"]:
            raise ValueError("different denominators")
    return dict(
        source=checksum(full / "complete.json"),
        earlier=checksum(older / "complete.json"),
        proofs=checksum(out / "complete.json"),
        costs=costs,
        comparisons=comparison,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    r = sub.add_parser("run")
    for g in (r, sub.add_parser("score"), sub.add_parser("check")):
        g.add_argument("root", type=Path)
        g.add_argument("study", choices=("main", "switch"))
    r.add_argument("base", type=Path)
    r.add_argument("initial", type=Path)
    a = p.parse_args()
    if a.mode == "run":
        execute(a)
    else:
        guard(a.root)
        folder = files(a.root, a.study)[-1]
        report = score(a.root, a.study)
        if a.mode == "check":
            if report != read(folder / "analysis.json") or plan(
                a.root, a.study, a.root / "autoBasis" / "relay.mm"
            ) != read(folder / "plan.json"):
                raise ValueError("not the same cutoff schedule")
        else:
            write(folder / "analysis.json", report)
        print(report["costs"])
        print({k: [v["n"], v["reference"], v["won"]] for k, v in report["comparisons"].items()})
