"""Evaluate fixed live shelves. Workers have no training records or proof witnesses.

For every foreground gain, ask for a one-entry withdrawal and a one-entry library.
Prior answers never alter the main search, which is finished for all methods first.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.ledger import checksum, key, read, write, stop, seed_of
from evolution.proof import Derivation

from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    seal,
)
from .generate import validate
from .interior import Live
from .live import members
from .lock import load_lock
from .policy import load
from .tail import bitset


def predecessor_paths(lock, cfg):
    if cfg.get("revised"):
        extra = lock.parent / "selection"
        paths = [extra / "lock.json", extra / "admit", lock / "lock.json"]
        if cfg.get("balance"):
            paths.append(lock.parent / "balance")
        return paths
    if not cfg.get("succession"):
        return []
    previous = lock.parent / "future"
    return [previous / "lock.json", previous / "banks"]


def library(lock, n, cfg):
    book = read(lock / "banks" / (n + ".json.gz"))
    stable = [Derivation.read(r) for r in book["prior"]]
    current = [Derivation.read(r) for r in book["installed"]]
    chosen = read(lock / "admit" / (n + ".json"))
    if cfg.get("balance") and not cfg.get("revised"):
        raise ValueError("missing predecessor")
    for key_, location in (("revised", "selection"), ("balance", "balance")):
        if not cfg.get(key_):
            continue
        extra = lock.parent / location
        if checksum(extra / "lock.json") != cfg[key_] or cfg.get("succession"):
            raise ValueError("wrong revision")
        manifest = read(extra / "lock.json")
        if key_ == "balance" and manifest["plan"]["revised"] != cfg["revised"]:
            raise ValueError("different support")
        name = "admit/" + n + ".json"
        if (
            manifest["plan"]["lock"] != checksum(lock / "lock.json")
            or checksum(extra / name) != manifest["files"][name]
        ):
            raise ValueError("changed selection")
        new = read(extra / name)
        if chosen.keys() & new.keys() or any(
            len(set(v)) != cfg["quota"]
            or len(v) != cfg["quota"]
            or any(not 0 <= j < len(book["bank"]) for j in v)
            for v in new.values()
        ):
            raise ValueError("invalid admissions")
        chosen.update(new)
    if cfg.get("succession"):
        from .ladder import partitions

        previous = lock.parent / "future"
        if checksum(previous / "lock.json") != cfg["succession"]:
            raise ValueError("different earlier layer")
        spec = read(previous / "lock.json")
        name = "banks/" + n + ".json.gz"
        if checksum(previous / name) != spec["files"][name]:
            raise ValueError("changed previous layer")
        return partitions(read(previous / name), book, chosen, cfg)
    if cfg.get("deferred"):
        from .reserve import partitions

        return partitions(book, chosen, cfg)
    ids = sorted({k for group in chosen.values() for k in group})
    lookup = {j: i + len(current) for i, j in enumerate(ids)}
    peers = current + [Derivation.read(book["bank"][j]["derivation"]) for j in ids]
    incumbent = (1 << len(current)) - 1
    options = {"prior": 0}
    for tag, variant in cfg["variants"].items():
        mask = incumbent if variant.get("installed") else 0
        if "shelf" in variant:
            active = chosen[variant["shelf"]]
            if len(active) != cfg["quota"] or len(set(active)) != cfg["quota"]:
                raise ValueError("bad admission capacity")
            mask |= bitset(lookup[i] for i in active)
        options[tag] = mask
    if options.get("incumbent") != incumbent or not incumbent:
        raise ValueError("missing installed control")
    return stable, peers, options, ids, len(current)


def reference(cfg, name):
    return "incumbent" if cfg["variants"][name].get("installed") else "prior"


def requests(cfg, masks, main, i, offset):
    for name, variant in cfg["variants"].items():
        if "shelf" not in variant:
            continue
        base = reference(cfg, name)
        if not main[name][i][0] or main[base][i][0]:
            continue
        for j in members(main[name][i][0], offset):
            bit = 1 << j
            if not masks[name] & bit:
                raise ValueError("wrong active mask")
            if not bit & masks[base]:
                yield name, base, j, masks[name] ^ bit, masks[base] | bit


def expand_requests(cfg, masks, main, idx, offset, lookup):
    """A pure table transform. The same requests are reconstructed during review."""
    probes = {}
    needed = set()
    for name, base, j, a, b in requests(cfg, masks, main, idx, offset):
        remove = lookup(a, "once")
        alone = lookup(b, "once")
        probes.setdefault(name, {})[str(j)] = [remove, alone]
        if not remove[0] and offset + j in alone[0]:
            needed.add(base)
    stress = {
        name: [lookup(masks[name], guide) for guide in ("deep", "symbolic")] for name in sorted(needed)
    }
    return probes, stress


def worker(job):
    a, n, plan = job
    folder = a.out / n
    t, c = perf_counter(), process_time()
    cfg = plan["config"]
    g = load_base(a.root, n)
    if (
        g.info["sha"] != plan["origins"][n]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("different targets")
    old, peers, masks, ids, split = library(a.lock, n, cfg)
    if key([masks, ids, split]) != plan["mapping"][n]:
        raise ValueError("inconsistent arms")
    core = load(a.lock / "core")
    engine = Live(g, core, old, peers, cfg)
    qs = questions(a.source, n)[: a.limit]
    rng = Random(seed_of("future", cfg["seed"], n))
    answers = {name: [] for name in masks}
    times = []
    counts = Counter()
    for start in range(0, len(qs), cfg["block"]):
        stop(a.out)
        batch = qs[start : start + cfg["block"]]
        order = list(masks)
        rng.shuffle(order)
        for name in order:
            tic, cpu = perf_counter(), process_time()
            raw = [engine.solve(q, masks[name]) for q in batch]
            times.append([start, name, perf_counter() - tic, process_time() - cpu])
            answers[name].extend(r.public() for r in raw)
    checkpoint = process_time()
    interventions = {}
    stress = {**cfg, "budget": cfg["stress"]}
    for i, q in enumerate(qs):
        if not i % 48:
            stop(a.out)
        cache = {}

        def respond(mask, method):
            token = mask, method
            if token in cache:
                counts["repeated_requests"] += 1
                return cache[token]
            if method != "once":
                engine.settings({**stress, "guide": "none" if method == "symbolic" else cfg["guide"]})
            r = engine.solve(q, mask)
            if method != "once":
                engine.settings(cfg)
            counts.update(
                additional=1, extra_states=r.expanded, extra_tests=r.tested, deep=int(method != "once")
            )
            cache[token] = row = r.public()
            return row

        observed, large = expand_requests(cfg, masks, answers, i, engine.offset, respond)
        if observed:
            counts.update(touched=1, controls=sum(map(len, observed.values())))
            interventions[str(i)] = [observed, large]
    counts["extra_cpu"] = process_time() - checkpoint
    write(folder / "ledger.json.gz", dict(answers=answers, interventions=interventions, timing=times))
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        offset=engine.offset,
        installed=split,
        targets=len(qs),
        counts=counts,
        usage=engine.stats,
        seconds=perf_counter() - t,
        cpu=process_time() - c,
    )
    seal(folder, note, ["ledger.json.gz"])
    return n, len(qs), counts["controls"], counts["deep"], round(note["seconds"], 2)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/future")
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    spec = load_lock(a.lock)
    cfg = spec["experiment"]
    generation = read(a.source / "plan.json")["config"]
    if generation != spec["generation"] or generation["stage"] != cfg["source"]:
        raise ValueError("wrong target source")
    mapping = {}
    digests = {}
    files = []
    for n in a.systems:
        _, _, options, ids, split = library(a.lock, n, cfg)
        mapping[n] = key([options, ids, split])
        digests[n] = validate(a.source, n, False)["questions.json.gz"]
        files.append(a.source / "public" / n / "questions.json.gz")
    a.source = a.source / "public"
    plan = dict(
        config=cfg,
        origins=origins(a),
        questions=digests,
        mapping=mapping,
        limit=a.limit,
        generation=generation,
        lock=checksum(a.lock / "lock.json"),
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        worker,
        jobs,
        [*bases(a), a.out, a.lock / "core", a.lock / "admit", a.lock / "banks", *files],
        a.workers,
    )
    finish(a.out, a.systems)
