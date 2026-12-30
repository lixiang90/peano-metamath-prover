"""Budgeted generations with delayed feedback and a shared conjecture scorer.

One world has one starting library. The pooled stream can be larger than the
fixed proof budget. A policy may change which goals receive that budget and/or
the order of the verified structural discoveries submitted to the same sieve.
"""

import argparse
import gc
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from functools import lru_cache
import gzip
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter, process_time
from types import SimpleNamespace

from .behavior import sample
from .chronicle import admit, agenda_for, checked_blocks, extend, short_order, verify_blocks
from .core import Arena, Claim
from .official import confirmed
from .limits import Exhausted, Meter
from .records import EXE, check_time, checksum, dump, guard, read, write
from .revisit import solve_task


@dataclass(frozen=True)
class World:
    name: str
    seed: int
    generations: int = 5
    graphs: int = 1
    samples: int = 12_000
    width: int = 9
    variables: int = 3
    ground: int = 9
    probes: int = 26
    alphabet: int = 3
    fanout: int = 8
    flat: bool = True
    extend: int = 6
    bridges: int = 0
    pool: int = 128
    budget: int = 48
    quota: int = 12
    cap: int = 32
    rounds: int = 4
    proposal: str = "short"
    screening: str = "short"
    config: str = ""
    generator: str = "behavior"
    search_limit: int = 0
    screen_limit: int = 0

    def public(self):
        return {
            k: v for k, v in asdict(self).items() if v or k not in ("search_limit", "screen_limit")
        }

    def __post_init__(self):
        if not self.name.replace("_", "").replace("-", "").isalnum():
            raise ValueError("unsafe run name")
        if self.pool < self.budget or min(self.generations, self.graphs, self.budget) <= 0:
            raise ValueError("invalid budget")
        if self.seed < 3500000 or self.seed + self.generations * self.graphs > 3900000:
            raise ValueError("seed outside declared splits")
        if self.needs_model() != bool(self.config):
            raise ValueError("policy inputs do not match")
        if "coverage" in (self.proposal, self.screening) and self.needs_model():
            raise ValueError("coverage control is parameter free")
        if self.quota < 0:
            raise ValueError("negative capacity")

    def needs_model(self):
        learned = self.generator.startswith("graft-") and self.generator != "graft-uniform"
        return (
            learned
            or self.proposal not in {"short", "random", "mixed", "reverse", "coverage"}
            or self.screening not in {"short", "random", "lottery", "coverage"}
        )

    def settings(self):
        return dict(cap=self.cap, rounds=self.rounds, preference="walk")


def generate(ag, spec, seed, graft=None):
    a = SimpleNamespace(**asdict(spec), limit=spec.pool)
    if graft is not None:
        a.transform = graft.mutator(seed, 0.35)
    if spec.generator == "behavior" or spec.generator.startswith("graft-"):
        return sample(ag, a, seed)
    from .other_streams import sample_cases

    return sample_cases(ag, a, seed)


def distinct(groups):
    pooled = {}
    for group in groups:
        for row in group:
            pooled.setdefault(row["id"], row)
    return list(pooled.values())


