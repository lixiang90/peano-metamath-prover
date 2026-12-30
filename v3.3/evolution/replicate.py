"""Replicate action guidance with independent initializations, no voting or selection."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter

import numpy as np

from .examine import measure
from .experiment import network
from .harness import Decisions
from .ledger import EXE, checksum, key, read, stop, write
from .proof import Derivation, Packet
from .reconstruct import double
from .search import Budget
from .stats import paired
from .study import basis, manifest, parallel
from .terms import Clause
from .validation import checked


def run_one(args):
    a, group = args
    start = perf_counter()
    n = group["name"]
    folder = a.out / n / str(group["replica"])
    path = Path(group["folder"])
    sp, net, _, info = network(a.root, path, n, False)
    if checksum(path / n / "model.json") != group["sha"]:
        raise ValueError("changed model")
    packet = Packet(basis(a.root, n), sp.g)
    samples = []
    stats = Counter()
    for s, sha in group["queries"]:
        stop(a.out)
        public = a.panel / "public" / n / (str(s) + ".json.gz")
        if checksum(public) != sha:
            raise ValueError("query changed")
        qs = [Clause.read(q) for q in read(public)]
        rows, time = measure(
            sp, net, [], qs, group["arm"], Budget(**group["budget"]), Decisions(**group["decisions"])
        )
        stats.update(time)
        for item, row in zip(qs, rows, strict=True):
            path = row[0][0]
            if path:
                packet.append(Derivation(item, path))
        samples.append(dict(seed=s, rows=rows, solved=time["solved"]))
    counts = checked(packet, folder, "repeated", True)
    if double(packet, counts) != stats["solved"]:
        raise ValueError("incomplete proof file")
    write(folder / "runs.json.gz", samples)
    write(
        folder / "record.json",
        dict(
            check=counts,
            identity=key(group),
            stats=stats,
            sha=checksum(folder / "runs.json.gz"),
            elapsed=perf_counter() - start,
        ),
    )
    return n, group["replica"], stats["queries"], round(perf_counter() - start, 1)


def prepare(a):
    config = read(a.config)
    sources = [a.first, *a.next]
    keys = config["seeds"]
    if len(keys) != len(set(keys)) or len(keys) != len(sources):
        raise ValueError("replica count")
    arm = config["actions"]
    program = read(a.primary / "plan.json")
    panels = {}
    for t in program["jobs"]:
        spec = t["plan"]
        if spec["arms"][arm]["using"] != "base":
            raise ValueError("needs no admissions")
        name = t["name"]
        if name not in panels:
            panels[name] = dict(
                name=name,
                budget=spec["budget"],
                decisions=spec["decisions"],
                arm=spec["arms"][arm],
                queries=[],
            )
        panels[name]["queries"].append([t["seed"], t["job"]["public"]])
    jobs = []
    for name, template in panels.items():
        reference = read(a.first / name / "model.json")
        for i, (seed, source) in enumerate(zip(keys, sources, strict=True)):
            model = source / name / "model.json"
            meta = read(model)
            for field in ("branchset", "source", "base", "theory", "params", "empirical"):
                if meta[field] != reference[field]:
                    raise ValueError("different training data")
            if meta["recipe"] != dict(reference["recipe"], seed=seed, steps=config["steps"]):
                raise ValueError("different training budget")
            if not i:
                continue
            jobs.append(dict(template, folder=source.as_posix(), replica=seed, sha=checksum(model)))
    manifest(a.out, dict(jobs=jobs, config=checksum(a.config), inputs=checksum(a.primary / "plan.json")))
    pending = []
    for job in jobs:
        folder = a.out / job["name"] / str(job["replica"])
        if (folder / "record.json").is_file():
            if not a.resume:
                raise ValueError("existing replica")
            r = read(folder / "record.json")
            if r["identity"] != key(job) or r["sha"] != checksum(folder / "runs.json.gz"):
                raise ValueError("inconsistent replica")
        else:
            pending.append((a, job))
    parallel(
        run_one,
        pending,
        a.workers,
        [a.out, EXE, a.panel / "public", *a.next, *(basis(a.root, n) for n in panels)],
    )
    write(
        a.out / "complete.json",
        dict(
            program=checksum(a.out / "plan.json"),
            records=[checksum(a.out / j["name"] / str(j["replica"]) / "record.json") for j in jobs],
        ),
    )


def compare(a):
    config = read(a.config)
    spec = read(a.out / "complete.json")
    if spec["program"] != checksum(a.out / "plan.json"):
        raise ValueError("changed protocol")
    jobs = read(a.out / "plan.json")["jobs"]
    primary = read(a.summary)
    if primary["run"] != checksum(a.primary / "complete.json"):
        raise ValueError("different primary")
    broad = {}
    label = config["actions"]
    first = config["seeds"][0]
    methods = [label, *config["counterfactual"]]
    for row in primary["samples"]:
        counts = Counter(n=len(row["samples"]))
        for m in methods:
            k = primary["field_order"].index(m)
            counts[m] = sum(t["results"][k] for t in row["samples"])
        counts[str(first)] = counts[label]
        broad.setdefault(row["name"], {})[row["seed"]] = counts
    for j, h in zip(jobs, spec["records"], strict=True):
        n = j["name"]
        folder = a.out / n / str(j["replica"])
        f = folder / "record.json"
        report = read(f)
        raw = folder / "runs.json.gz"
        if checksum(f) != h or checksum(raw) != report["sha"]:
            raise ValueError("changed results")
        for batch in read(raw):
            scores = broad[n][batch["seed"]]
            if scores["n"] != len(batch["rows"]):
                raise ValueError("different trials")
            scores[str(j["replica"])] = batch["solved"]
    seeds = sorted(next(iter(broad.values())))

    def series(k):
        return np.array([sum(t[s][str(k)] for t in broad.values()) for s in seeds])

    summary = {
        str(k): {m: paired(series("n"), series(k), series(m)) for m in config["counterfactual"]}
        for k in config["seeds"]
    }
    by_system = {name: sum(table.values(), Counter()) for name, table in broad.items()}
    out = dict(systems=by_system, contrasts=summary, plan=checksum(a.config), source=spec["program"])
    write(a.out / "summary.json", out)
    for k, r in summary.items():
        print(k, r["base"]["won"], r["base"]["n"], r["base"]["ci"])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for n in ("root", "config", "panel", "primary", "first", "out"):
        p.add_argument(n, type=Path)
    p.add_argument("--next", type=Path, nargs="+", required=True)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--summary", type=Path)
    a = p.parse_args()
    prepare(a)
    if a.summary:
        compare(a)
