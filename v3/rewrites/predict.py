"""Compare greedy, learned best-first and hybrid guidance on identical rewrite graphs."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass, replace
from heapq import heappop, heappush
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .algebra import target
from .features import encode, FEATURES
from .generate import load, question
from .hand import distance
from .network import load_policy
from .subgoal import focus
from .terms import Question, inverse, moves


@dataclass(frozen=True)
class Strategy:
    width: int = 24
    length: float = 0.72
    value: float = 0.0
    align: float = 0.0
    match: float = 0.0
    policy: float = 1.0
    path: float = 0.0
    cost: float = 0.0
    relative: float = 0.0
    reverse_every: int = 0
    interaction: str = ""
    scope: str = ""


METHODS = {
    "greedy": Strategy(width=1),
    "neural": Strategy(),
    "deeper": Strategy(length=1.0, value=0.6),
    "hybrid": Strategy(align=1, policy=0.65, cost=0.10, path=0.18),
    "joint": Strategy(align=0.6, match=0.15, policy=1, cost=0.06, path=0.3),
    "strong": Strategy(align=1, policy=0.22, cost=0.15, path=0.03),
    "first": Strategy(length=0.0, relative=1.0),
    "relax": Strategy(length=0.58, relative=0.92, value=0.21),
    "near": Strategy(
        length=0.5, relative=0.9, value=0.36, match=0.09, policy=0.5, path=0.55
    ),
    "blend": Strategy(
        length=0.49,
        relative=0.85,
        align=0.43,
        match=0.07,
        value=0.23,
        policy=0.68,
        cost=0.036,
        path=0.4,
    ),
    "guide": Strategy(
        length=0.68, align=0.28, match=0.05, value=0.40, policy=1, cost=0.04, path=0.15
    ),
}

for _name, _strategy, _period in (
    ("meet", "first", 2),
    ("bridge", "joint", 2),
    ("cross", "guide", 2),
    ("third", "first", 3),
    ("meetDeep", "deeper", 2),
):
    METHODS[_name] = replace(METHODS[_strategy], reverse_every=_period)

for _key in ("chase", "balance", "larger", "orient", "shrink"):
    METHODS[_key] = replace(METHODS["first"], reverse_every=2, interaction=_key)

METHODS["witness"] = replace(METHODS["balance"], scope="witness")
METHODS["parts"] = replace(METHODS["balance"], scope="all")


class Frontier:
    def __init__(self, q, strategy, budget):
        self.q = q
        self.s = strategy
        self.goal = target(q) if strategy.align else None
        self.budget = budget
        self.queue = [(0, 0, 0.0, (), q.start)]
        self.seen = {q.start}
        self.serial = self.expanded = self.edges = 0
        self.path = None

    @property
    def live(self):
        return self.path is None and self.expanded < self.budget and bool(self.queue)

    def query(self):
        return self.q, self.queue[0][-1]

    def expand(self, options, logp, remaining):
        if not self.live:
            raise ValueError("finished search")
        _, _, previous, path, _ = heappop(self.queue)
        self.expanded += 1
        config = self.s
        ranked = []
        best = 0.0
        if config.relative:
            best = max(
                (
                    float(logp[i])
                    for i, (_, t) in enumerate(options)
                    if t not in self.seen
                ),
                default=0.0,
            )
        for i, (code, term) in enumerate(options):
            self.edges += 1
            if term in self.seen:
                continue
            if self.q.done(term):
                self.path = [*path, code]
                return
            if self.expanded >= self.budget:
                continue
            score = config.relative * best - float(logp[i])
            total = previous + score
            depth = len(path) + 1
            if config.align or config.match:
                h = (
                    config.align * distance(self.q, term, "align", self.goal)
                    if config.align
                    else 0.0
                )
                if config.match:
                    h += config.match * distance(self.q, term, "match")
                rank = (
                    h
                    + config.policy * score
                    + config.path * total / depth**config.length
                    + config.cost * depth
                    + config.value * remaining
                )
            else:
                rank = total / depth**config.length + config.value * remaining
            ranked.append((rank, code, total, term))
        ranked.sort()
        for rank, code, total, t in ranked[: config.width]:
            if t not in self.seen:
                self.seen.add(t)
                self.serial += 1
                heappush(self.queue, (rank, self.serial, total, path + (code,), t))

    def result(self):
        if self.live:
            raise ValueError("unclosed graph")
        return {"path": self.path, "expanded": self.expanded, "edges": self.edges}


class Meeting:
    """Grow two learned searches with a shared *total* expansion allowance.

    The right-hand goal is derived from the public polynomial. For existential
    tasks, the forward search may still end at a different valid witness.
    """

    def __init__(self, q, config, budget, end):
        self.sides = (
            Frontier(q, config, budget),
            Frontier(Question("equal", end, q.start), config, budget),
        )
        self.routes = [{q.start: ()}, {end: ()}]
        self.period = config.reverse_every
        self.interaction = config.interaction
        self.budget = budget
        self.path = None

    @property
    def expanded(self):
        return sum(f.expanded for f in self.sides)

    @property
    def live(self):
        return (
            self.path is None
            and self.expanded < self.budget
            and any(f.live for f in self.sides)
        )

    def direction(self):
        i = int((self.expanded + 1) % self.period == 0)
        if self.interaction == "orient":
            i = int(len(self.sides[0].q.target) > len(self.sides[0].q.start))
        elif self.interaction in ("balance", "larger", "shrink") and all(
            f.live for f in self.sides
        ):
            lhs, rhs = (len(f.query()[1]) for f in self.sides)
            if abs(lhs - rhs) > (0 if self.interaction == "larger" else 6):
                i = int(lhs < rhs)
        return i if self.sides[i].live else 1 - i

    def query(self):
        i = self.direction()
        q, t = self.sides[i].query()
        # Expose only the currently preferred *public* expression on the
        # other side. No other side's path or reference proof is available.
        if (
            self.interaction in ("chase", "balance", "larger")
            and self.sides[1 - i].live
        ):
            q = Question("equal", t, self.sides[1 - i].query()[1])
        return q, t

    def expand(self, options, logp, remaining):
        if not self.live:
            raise ValueError("finished search")
        i = self.direction()
        current = self.sides[i]
        path = current.queue[0][-2]
        # Keep paths to all generated neighbors, including ones discarded
        # from the ranking. Check connections before pruning either queue.
        for j, (action, term) in enumerate(options, 1):
            route = self.routes[i].setdefault(term, path + (action,))
            if term in self.routes[1 - i]:
                left, right = (d[term] for d in self.routes)
                self.path = [*left, *map(inverse, reversed(right))]
            elif i == 0 and current.q.done(term):
                self.path = list(route)
            if self.path is not None:
                current.expanded += 1
                current.edges += j
                return
        current.expand(options, logp, remaining)
        if current.path is not None:
            raise ValueError("missed a terminal path")

    def result(self):
        if self.live or self.expanded > self.budget:
            raise ValueError("unfinished or over budget")
        left, right = self.sides
        return {
            "path": self.path,
            "expanded": self.expanded,
            "reverse": right.expanded,
            "edges": left.edges + right.edges,
        }


def frontier(q, config, budget, limit):
    if config.interaction and q.kind != "equal":
        return Frontier(q, config, budget)
    if config.reverse_every:
        end = target(q)
        if len(end) <= limit:
            return Meeting(q, config, budget, end)
    return Frontier(q, config, budget)


class Inference:
    def __init__(self, net, device):
        self.net = net.eval()
        self.device = device
        self.nodes = self.calls = 0

    @torch.inference_mode()
    def evaluate(self, queries, options):
        # All strategies query the exact same network for the same public state.
        self.calls += 1
        self.nodes += len(queries)
        raw = [encode(q, t) for q, t in queries]
        size = max(map(len, raw)) // FEATURES
        b = len(queries)
        x = np.zeros((b, size, FEATURES), dtype=np.uint8)
        take = np.zeros((b, max(1, max(map(len, options)))), dtype=np.int64)
        for i, (features, choices) in enumerate(zip(raw, options, strict=True)):
            x[i, : len(features) // FEATURES] = np.frombuffer(
                features, np.uint8
            ).reshape(-1, FEATURES)
            take[i, : len(choices)] = [k for k, _ in choices]
        logits, values = self.net(torch.from_numpy(x).to(self.device))
        logp = (
            logits.float()
            .log_softmax(1)
            .gather(1, torch.from_numpy(take).to(self.device))
        )
        return logp.cpu().numpy(), values.float().cpu().tolist()


def solve(batch, methods, budget, model, limit=95, max_batch=512):
    work = [{k: frontier(q, METHODS[k], budget, limit) for k in methods} for q in batch]
    while True:
        active = {}
        for group in work:
            for name, f in group.items():
                if f.live:
                    q, t = f.query()
                    region = focus(q, t, METHODS[name].scope)
                    active.setdefault((q, t, region), []).append(f)
        if not active:
            break
        keys = list(active)
        for start in range(0, len(active), max_batch):
            chunk = keys[start : start + max_batch]
            queries, options, local = [], [], []
            for q, t, region in chunk:
                available = list(moves(t, limit))
                if region:
                    sub, offset = region
                    # Keep the original size limit and absolute action codes.
                    # A full closing move, if available, is still tried first.
                    choices = [
                        (code, z)
                        for code, z in available
                        if offset <= code // 10 < offset + len(sub.start)
                    ]
                    if choices and not any(q.done(z) for _, z in available):
                        # The closing test scanned excluded neighbors as well.
                        for search in active[(q, t, region)]:
                            side = (
                                search.sides[search.direction()]
                                if isinstance(search, Meeting)
                                else search
                            )
                            side.edges += len(available) - len(choices)
                        queries.append((sub, sub.start))
                        local.append([(code - 10 * offset, z) for code, z in choices])
                        options.append(choices)
                        continue
                queries.append((q, t))
                local.append(available)
                options.append(available)
            scores, values = model.evaluate(queries, local)
            for key, neighbors, logp, v in zip(
                chunk, options, scores, values, strict=True
            ):
                for search in active[key]:
                    search.expand(neighbors, logp, v)
    return [
        {"id": q.key(), "results": {k: f.result() for k, f in group.items()}}
        for q, group in zip(batch, work, strict=True)
    ]


def run(a):
    torch.set_num_threads(2)
    device = torch.device(a.device)
    model = Inference(load_policy(a.weights, device), device)
    data = a.root / "data"
    rows = load(data, a.split, visible=True)
    out = a.root / "runs" / a.name
    out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    hits, answers = Counter(), []
    for j in range(0, len(rows), a.batch):
        qs = list(map(question, rows[j : j + a.batch]))
        result = solve(qs, a.methods, a.budget, model)
        for row in result:
            hits.update(k for k, v in row["results"].items() if v["path"] is not None)
        answers.extend(result)
        print(len(answers), dict(hits), round(perf_counter() - start, 2), flush=True)
    write(out / "predictions.jsonl", answers)
    save(
        out / "plan.json",
        {
            "split": a.split,
            "methods": a.methods,
            "budget": a.budget,
            "limit": 95,
            "strategies": {k: asdict(METHODS[k]) for k in a.methods},
            "batch": a.batch,
            "weights": checksum(a.weights),
            "seconds": perf_counter() - start,
            "calls": model.calls,
            "nodes": model.nodes,
            "public": checksum(data / (a.split + ".public.jsonl")),
            "predictions": checksum(out / "predictions.jsonl"),
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("name")
    p.add_argument(
        "--methods",
        choices=list(METHODS),
        nargs="+",
        default=["greedy", "neural", "hybrid"],
    )
    p.add_argument("--budget", type=int, default=32)
    p.add_argument("--batch", type=int, default=256)
    p.add_argument("--weights", type=Path, required=True)
    p.add_argument("--device", default="cuda")
    run(p.parse_args())
