"""Gather replayable coalition experiments on independent typed systems."""

import argparse
import re
import traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from time import perf_counter, process_time

from .decks import Design
from .grammar import Grammar
from .intervention import collect, identity, proof_set
from .ledger import EXE, checksum, guard, read, stop, write


def safe_name(n):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", n):
        raise ValueError("bad system name")
    return n


def basis(root, name):
    safe_name(name)
    return root / "trim" / name[5:] if name.startswith("trim-") else root / "bases" / name


@lru_cache(maxsize=10)
def grammar(path):
    return Grammar.load(path)


def manifest(folder, plan):
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / "plan.json"
    if path.exists():
        if read(path) != plan:
            raise ValueError(f"{folder}: different run specification")
    else:
        write(path, plan)


def validate_receipt(run, task, official=False):
    folder = run / task["name"] / str(task["seed"])
    meta = read(folder / "receipt.json")
    data = folder / "episode.json.gz"
    if meta["job"] != task or checksum(data) != meta["sha"] or meta["identity"] != identity(task):
        raise ValueError("changed observation")
    if official and not meta["verified"]:
        raise ValueError("no official receipt")
    return meta


def observe(args):
    root, run, task, official = args
    start = perf_counter()
    stop(run)
    base = basis(root, task["name"])
    g = grammar(base)
    if g.info["sha"] != task["base"]:
        raise ValueError("changed starting theory")
    folder = run / task["name"] / str(task["seed"])
    folder.mkdir(exist_ok=True, parents=True)
    file = folder / "episode.json.gz"
    previous = folder / "receipt.json"
    if previous.exists():
        status = validate_receipt(run, task)
        if status["verified"] or not official:
            return task["name"], task["seed"], 0, 0
        data = read(file)
        times = status["cpu"]
    else:
        fb = None
        if "feedback" in task:
            from .feedback import reference

            fb = reference(root, task)
        data, times = collect(g, task["seed"], Design(**task["config"]), fb)
        write(file, data)
    before = process_time()
    pack = proof_set(data, g, base)
    from .validation import checked

    checks = checked(pack, folder, "observed", official)
    if previous.exists() and status["check"]["sha"] != checks["sha"]:
        raise ValueError("different proof reconstruction")
    times["compile_verify_cpu"] = process_time() - before
    elapsed = perf_counter() - start
    info = dict(
        job=task,
        sha=checksum(file),
        identity=identity(data),
        cpu=times,
        seconds=elapsed,
        check=checks,
        verified=official,
        totals=data["totals"],
    )
    write(previous, info)
    return task["name"], task["seed"], round(elapsed, 2), checks["proofs"]


def summarize(run, official=None):
    plan = read(run / "plan.json")
    records = {}
    for task in plan["jobs"]:
        meta = validate_receipt(run, task, plan["official"] if official is None else official)
        name = task["name"]
        r = records.setdefault(
            name,
            dict(
                background=Counter(),
                extension=Counter(),
                jobs=0,
                proofs=0,
                seconds=0.0,
                verified=0,
                receipts={},
                cpu=Counter(),
            ),
        )
        for k in ("background", "extension"):
            r[k].update(meta["totals"][k])
        r["jobs"] += 1
        r["proofs"] += meta["check"]["proofs"]
        r["verified"] += int(meta["verified"])
        r["seconds"] += meta["seconds"]
        r["cpu"].update(meta["cpu"])
        r["receipts"][str(task["seed"])] = checksum(run / name / str(task["seed"]) / "receipt.json")
    return dict(plan=checksum(run / "plan.json"), systems=records)


def report(data):
    for k, r in data["systems"].items():
        print(k, r["jobs"], "episodes", r["proofs"], "proofs", round(r["seconds"], 1), "worker-sec")
        for t in ("background", "extension"):
            print(
                t,
                " ".join(
                    f"{n}={r[t].get(n, 0)}"
                    for n in (
                        "probes",
                        "base",
                        "all",
                        "gains",
                        "losses",
                        "changes",
                        "interaction",
                        "needs_multiple",
                    )
                ),
            )


def initialize_worker(paths, lock):
    from .ingest import select_checker_lock

    select_checker_lock(lock)
    guard(*paths)


def parallel(work, pending, workers, paths):
    if not pending:
        return
    from multiprocessing import get_context

    context = get_context("spawn")
    # Run at most one external checker per batch. The token checks and
    # independent generation/search processes still work in parallel.
    lock = context.Lock()
    with ProcessPoolExecutor(
        max_workers=workers,
        mp_context=context,
        initializer=initialize_worker,
        initargs=(tuple(paths), lock),
    ) as pool:
        futures = {pool.submit(work, job): job for job in pending}
        for j, future in enumerate(as_completed(futures), 1):
            try:
                info = future.result()
            except Exception:
                for job in futures:
                    job.cancel()
                print("stopped", futures[future], flush=True)
                traceback.print_exc()
                raise
            if j % max(1, min(25, len(pending) // 12)) == 0 or j == len(pending):
                print(j, "/", len(pending), info, flush=True)


def prepare(a):
    run = a.out
    if a.config:
        design = Design(**read(a.config))
    else:
        design = Design()
    bases = {name: read(basis(a.root, name) / "origin.json")["sha"] for name in a.names}
    if len(bases) != len(a.names) or a.count < 1:
        raise ValueError("bad cohort")
    jobs = [
        dict(name=name, base=bases[name], seed=s, config=asdict(design))
        for s in range(a.start, a.start + a.count)
        for name in a.names
    ]
    paths = [basis(a.root, name) for name in a.names] + [run, EXE]
    if a.feedback:
        from .feedback import dependencies

        spec = read(a.feedback)
        per_name = {n: dict(spec) for n in a.names}
        if spec["mode"] == "fork":
            models = a.root / safe_name(spec["models"])
            for name in a.names:
                per_name[name]["model"] = checksum(models / name / "model.json")
        for task in jobs:
            task["feedback"] = per_name[task["name"]]
        paths.extend(dependencies(a.root, jobs))
    manifest(run, dict(jobs=jobs, official=a.official))
    pending = []
    for task in jobs:
        f = run / task["name"] / str(task["seed"]) / "receipt.json"
        if f.exists():
            if not a.resume:
                raise ValueError("use --resume for existing run")
            note = validate_receipt(run, task)
            if note["verified"] or not a.official:
                continue
        pending.append((a.root, run, task, a.official))
    parallel(observe, pending, a.workers, paths)
    data = summarize(run)
    write(run / "complete.json", data)
    report(data)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("collect")
    r.add_argument("root", type=Path)
    r.add_argument("out", type=Path)
    r.add_argument("names", nargs="+")
    r.add_argument("--start", type=int, required=True)
    r.add_argument("--count", type=int, required=True)
    r.add_argument("--config", type=Path)
    r.add_argument("--feedback", type=Path)
    r.add_argument("--official", action="store_true")
    r.add_argument("--workers", type=int, default=6)
    r.add_argument("--resume", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("out", type=Path)
    a = p.parse_args()
    if a.command == "collect":
        prepare(a)
    else:
        status = summarize(a.out)
        if status != read(a.out / "complete.json"):
            raise ValueError("archived scores changed")
        report(status)
