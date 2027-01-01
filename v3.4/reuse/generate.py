"""Generate disjoint populations from axioms alone. No theorem retrieval here."""

from argparse import ArgumentParser
from collections import Counter
from time import perf_counter, process_time
from pathlib import Path

from evolution.closure import Closure
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.panel import Splice
from evolution.proof import replay
from evolution.synthesis import Frontier, Limits, action_count, height
from evolution.terms import alpha_shape

from .common import (
    bases,
    cli,
    declare,
    load_base,
    origins,
    parallel,
    raw,
    seal,
    surface,
)


def grow(g, clauses, mode, seed, cfg):
    limits = Limits(cfg["max_open"], cfg["max_words"], cfg["max_calls"], cfg["merge"])
    if mode == "graft":
        from .graft import Graft

        return Graft(g, clauses, seed, limits)
    if mode == "closed":
        return Closure(g, clauses, seed, limits)
    if mode == "splice":
        return Splice(g, clauses, seed, limits)
    return Frontier(g, clauses, seed, limits, mode)


def manifest_paths(folder, systems):
    here = folder / "public"
    complete = read(folder / "complete.json")
    plan = read(folder / "plan.json")
    if complete["plan"] != key(plan):
        raise ValueError("different generation plan")
    files = []
    for n in systems:
        path = here / n / "surface.json.gz"
        if checksum(path) != complete["surfaces"][n]:
            raise ValueError("wrong exclusions")
        files.append(path)
    return files


def generate(job):
    a, n, plan, surfaces, local = job
    wall, cpu = perf_counter(), process_time()
    stop(a.out)
    folder = a.out / "public" / n
    private = a.out / "hidden" / n
    cfg = plan["config"]
    g = load_base(a.root, n)
    if plan["origins"][n] != g.info["sha"]:
        raise ValueError("input theory changed")
    clauses = raw(g)
    # No proofs or candidate library in this process. Only exact exclusion keys.
    excluded = set()
    for file in surfaces:
        if checksum(file) not in plan["excluded"]:
            raise ValueError("changed surfaces")
        excluded.update(read(file))
    banned = set()
    for file in local:
        if checksum(file) not in plan["prior"][n]:
            raise ValueError("changed local exclusions")
        banned.update(read(file)["statements"])
    seen = set()
    tags = set()
    costs = Counter()
    events = Counter()
    qs, ws, metadata, keys, runs = [], [], [], [], []
    for batch in range(cfg["batches"]):
        challenge = cfg.get("transfer") if batch >= cfg["batches"] // 2 else None
        for mode in challenge or cfg["modes"]:
            stop(a.out)
            seed = seed_of("v34", cfg["stage"], n, cfg["seed"] + batch, mode)
            stream = grow(g, clauses, mode, seed, cfg)
            count = Counter()
            for _ in range(cfg["draws"]):
                item = stream.advance()
                if item is None:
                    continue
                t = item.q
                length = action_count(item.path)
                if length < cfg["min_calls"] or (mode == "closed" and t.premises):
                    count["outside"] += 1
                    continue
                tag = t.tag()
                if tag in tags or tag in banned:
                    count["local_repeat"] += 1
                    continue
                tags.add(tag)
                signature = surface(g, t)
                if signature in excluded or signature in seen:
                    count["exposed"] += 1
                    continue
                replay(g, g.blueprints, item)
                seen.add(signature)
                keys.append(signature)
                qs.append(t.public())
                ws.append(item.path)
                metadata.append(
                    [
                        batch,
                        mode,
                        length,
                        height(item.path, clauses),
                        alpha_shape(t, g.outputs),
                        key([i if i >= 0 else -1 for i in item.path]),
                    ]
                )
                count["kept"] += 1
                count["closed"] += int(not t.premises)
                count["calls"] += length
                if count["kept"] == cfg["quota"]:
                    break
            count["shortfall"] = cfg["quota"] - count["kept"]
            runs.append(dict(batch=batch, mode=mode, seed=seed, counts=count, events=stream.stats))
            events.update(stream.stats)
            costs.update(count)
    if not qs:
        raise ValueError("empty corpus")
    write(folder / "questions.json.gz", qs)
    write(folder / "surface.json.gz", keys)
    write(private / "witnesses.json.gz", ws)
    write(private / "sources.json.gz", metadata)
    write(private / "sampling.json.gz", runs)
    pub = ("questions.json.gz", "surface.json.gz")
    hid = ("witnesses.json.gz", "sources.json.gz", "sampling.json.gz")
    common = dict(plan=key(plan), system=n, base=g.info["sha"], size=len(qs))
    seal(folder, common, pub)
    elapsed = perf_counter() - wall
    info = dict(
        **common,
        events=events,
        counts=costs,
        excluded=len(excluded),
        local=len(banned),
        seconds=elapsed,
        cpu=process_time() - cpu,
        public=checksum(folder / "receipt.json"),
    )
    seal(private, info, hid)
    return n, costs["kept"], costs["closed"], events["draws"], round(elapsed, 1)


