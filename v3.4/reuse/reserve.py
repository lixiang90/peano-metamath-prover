"""Use a large bank only on already paid states after the incumbent fails.

A failed lookup never spawns a search state. It costs unification attempts
from the same limit as the foreground run. The reference proofs and queue
are immutable. Each arm scans its own candidates from scratch.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter, process_time

from evolution.control import Guidance
from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.match import bits
from evolution.proof import Derivation
from evolution.search import Answer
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
    require,
    seal,
)
from .constraints import Shared
from .generate import validate
from .interior import Live, Working
from .lock import load_lock
from .obstacles import run_queue
from .policy import load
from .tail import Index, application, bitset
from .transfer import expand_requests, library, predecessor_paths


def partitions(book, chosen, cfg):
    """Common sorted bank, so every subset preserves the same tie order."""
    old = [Derivation.read(r) for r in book["prior"]]
    current = [Derivation.read(r) for r in book["installed"]]
    available = [Derivation.read(r["derivation"]) for r in book["bank"]]
    cut = len(current)
    base = (1 << cut) - 1
    union = sorted({j for group in chosen.values() for j in group})
    names = {**chosen, "union": union, "catalog": range(len(available))}
    masks = {"prior": 0}
    for name, variant in cfg["variants"].items():
        value = base if variant.get("installed") else 0
        k = variant.get("shelf", variant.get("active"))
        if k is not None:
            value |= bitset(cut + i for i in names[k])
        masks[name] = value
    if masks.get("incumbent") != base or not base:
        raise ValueError("missing incumbent")
    return old, current + available, masks, list(range(len(available))), cut


def record(owner, q, mask):
    p = Working(owner, q, mask)
    guide = (
        Guidance(owner.controller, q, owner.decisions, owner.guide) if owner.guide != "none" else None
    )
    turns = []

    def visited(t):
        if t.address and len(t.state.pending) == 1 and len(t.address) < p.budget.height:
            turns.append(t)

    answer = run_queue(p, guide, visited)
    return answer, p, turns


class Reserve:
    def __init__(self, g, items, offset, cap):
        self.index = Index(g, items)
        self.offset = offset
        self.shared = Shared(items)
        self.cap = cap

    def attempt(self, state, mask, trace=None):
        before, p, holes = state
        if before.path or not holes or not mask:
            return before
        allowed, slots = self.index.prepare(p.rigid, mask)
        if not allowed:
            return before
        visible = self.shared.visible(p.rigid)
        spent = before.tested
        for t in reversed(holes):
            group = allowed & self.index.heads.mask(t.term, t.state.types, p.rigid.sorts)
            possible = self.shared.allow(t.term, visible, group)
            for j in bits(possible):
                if spent == p.budget.tests:
                    return Answer((), before.expanded, spent, "limit")
                cost, path = application(
                    self.index, p, t, j, slots, self.offset, min(self.cap, p.budget.tests - spent)
                )
                spent += cost
                if trace is not None:
                    trace.append((t.address, j, cost, path))
                if path:
                    return Answer(path, before.expanded, spent, "bridge")
        return Answer((), before.expanded, spent, "limit" if spent == p.budget.tests else before.reason)


def service(g, old, peers, cut, cfg, model, masks):
    # Concurrent controls need only a small active sublibrary. No giant
    # fingerprint changes their ordinary search or model decisions.
    active = 0
    for name, v in cfg["variants"].items():
        if "active" in v:
            active |= masks[name]
    active |= masks["incumbent"]
    order = list(bits(active))
    live = Live(g, model, old, [peers[i] for i in order], cfg)
    reserve = Reserve(g, peers[cut:], live.offset + cut, cfg["cap"])
    mapping = {
        name: bitset(k for k, i in enumerate(order) if (1 << i) & value) for name, value in masks.items()
    }
    if order[:cut] != list(range(cut)):
        raise ValueError("partial background")
    return live, reserve, mapping, order


def branch(mask, cut):
    installed = mask & ((1 << cut) - 1)
    if installed not in (0, (1 << cut) - 1):
        raise ValueError("partial incumbent")
    return "incumbent" if installed else "prior"


def measure(g, qs, n, cfg, old, peers, masks, ids, cut, model):
    from .physical import renumber

    live, reserve, mapping, order = service(g, old, peers, cut, cfg, model, masks)
    main = {k: [] for k in masks}
    times = []
    counts = Counter()
    probes = {}
    rng = Random(seed_of("reserve", cfg["seed"], n))
    base = ["prior", "incumbent"]
    others = [k for k in main if k not in base]
    for start in range(0, len(qs), cfg["block"]):
        stop()
        batch = qs[start : start + cfg["block"]]
        states = {}
        common = {}
        rng.shuffle(base)
        for name in base:
            t, c = perf_counter(), process_time()
            states[name] = [record(live, q, mapping[name]) for q in batch]
            common[name] = (perf_counter() - t, process_time() - c)
            times.append([start, name, *common[name]])
            main[name].extend(value[0].public() for value in states[name])
        rng.shuffle(others)
        for name in others:
            link = branch(masks[name], cut)
            variant = cfg["variants"][name]
            t, c = perf_counter(), process_time()
            if "active" in variant:
                results = [renumber(live.solve(q, mapping[name]), live.offset, order) for q in batch]
                x, y = 0, 0
            else:
                results = [reserve.attempt(value, masks[name] >> cut) for value in states[link]]
                for a, (b, p, _) in zip(results, states[link], strict=True):
                    if (
                        a.expanded != b.expanded
                        or not b.tested <= a.tested <= p.budget.tests
                        or (b.path and a != b)
                    ):
                        raise ValueError("displaced an answer or overspent")
                x, y = common[link]
            times.append([start, name, perf_counter() - t + x, process_time() - c + y])
            main[name].extend(r.public() for r in results)
        # No intervention affects an answer. Each restart has its own ledger.
        for at, q in enumerate(batch):
            i = start + at
            cache = {}

            def lookup(mask, method):
                if (mask, method) in cache:
                    return cache[mask, method]
                label = branch(mask, cut)
                if method == "once":
                    ans = reserve.attempt(states[label][at], mask >> cut)
                else:
                    if mask != masks[label]:
                        raise ValueError("deep intervention on wrong arm")
                    live.settings(
                        {
                            **cfg,
                            "budget": cfg["stress"],
                            "guide": "none" if method == "symbolic" else cfg["guide"],
                        }
                    )
                    ans = live.solve(q, mask)
                    live.settings(cfg)
                counts.update(restarts=1, deep=int(method != "once"), tested=ans.tested)
                cache[mask, method] = ans.public()
                return cache[mask, method]

            observed, recheck = expand_requests(cfg, masks, main, i, live.offset, lookup)
            if observed:
                probes[str(i)] = [observed, recheck]
                counts["cases"] += 1
    return dict(answers=main, interventions=probes, timing=times), counts


def worker(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    cfg = plan["config"]
    g = load_base(a.root, n)
    old, peers, masks, ids, cut = library(a.lock, n, cfg)
    if (
        key([masks, ids, cut]) != plan["mapping"][n]
        or g.info["sha"] != plan["origins"][n]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("input drift")
    qs = questions(a.source, n)[: a.limit]
    run = measure
    if cfg.get("succession"):
        from .ladder import measure as run
    ledger, counts = run(g, qs, n, cfg, old, peers, masks, ids, cut, load(a.lock / "core"))
    folder = a.out / n
    write(folder / "ledger.json.gz", ledger)
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        offset=len(g.blueprints) + len(old),
        installed=cut,
        targets=len(qs),
        counts=counts,
        sizes={k: v.bit_count() for k, v in masks.items()},
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["ledger.json.gz"])
    return n, len(qs), counts["cases"], counts["deep"], round(note["seconds"], 2)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("source", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/future")
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    frozen = load_lock(a.lock)
    cfg = read(a.config)
    gen = read(a.source / "plan.json")["config"]
    if (
        gen != cfg["generation"]
        or gen["stage"] != cfg["source"]
        or frozen["files"]["core/model.json"] != cfg["model"]
    ):
        raise ValueError("wrong experiment")
    if cfg.get("succession") and cfg["succession"] != frozen["inputs"]["ancestor"]:
        raise ValueError("mismatched parents")
    if checksum(a.lock / "lock.json") != cfg["bank"]:
        raise ValueError("wrong bank")
    mapping = {}
    for n in a.systems:
        _, _, masks, ids, cut = library(a.lock, n, cfg)
        mapping[n] = key([masks, ids, cut])
    plan = dict(
        config=cfg,
        origins=origins(a),
        questions={n: validate(a.source, n, False)["questions.json.gz"] for n in a.systems},
        mapping=mapping,
        limit=a.limit,
        generation=gen,
        lock=checksum(a.lock / "lock.json"),
        reserve=checksum(a.config),
    )
    a.source = a.source / "public"
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        worker,
        jobs,
        [
            *bases(a),
            a.source,
            a.out,
            a.lock / "core",
            a.lock / "banks",
            a.lock / "admit",
            *predecessor_paths(a.lock, cfg),
        ],
        a.workers,
    )
    finish(a.out, a.systems)
    print(sum((Counter(require(a.out, n)["counts"]) for n in a.systems), Counter()))
