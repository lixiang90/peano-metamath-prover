"""Replay paired endpoints on a locked external stream, no access to witnesses."""

import argparse
import gzip
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter, process_time

from .chronicle import agenda_for, checked_blocks, verify, verify_blocks
from .core import Arena, Claim, Game
from .horizon import materialize, read_world
from .produce import one
from .records import EXE, check_time, checksum, dump, guard, load, read, write
from .revisit import solve_task
from .search import run as prove


def solve(ag, row):
    lib = ag.tools.lib
    claim = Claim.read(row["q"])
    direct = one(Game(lib, claim))
    if row["mechanism"] == "graph":
        answer = prove(Game(lib, claim), **row["config"])
        return dict(
            steps=answer.path,
            mode="graph",
            trials=[answer.reason],
            direct=bool(direct),
            expanded=answer.expanded,
            work=answer.work,
        )
    result = solve_task(ag, row, allow_missing=True)
    return dict(result, mode=result["trials"][-1], direct=bool(direct))


def load_panel(folder):
    meta = read(folder / "summary.json")
    p = folder / "panel.jsonl.gz"
    if checksum(p) != meta["panel"]:
        raise ValueError("changed external goals")
    tasks = list(load(p))
    if len(tasks) != meta["n"] or len({t["id"] for t in tasks}) != len(tasks):
        raise ValueError("invalid panel")
    for t in tasks:
        if Claim.read(t["q"]).identity() != t["id"] or "steps" in t:
            raise ValueError("unexpected witness or incorrect goal ID")
    return meta, tasks


def prefix_bytes(initial, world, count):
    """Cut only between verified admissions and preserve their actual order."""
    from .prune import parse

    info = read_world(world)
    base = initial.read_bytes()
    body = base + gzip.decompress((world / "suffix.mm.gz").read_bytes())
    if (
        sha256(base).hexdigest() != info["origin"]
        or sha256(body).hexdigest() != info["rounds"][-1]["output"]
    ):
        raise ValueError("unknown source library")
    blocks, _ = parse(base, body)
    actual = [n for g in info["rounds"] for n in g["kept"]]
    if list(blocks) != actual or not 0 <= count <= len(actual):
        raise ValueError("invalid prefix length or order")
    return base + b"".join(blocks[n] for n in actual[:count])


def process(args):
    base, initial, panel, out, job = args
    start = perf_counter()
    check_time(out)
    # When changing worker counts, finish the active proof batch first.
    # Every new child checks this marker before opening a new score folder.
    if (out / "PAUSE_BETWEEN_JOBS").exists():
        raise InterruptedError("paused between score jobs; resume with the same plan")
    path = out / job["name"]
    meta, tasks = load_panel(panel)
    tasks = [r for r in tasks if r["group"] in job["groups"]]
    if not tasks or meta["origin"] != checksum(initial):
        raise ValueError("incompatible panel")
    path.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=path) as tmp:
        tmp = Path(tmp)
        proof_of_prefix = None
        if job["world"]:
            restored = tmp / "library.mm"
            if "prefix" in job:
                restored.write_bytes(prefix_bytes(initial, Path(job["world"]), job["prefix"]))
                proof_of_prefix = verify(restored)
            else:
                materialize(initial, Path(job["world"]), restored, job["generation"])
            lib = Arena(base, restored, strict=False)
        else:
            lib = Arena(base, initial)
        if lib.base != job["library"]:
            raise ValueError("unrecognized snapshot")
        ag = agenda_for(lib)
        begin = perf_counter()
        cpu = process_time()
        results = []
        triples = []
        for r in tasks:
            check_time(out)
            before = ag.meter.copy()
            res = solve(ag, r)
            usage = ag.meter - before
            z = dict(id=r["id"], group=r["group"], mechanism=r["mechanism"], usage=usage, **res)
            results.append(z)
            if res["steps"]:
                triples.append(("exam." + r["id"], Claim.read(r["q"]), res["steps"]))
        seconds = perf_counter() - begin
        cpu = process_time() - cpu
        proofs = verify_blocks(lib, tmp, checked_blocks(lib, triples))
        ledger = path / "solutions.jsonl.gz"
        dump(ledger, results)
        result = dict(
            job=job,
            origin=meta["origin"],
            panel=meta["panel"],
            attempted=len(tasks),
            won=len(triples),
            ledger=checksum(ledger),
            proofs=proofs,
            search=ag.meter,
            solve_seconds=seconds,
            solve_cpu=cpu,
            total_seconds=perf_counter() - start,
        )
        if proof_of_prefix is not None:
            result["prefix_check"] = proof_of_prefix
        write(path / "result.json", result)
    return job["name"], len(tasks), len(triples), round(result["total_seconds"], 2)