def validate(folder, name, hidden=True):
    p = read(folder / "plan.json")
    info = None
    for side in ("public", "hidden") if hidden else ("public",):
        root = folder / side / name
        info = read(root / "receipt.json")
        if info["system"] != name or info["plan"] != key(p):
            raise ValueError("wrong data partition")
        if info["base"] != p["origins"][name]:
            raise ValueError("wrong grammar")
        for f in info:
            if f.endswith(".gz") and checksum(root / f) != info[f]:
                raise ValueError("changed corpus " + f)
    if hidden and info["public"] != checksum(folder / "public" / name / "receipt.json"):
        raise ValueError("swapped question sheets")
    return info


def run(a):
    cfg = read(a.config)
    if not cfg["modes"] or len(cfg["modes"]) != len(set(cfg["modes"])):
        raise ValueError("bad modes")
    if "transfer" in cfg:
        other = cfg["transfer"]
        if (
            cfg["batches"] % 2
            or not other
            or len(set(other)) != len(other)
            or set(other) & set(cfg["modes"])
        ):
            raise ValueError("transfer needs distinct mechanisms and two disjoint halves")
    if min(cfg["draws"], cfg["quota"], cfg["batches"], cfg["min_calls"] - 1) < 1:
        raise ValueError("bad sizes")
    excluded = []
    for d in a.exclude:
        prev = read(d / "plan.json")
        if prev["config"]["stage"] == cfg["stage"]:
            raise ValueError("repeat source stream")
        excluded.extend(manifest_paths(d, prev["origins"]))
    for src in a.catalog:
        for name in read(src / "complete.json")["systems"]:
            from .common import require

            note = require(src, name)
            path = src / name / "surface.json.gz"
            if note["surface.json.gz"] != checksum(path):
                raise ValueError("inconsistent prior")
            excluded.append(path)
    excluded.extend(a.filter)
    local = {n: [] for n in a.systems}
    for src in a.tags:
        for n in a.systems:
            local[n].append(src / n / "public.json.gz")
    plan = dict(
        config=cfg,
        origins=origins(a),
        excluded=[checksum(f) for f in excluded],
        prior={n: [checksum(f) for f in files] for n, files in local.items()},
        version=1,
    )
    declare(a.out, plan)
    jobs = []
    for n in a.systems:
        if (a.out / "hidden" / n / "receipt.json").exists():
            if not a.resume:
                raise FileExistsError(n)
            validate(a.out, n)
        else:
            jobs.append((a, n, plan, excluded, local[n]))
    parallel(
        generate,
        jobs,
        [
            *bases(a),
            *excluded,
            *(p for files in local.values() for p in files),
            a.out / "public",
            a.out / "hidden",
        ],
        a.workers,
    )
    totals = Counter()
    events = Counter()
    receipts = {}
    for n in a.systems:
        result = validate(a.out, n)
        receipts[n] = checksum(a.out / "hidden" / n / "receipt.json")
        totals.update(result["counts"])
        events.update(result["events"])
    meta = dict(
        plan=key(plan),
        hidden=receipts,
        counts=totals,
        events=events,
        surfaces={n: checksum(a.out / "public" / n / "surface.json.gz") for n in a.systems},
    )
    write(a.out / "complete.json", meta)
    print(cfg["stage"], dict(totals), dict(events), flush=True)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("--exclude", nargs="*", type=Path, default=[])
    p.add_argument("--catalog", nargs="*", type=Path, default=[])
    p.add_argument("--filter", nargs="*", type=Path, default=[])
    p.add_argument("--tags", nargs="*", type=Path, default=[])
    run(p.parse_args())
