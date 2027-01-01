"""Physically rebuild separate libraries for equal-work controls.

On all intervention problems, independently replay both directions using the
interior search's transition procedure in place of the final-hole matcher.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from time import process_time, perf_counter

from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.match import bits
from evolution.proof import Derivation, rules, replay
from evolution.search import Answer
from .adjudicate import verified_controls
from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    parallel,
    pending,
    questions,
    require,
    seal,
)
from .interior import Live, advance
from .lock import load_lock
from .physical import renumber
from .policy import load
from .reserve import Reserve, record, branch
from .tail import flatten
from .transfer import library, reference, predecessor_paths


class Loaded:
    """Use the same two-stage lookup on smaller questions in deletion audits."""

    def __init__(self, g, model, old, peers, cut, cfg):
        self.engine = Live(g, model, old, peers[:cut], cfg)
        self.g = g
        self.cut = cut
        self.library = old + peers
        self.db = rules(g, self.library)
        self.offset = self.engine.offset
        self.back = Reserve(g, peers[cut:], self.offset + cut, cfg["cap"])

    def checked(self, q, path):
        from .tail import audit_path

        return audit_path(self.g, self.db, self.library, q, path)

    def settings(self, cfg):
        self.engine.settings(cfg)

    def solve(self, q, mask):
        foreground = 0 if branch(mask, self.cut) == "prior" else self.engine.full
        return self.back.attempt(record(self.engine, q, foreground), mask >> self.cut)


class Separate:
    """No inactive candidates in the solver or the secondary index."""

    def __init__(self, g, model, cfg, old, peers, masks, cut, name):
        option = {
            "inc10": "incumbent",
            "inc12": "incumbent",
            "unlearned": "incumbent",
            "symbolicStack": "stack",
            "unlearnedPrior": "prior",
            "symbolic18": "prior",
            "symbolic27": "prior",
        }.get(name, name)
        self.order = list(bits(masks[option]))
        variant = cfg["variants"].get(option, {})
        delay = "shelf" in variant
        k = (cut if variant.get("installed") else 0) if delay else len(self.order)
        budget = cfg["physical"]["controls"].get(name, cfg["budget"])
        guide = (
            "none"
            if name in ("unlearned", "unlearnedPrior", "symbolicStack", "symbolic18", "symbolic27")
            else cfg["guide"]
        )
        self.engine = Live(
            g, model, old, [peers[i] for i in self.order[:k]], {**cfg, "budget": budget, "guide": guide}
        )
        self.reserve = None
        if delay:
            self.reserve = Reserve(
                g, [peers[i] for i in self.order[k:]], self.engine.offset + k, cfg["cap"]
            )

    def run(self, q):
        if self.reserve is None:
            ans = self.engine.solve(q, self.engine.full)
        else:
            state = record(self.engine, q, self.engine.full)
            ans = self.reserve.attempt(state, self.reserve.index.full)
        return renumber(ans, self.engine.offset, self.order)


def alternative(reserve, state, mask):
    """Independently rebuild admissible lists and use a generic transition."""
    before, p, holes = state
    if before.path or not mask or not holes:
        return before
    index = reserve.index
    # The entire index is used here. Only legal IDs are physically enumerated.
    allowed, slots = index.prepare(p.rigid, index.full)
    remaining = p.budget.tests - before.tested
    visible = reserve.shared.visible(p.rigid)
    for turn in reversed(holes):
        group = index.heads.mask(turn.term, turn.state.types, p.rigid.sorts) & allowed
        candidates = [
            i for i in bits(reserve.shared.allow(turn.term, visible, group)) if (1 << i) & mask
        ]
        for j in candidates:
            if remaining <= 0:
                return Answer((), before.expanded, p.budget.tests, "limit")
            result = advance(
                index,
                j,
                reserve.offset,
                turn,
                p,
                slots,
                min(remaining, reserve.cap),
                False,
                fast_rigid=True,
            )
            if result.edge is not None:
                raise ValueError("unpaid new state")
            remaining -= result.steps
            if result.final:
                return Answer(result.final, before.expanded, p.budget.tests - remaining, "bridge")
    return Answer(
        (), before.expanded, p.budget.tests - remaining, "limit" if not remaining else before.reason
    )


def interventions(g, net, cfg, qs, old, peers, masks, cut, summary):
    base = {
        k: Live(g, net, old, [peers[i] for i in bits(masks[k])], cfg) for k in ("prior", "incumbent")
    }
    offset = base["prior"].offset
    controls = Reserve(g, peers[cut:], offset + cut, cfg["cap"])
    counts = Counter()
    log = []
    for num, (i, data) in enumerate(summary["interventions"].items()):
        if not num % 32:
            stop()
        i = int(i)
        q = qs[i]
        tests = verified_controls(cfg, masks, summary["answers"], i, offset, data)
        for arm in data[0]:
            for name in (arm, reference(cfg, arm)):
                tests[masks[name], "once"] = summary["answers"][name][i]
        states = {}
        for (mask, style), expected in tests.items():
            b = branch(mask, cut)
            solver = base[b]
            if style == "once":
                if b not in states:
                    states[b] = record(solver, q, solver.full)
                actual = alternative(controls, states[b], mask >> cut)
            else:
                solver.settings(
                    {
                        **cfg,
                        "guide": "none" if style == "symbolic" else cfg["guide"],
                        "budget": cfg["stress"],
                    }
                )
                actual = solver.solve(q, solver.full)
                solver.settings(cfg)
            if actual != Answer.read(expected):
                raise ValueError(
                    f"independent transition disagreement at {i} under {style}: {actual} vs {expected}"
                )
            counts[style] += 1
            log.append((i, key((mask, style)), actual.public()))
    return counts, key(log)


def physical(g, net, cfg, n, qs, old, peers, masks, cut):
    details = cfg["physical"]
    rng = Random(seed_of("unmasked", details["seed"], n))
    sample = rng.sample(range(len(qs)), min(len(qs), details["sample"]))
    arms = list(details["arms"])
    rng.shuffle(arms)
    start = {}
    engines = {}
    for name in arms:
        tic = perf_counter()
        engines[name] = Separate(g, net, cfg, old, peers, masks, cut, name)
        start[name] = perf_counter() - tic
    results = {k: [] for k in arms}
    timing = []
    for first in range(0, len(sample), details["block"]):
        stop()
        rng.shuffle(arms)
        batch = sample[first : first + details["block"]]
        for name in arms:
            engine = engines[name]
            t, c = perf_counter(), process_time()
            r = [engine.run(qs[i]) for i in batch]
            timing.append([first, name, perf_counter() - t, process_time() - c])
            results[name].extend(a.public() for a in r)
    return dict(answers=results, timing=timing, indices=sample, build=start)


def score(g, old, peers, qs, note, flags, ledger):
    book = old + peers
    db = rules(g, book)
    stats = defaultdict(Counter)
    proofs = {}
    count = 0
    for _, name, wall, cpu in note["timing"]:
        stats[name].update(wall=wall, cpu=cpu)
    for name, answers in note["answers"].items():
        for i, row in zip(note["indices"], answers, strict=True):
            if name in ledger["answers"]:
                saved = Answer.read(ledger["answers"][name][i])
                new = Answer.read(row)
                if saved != new:
                    raise ValueError(f"physical mismatch {name} {i}: {saved} vs {new}")
                count += 1
            q = qs[i]
            item = Answer.read(row)
            proper = flags[i][0] is None
            strict = False
            if item.path:
                replay(g, db, Derivation(q, item.path))
                d = flatten(g, book, q, item.path)
                replay(g, g.blueprints, d)
                proofs[d] = None
                strict = proper and all(-1 - k in d.path for k in range(len(q.premises)))
            stats[name].update(
                n=1,
                eligible=int(proper),
                strict=int(strict),
                solved=int(bool(item.path)),
                expanded=item.expanded,
                tested=item.tested,
            )
    return stats, [x.public() for x in proofs], count


def worker(job):
    a, n, plan = job
    cfg = plan["config"]
    t, c = perf_counter(), process_time()
    g = load_base(a.root, n)
    model = load(a.lock / "core")
    old, peers, masks, ids, cut = library(a.lock, n, cfg)
    if (
        key([masks, ids, cut]) != plan["mapping"][n]
        or g.info["sha"] != plan["origins"][n]
        or checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
    ):
        raise ValueError("experiment changed")
    qs = questions(a.source, n)[: plan["limit"]]
    data = physical(g, model, cfg, n, qs, old, peers, masks, cut)
    for folder in (a.observed, a.score):
        if require(folder, n)["base"] != g.info["sha"]:
            raise ValueError("theory mismatch")
    flags = read(a.score / n / "events.json.gz")["flags"]
    log = read(a.observed / n / "ledger.json.gz")
    stats, proofs, k = score(g, old, peers, qs, data, flags, log)
    checks, identity = interventions(g, model, cfg, qs, old, peers, masks, cut, log)
    folder = a.out / n
    write(folder / "physical.json.gz", data)
    write(folder / "proofs.json.gz", proofs)
    seal(
        folder,
        dict(
            system=n,
            base=g.info["sha"],
            plan=key(plan),
            summary=stats,
            comparisons=k,
            checks=checks,
            agreement=identity,
            proofs=len(proofs),
            seconds=perf_counter() - t,
            cpu=process_time() - c,
        ),
        ["physical.json.gz", "proofs.json.gz"],
    )
    return n, k, checks, len(proofs), round(perf_counter() - t, 1)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for name in ("source", "observed", "score"):
        p.add_argument(name, type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/future")
    a = p.parse_args()
    load_lock(a.lock)
    plan = read(a.score / "plan.json")
    if (
        not plan["config"].get("deferred")
        or plan["observed"] != checksum(a.observed / "complete.json")
        or plan["lock"] != checksum(a.lock / "lock.json")
        or plan["source"] != checksum(a.source / "complete.json")
    ):
        raise ValueError("different study")
    plan.update(score=checksum(a.score / "complete.json"))
    declare(a.out, plan)
    a.source = a.source / "public"
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        worker,
        jobs,
        [
            *bases(a),
            a.out,
            a.source,
            a.observed,
            a.score,
            a.lock,
            *predecessor_paths(a.lock, plan["config"]),
        ],
        a.workers,
    )
    finish(a.out, a.systems)
    total = defaultdict(Counter)
    comparisons = 0
    checks = Counter()
    for n in a.systems:
        result = require(a.out, n)
        checks.update(result["checks"])
        comparisons += result["comparisons"]
        for name, t in result["summary"].items():
            total[name].update(t)
    write(a.out / "totals.json", dict(overall=total, matched=comparisons, controls=checks))
    print("matched", comparisons, checks)
    for name, r in total.items():
        print(name, r["eligible"], r["strict"], round(r["cpu"], 2), round(r["wall"], 2))
