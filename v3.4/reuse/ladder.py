"""Test marginal reuse in a growing bank. Later generations spend only residual trials."""

from collections import Counter
from random import Random
from time import process_time, perf_counter
from evolution.ledger import seed_of, stop
from evolution.proof import Derivation, rules
from .interior import Live
from .physical import renumber
from .reserve import Reserve, record
from .tail import audit_path, bitset
from .transfer import expand_requests


def partitions(previous, book, picks, cfg):
    if previous["prior"] != book["prior"] or previous["installed"] != book["installed"]:
        raise ValueError("parents and offspring have different histories")
    old = [Derivation.read(x) for x in book["prior"]]
    live = [Derivation.read(x) for x in book["installed"]]
    earlier = [Derivation.read(x["derivation"]) for x in previous["bank"]]
    recent = [Derivation.read(x["derivation"]) for x in book["bank"]]
    first = len(live)
    cut = first + len(earlier)
    if first != cfg["installed_size"] or not earlier or not recent:
        raise ValueError("unexpected sizes")
    base = (1 << first) - 1
    result = {"prior": base}
    full = (1 << cut) - 1
    options = {
        mode: [i for i, x in enumerate(book["bank"]) if x["method"] == mode]
        for mode in ("context", "neighbor", "fusion")
    }
    options.update(all=range(len(recent)), forecast=picks["reuse"], measured=picks["count"])
    for name, variant in cfg["variants"].items():
        v = full if variant.get("installed") else base
        source = variant.get("shelf", variant.get("extra"))
        if source:
            v |= bitset(cut + i for i in options[source])
        result[name] = v
    if result.get("incumbent") != full:
        raise ValueError("missing prior generation")
    return old, live + earlier + recent, result, list(range(len(recent))), cut


def apply(step, state, mask):
    return (step.attempt(state, mask), state[1], state[2])


class Levels:
    def __init__(self, g, model, old, peers, cut, cfg, activate=()):
        # Stress tests may also promote the specific parents to *live* actions.
        self.cut = cut
        self.first = cfg["installed_size"]
        self.offset = len(g.blueprints) + len(old)
        self.g = g
        current = peers[: self.first] + list(activate)
        self.live = Live(g, model, old, current, cfg)
        self.start = Reserve(g, peers[self.first : cut], self.offset + len(current), cfg["cap"])
        self.next = Reserve(g, peers[cut:], self.offset + len(current) + cut - self.first, cfg["cap"])
        self.lower = (1 << self.first) - 1
        self.middle = (1 << cut) - 1
        self.upper = (1 << len(peers)) - 1
        self.limit = len(peers)
        self.library = old + peers + list(activate)
        self.db = rules(g, self.library)
        self.order = (
            list(range(self.first))
            + list(range(self.limit, self.limit + len(activate)))
            + list(range(self.first, self.limit))
        )
        self.extra = bool(activate)

    def settings(self, cfg):
        self.live.settings(cfg)

    def checked(self, q, path):
        return audit_path(self.g, self.db, self.library, q, path)

    def solve(self, q, mask):
        base = (mask & self.lower) | ((mask >> self.limit) << self.first)
        phase = record(self.live, q, base)
        before = (mask & self.middle) >> self.first
        after = (mask & self.upper) >> self.cut
        phase = apply(self.start, phase, before)
        ans = self.next.attempt(phase, after)
        return renumber(ans, self.offset, self.order) if self.extra else ans


def measure(g, qs, n, cfg, old, peers, masks, ids, cut, model):
    engine = Levels(g, model, old, peers, cut, cfg)
    answers = {k: [] for k in masks}
    counts = Counter()
    probes = {}
    times = []
    rng = Random(seed_of("successors", n, cfg["seed"]))
    arms = list(cfg["variants"])
    arms.remove("incumbent")
    for first in range(0, len(qs), cfg["block"]):
        stop()
        batch = qs[first : first + cfg["block"]]
        t, c = perf_counter(), process_time()
        raw = [record(engine.live, q, engine.lower) for q in batch]
        d, e = perf_counter() - t, process_time() - c
        times.append([first, "prior", d, e])
        answers["prior"].extend(x[0].public() for x in raw)
        t, c = perf_counter(), process_time()
        earlier = [apply(engine.start, x, engine.start.index.full) for x in raw]
        u, v = perf_counter() - t, process_time() - c
        times.append([first, "incumbent", d + u, e + v])
        answers["incumbent"].extend(x[0].public() for x in earlier)
        rng.shuffle(arms)
        for name in arms:
            style = cfg["variants"][name]
            current = masks[name] >> cut
            saved = style.get("installed") and not style.get("reverse")
            source = earlier if saved else raw
            t, c = perf_counter(), process_time()
            final = [apply(engine.next, x, current) for x in source]
            if style.get("reverse"):
                final = [apply(engine.start, x, engine.start.index.full) for x in final]
            times.append(
                [
                    first,
                    name,
                    perf_counter() - t + d + (u if saved else 0),
                    process_time() - c + e + (v if saved else 0),
                ]
            )
            for j, (ans, p, _) in enumerate(final):
                before = source[j][0]
                if (
                    (before.path and before != ans)
                    or before.expanded != ans.expanded
                    or not before.tested <= ans.tested <= p.budget.tests
                ):
                    raise ValueError("unprotected earlier proof or overspend")
                answers[name].append(ans.public())
        for j, q in enumerate(batch):
            i = first + j
            memo = {}

            def lookup(mask, method):
                if (mask, method) in memo:
                    return memo[mask, method]
                if mask & engine.middle != engine.middle:
                    raise ValueError("lost earlier generations")
                if method == "once":
                    ans = engine.next.attempt(earlier[j], mask >> cut)
                else:
                    if mask != engine.middle:
                        raise ValueError("unlicensed pressure")
                    engine.settings(
                        {
                            **cfg,
                            "budget": cfg["stress"],
                            "guide": "none" if method == "symbolic" else cfg["guide"],
                        }
                    )
                    ans = engine.solve(q, mask)
                    engine.settings(cfg)
                counts.update(restarts=1, deep=int(method != "once"), tests=ans.tested)
                memo[mask, method] = ans.public()
                return memo[mask, method]

            log, deep = expand_requests(cfg, masks, answers, i, engine.offset, lookup)
            if log:
                counts["cases"] += 1
                probes[str(i)] = [log, deep]
    return dict(answers=answers, interventions=probes, timing=times), counts