def select(groups, spec, seed, scores):
    # Preserve legacy per-graph prefix order and first occurrence. Even a
    # guided policy gets at most as many *distinct* slots as that prefix here.
    short = distinct(g[: spec.budget] for g in groups)
    if spec.proposal == "short":
        return short
    pool = distinct(groups)
    if spec.proposal == "reverse":
        from .surface import undirected

        chosen = []
        later = []
        used = set()
        for r in pool:
            k = undirected(Claim.read(r["q"]))
            (later if k in used else chosen).append(r)
            used.add(k)
        return (chosen + later)[: len(short)]
    if spec.proposal in {"mixed", "random"}:
        rng = Random(seed + 15_000_000)
        keep = short[: len(short) // 2] if spec.proposal == "mixed" else []
        taken = {r["id"] for r in keep}
        rest = [r for r in pool if r["id"] not in taken]
        return keep + rng.sample(rest, len(short) - len(keep))
    from .compass import propose

    picked = propose(spec.proposal, scores, pool, short)
    allowed = {r["id"] for r in pool}
    if len(picked) != len(short) or len({r["id"] for r in picked} & allowed) != len(short):
        raise ValueError("changed number of public proof slots")
    return picked


def rank(cases, spec, seed, scores):
    rows = [r for r in cases if r["mode"] == "structural"]
    if spec.screening == "short":
        rows.sort(key=short_order)
    elif spec.screening in {"lottery", "random"}:
        rows.sort(key=lambda r: r["id"])
        Random(10_000_000 + seed + 1).shuffle(rows)
    else:
        from .compass import screen

        rows = screen(spec.screening, scores, rows)
    return ["closed." + r["id"] for r in rows]


def label(row):
    return ("closed." if row["mode"] == "structural" else "other.") + row["id"]


def grow(lib, spec, number, folder, work, model, graft=None):
    start = perf_counter()
    cpu = process_time()
    seed = spec.seed + (number - 1) * spec.graphs
    agenda = agenda_for(lib)
    streams = [generate(agenda, spec, s, graft) for s in range(seed, seed + spec.graphs)]
    reports, groups = zip(*streams)
    pooled = distinct(groups)
    scores = {}
    seen = [dict(id=r["id"], q=r["q"], seed=r["seed"], index=r["index"]) for r in pooled]
    ready = perf_counter()
    cpu_ready = process_time()
    if "coverage" in (spec.proposal, spec.screening) and seen:
        from .surface import Surface, sides

        surface = Surface.public(agenda, seen)
        for row, q in zip(seen, surface.claims, strict=True):
            a, b = sides(q)
            left = surface.reach(a, b, q.types)[1]
            right = surface.reach(b, a, q.types)[1]
            scores[row["id"]] = (left | right).bit_count() / len(seen)
        surface.reach.cache_clear()
        surface.existing.cache_clear()
    if model is not None:
        scores = model.score(agenda, seen)
        if set(scores) != {r["id"] for r in seen}:
            raise ValueError("policy must score public conjectures before search")
    if spec.generator.startswith("graft-"):
        from .compass import Graft

        graft = Graft(seen, scores, spec.generator.split("-", 1)[1])
    proposal = select(groups, spec, seed, scores)
    search = perf_counter()
    cpu_search = process_time()
    records = []
    meter = Meter(spec.search_limit)
    agenda.meter = meter
    for r in proposal:
        check_time(folder.parent)
        public = dict(r, config=spec.settings())
        try:
            outcome = solve_task(agenda, public)
        except Exhausted as exc:
            records.append(dict(public, mode="budget", steps=[], trials=exc.trials))
            break
        records.append(dict(public, mode=outcome["trials"][-1], **outcome))
    tested = perf_counter()
    cpu_tested = process_time()
    cost = Counter(meter)
    agenda.meter = Meter(spec.screen_limit)
    blocks = checked_blocks(
        lib, ((label(r), Claim.read(r["q"]), r["steps"]) for r in records if r["steps"])
    )
    certs = verify_blocks(lib, work, blocks)
    certified = perf_counter()
    cpu_certified = process_time()
    ranking = rank(records, spec, seed, scores)
    kept, reasons, screening = admit(
        agenda, records, ranking, spec.quota, lottery=spec.screening == "lottery"
    )
    screened = perf_counter()
    cpu_screen = process_time()
    file = work / f"s{number}.mm"
    state = extend(lib, file, blocks, kept)
    append = b"".join(blocks[n] for n in kept)
    for row in seen:
        if scores:
            row["prediction"] = scores[row["id"]]
    ledger = folder / f"g{number}.jsonl.gz"
    pool = folder / f"p{number}.jsonl.gz"
    dump(ledger, records)
    dump(pool, seen)
    stats = dict(
        generation=number,
        seed=seed,
        parent=lib.base,
        reports=reports,
        hypotheses=len(seen),
        attempted=len(records),
        solved=len(blocks),
        trials=sum(len(r["trials"]) for r in records),
        outcomes=Counter(r["mode"] for r in records),
        search=cost,
        screening=screening + Counter(agenda.meter),
        kept=kept,
        ranking=ranking,
        committed=len(proposal),
        search_cut=meter.closed,
        screen_cut=agenda.meter.closed,
        decisions=reasons,
        ledger=checksum(ledger),
        pool=checksum(pool),
        proofs=certs,
        output=state["sha256"] if state else lib.base,
        added_bytes=len(append),
        certificate=state,
        seconds=dict(
            generate=ready - start,
            infer=search - ready,
            solve=tested - search,
            cpu_generate=cpu_ready - cpu,
            cpu_infer=cpu_search - cpu_ready,
            cpu_solve=cpu_tested - cpu_search,
            cpu_screen=cpu_screen - cpu_certified,
            cpu_without_checks=(cpu_tested - cpu) + (cpu_screen - cpu_certified),
            verify_proposals=certified - tested,
            screen=screened - certified,
            verify_snapshot_and_log=perf_counter() - screened,
            cpu=process_time() - cpu,
        ),
    )
    return stats, file if state else None, append, graft


@lru_cache(1)
def original(base, initial):
    return Arena(base, initial)


@lru_cache(1)
def predictor(path):
    if read(path / "model.json").get("kind") == "empirical":
        from .lookup import Table

        return Table(path)
    from .compass import Compass

    return Compass(path)


def explore(job):
    base, initial, out, spec, weights, resume = job
    check_time(out)
    started = perf_counter()
    folder = out / spec.name
    folder.mkdir(exist_ok=resume)
    lib = original(base, initial)
    model = predictor(weights / spec.config) if spec.needs_model() else None
    report = dict(
        spec=spec.public(), origin=lib.base, rounds=[], model=model.identity if model else None
    )
    prior = []
    if resume and (folder / "progress.json").exists():
        saved = read(folder / "progress.json")
        prior = saved.pop("rounds")
        if saved != {k: v for k, v in report.items() if k != "rounds"}:
            raise ValueError("changed policy or starting snapshot")
    with TemporaryDirectory(dir=folder) as tmp:
        supplement = []
        graft = None
        for number in range(1, spec.generations + 1):
            check_time(out)
            if number <= len(prior):
                from .records import load

                state = prior[number - 1]
                ledger = folder / f"g{number}.jsonl.gz"
                pool = folder / f"p{number}.jsonl.gz"
                if (lib.base, checksum(ledger), checksum(pool)) != (
                    state["parent"],
                    state["ledger"],
                    state["pool"],
                ):
                    raise ValueError("partial world modified")
                rows = {label(r): r for r in load(ledger)}
                blocks = checked_blocks(
                    lib, ((n, Claim.read(rows[n]["q"]), rows[n]["steps"]) for n in state["kept"])
                )
                file = Path(tmp) / f"s{number}.mm"
                saved = extend(lib, file, blocks, state["kept"])
                if (saved["sha256"] if saved else lib.base) != state["output"]:
                    raise ValueError("changed historical proof")
                if not saved:
                    file = None
                extra = b"".join(blocks.values())
                if spec.generator.startswith("graft-"):
                    from .compass import Graft

                    seen = list(load(pool))
                    scores = {r["id"]: r.get("prediction") for r in seen}
                    graft = Graft(seen, scores, spec.generator.split("-", 1)[1])
            else:
                state, file, extra, graft = grow(lib, spec, number, folder, Path(tmp), model, graft)
            supplement.append(extra)
            report["rounds"].append(state)
            write(folder / "progress.json", report)
            if file and number < spec.generations:
                lib = Arena(base, file)
            # Cached compile() retains every old arena; clear between generations.
            lib.compile.cache_clear()
            gc.collect()
        dest = folder / "suffix.mm.gz"
        dest.write_bytes(gzip.compress(b"".join(supplement), compresslevel=5, mtime=0))
        report.update(
            suffix=checksum(dest), seconds=perf_counter() - started, resumed_rounds=len(prior)
        )
        write(folder / "world.json", report)
    return spec.name, sum(len(g["kept"]) for g in report["rounds"]), report["seconds"]


def read_world(folder):
    info = read(folder / "world.json")
    s = World(**info["spec"])
    if s.name != folder.name or len(info["rounds"]) != s.generations:
        raise ValueError("incomplete trajectory")
    suffix = folder / "suffix.mm.gz"
    if checksum(suffix) != info["suffix"]:
        raise ValueError("changed verified supplement")
    parent = info["origin"]
    for i, g in enumerate(info["rounds"], 1):
        if (g["generation"], g["parent"], g["seed"]) != (i, parent, s.seed + (i - 1) * s.graphs):
            raise ValueError("broken timeline")
        for p, k in (("g", "ledger"), ("p", "pool")):
            if checksum(folder / f"{p}{i}.jsonl.gz") != g[k]:
                raise ValueError(f"altered {k}")
        parent = g["output"]
    return info


def materialize(initial, folder, dest, number=None):
    """Restore exactly a chosen historical snapshot for a fresh checker."""
    info = read_world(folder)
    start = confirmed(initial)
    if info["origin"] != start["sha256"]:
        raise ValueError("unexpected initial library")
    body = initial.read_bytes()
    delta = gzip.decompress((folder / "suffix.mm.gz").read_bytes())
    pos = 0
    for g in info["rounds"][:number]:
        end = pos + g["added_bytes"]
        body += delta[pos:end]
        if sha256(body).hexdigest() != g["output"]:
            raise ValueError("shelf mismatch")
        pos = end
    if number is None and pos != len(delta):
        raise ValueError("unexpected trailing proofs")
    dest.write_bytes(body)


def run(a):
    configs = read(a.plan)
    specs = [World(**row) for row in configs]
    if not specs or len({s.name for s in specs}) != len(specs):
        raise ValueError("empty plan or name collision")
    inputs = [a.base, a.initial, a.plan, a.out, EXE]
    if any(s.needs_model() for s in specs):
        if a.weights is None or any(Path(s.config).name != s.config for s in specs):
            raise ValueError("supply one policy root")
        inputs.append(a.weights)
    guard(*inputs)
    a.out.mkdir(exist_ok=a.resume, parents=True)
    jobs = []
    for s in specs:
        child = a.out / s.name
        if a.resume and (child / "world.json").exists():
            data = read_world(child)
            if data["spec"] != s.public() or data["origin"] != checksum(a.initial):
                raise ValueError("cannot resume a changed plan")
            continue
        jobs.append((a.base, a.initial, a.out, s, a.weights, a.resume))
    write(a.out / "plan.json", [s.public() for s in specs])
    with ProcessPoolExecutor(
        a.workers, max_tasks_per_child=1, initializer=guard, initargs=tuple(inputs)
    ) as pool:
        for name, size, time in pool.map(explore, jobs):
            print(f"{name} +{size} in {time:.1f}s", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("base", "initial", "plan", "out"):
        p.add_argument(arg, type=Path)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--weights", type=Path)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