def make_jobs(a, meta, tasks):
    groups = sorted({r["group"] for r in tasks})
    info = []
    arms = set()
    seen = set()
    for directory in a.runs:
        for f in sorted(directory.glob("*/world.json")):
            p = f.parent
            data = read_world(p)
            arm = p.name.split("_", 1)[-1]
            if a.arms and arm not in a.arms:
                continue
            seed = data["spec"]["seed"]
            if (seed, arm) in seen:
                raise ValueError("duplicate method in a seed")
            seen.add((seed, arm))
            arms.add(arm)
            info.append((p, data, arm, seed))
    seeds = sorted({s for p, d, m, s in info})
    if not seeds or (a.arms and arms != set(a.arms)) or len(seeds) * len(arms) != len(info):
        raise ValueError("unpaired comparison")
    if a.paired and len(groups) < len(seeds):
        raise ValueError("need at least one panel shard per paired seed")
    expected = {}
    jobs = []
    for p, d, m, s in info:
        group = groups[seeds.index(s) :: len(seeds)] if a.paired else groups
        params = d["spec"]
        fixed = {
            k: v
            for k, v in params.items()
            if k not in ("name", "proposal", "screening", "config", "generator")
        }
        fixed["stream"] = (
            "behavior" if params["generator"].startswith("graft-") else params["generator"]
        )
        if m == a.wide_arm:
            if params["proposal"] != "short" or params["screening"] != "short":
                raise ValueError("extra-budget control is heuristic only")
            for fld in ("budget", "search_limit", "screen_limit"):
                if fixed[fld] % 3:
                    raise ValueError("wider control must be exactly 1.5 times")
                fixed[fld] = fixed[fld] * 2 // 3
        if expected.setdefault(s, fixed) != fixed:
            raise ValueError("unequal search budget")
        if meta["origin"] != d["origin"]:
            raise ValueError("origin changed")
        for j in a.generations or [len(d["rounds"])]:
            if j < 1 or j > len(d["rounds"]):
                raise ValueError("generation outside the trajectory")
            jobs.append(
                dict(
                    name=p.name + f"_g{j}",
                    world=str(p),
                    arm=m,
                    seed=s,
                    groups=group,
                    library=d["rounds"][j - 1]["output"],
                    generation=j,
                )
            )
    if not a.no_origin:
        # Split the common anchor over the same disjoint goal shards.
        for i, g in enumerate(groups):
            jobs.append(
                dict(
                    name=f"initial{i}",
                    world=None,
                    arm="initial",
                    seed=0,
                    groups=[g],
                    library=meta["origin"],
                    generation=0,
                )
            )
    return jobs


def run(a):
    inputs = [a.base, a.initial, a.panel, a.out, EXE, *a.runs]
    guard(*inputs)
    meta, tasks = load_panel(a.panel)
    a.out.mkdir(parents=True, exist_ok=a.resume)
    jobs = make_jobs(a, meta, tasks)
    plan = dict(panel=meta["panel"], jobs=jobs, paired=a.paired)
    if a.wide_arm:
        if not any(job["arm"] == a.wide_arm for job in jobs):
            raise ValueError("extra-budget comparison arm missing")
        plan["wide_arm"] = a.wide_arm
    manifest = a.out / "plan.json"
    if manifest.exists() and read(manifest) != plan:
        raise ValueError("changed comparison")
    write(manifest, plan)
    pending = []
    for job in jobs:
        path = a.out / job["name"]
        if (path / "result.json").is_file():
            item = read(path / "result.json")
            if (
                item["job"] != job
                or item["ledger"] != checksum(path / "solutions.jsonl.gz")
                or item["panel"] != meta["panel"]
            ):
                raise ValueError("invalid existing evaluation")
        else:
            pending.append((a.base, a.initial, a.panel, a.out, job))
    with ProcessPoolExecutor(
        a.workers, initializer=guard, initargs=tuple(inputs), max_tasks_per_child=1
    ) as pool:
        for outcome in pool.map(process, pending):
            print(*outcome, flush=True)
    write(
        a.out / "complete.json",
        dict(
            plan=checksum(manifest),
            results={j["name"]: checksum(a.out / j["name"] / "result.json") for j in jobs},
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "panel", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("runs", nargs="+", type=Path)
    p.add_argument("--generations", type=int, nargs="+")
    p.add_argument("--arms", nargs="+")
    p.add_argument("--paired", action="store_true")
    p.add_argument("--wide-arm", help="optional separately marked 1.5x heuristic sensitivity arm")
    p.add_argument("--no-origin", action="store_true")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--workers", type=int, default=4)
    run(p.parse_args())
