"""Compare greedy, learned best-first and hybrid guidance on identical rewrite graphs."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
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
from .terms import moves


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
    work = [{k: Frontier(q, METHODS[k], budget) for k in methods} for q in batch]
    while True:
        active = {}
        for i, group in enumerate(work):
            for f in group.values():
                if f.live:
                    active.setdefault((i, f.queue[0][-1]), []).append(f)
        if not active:
            break
        keys = list(active)
        for start in range(0, len(active), max_batch):
            chunk = keys[start : start + max_batch]
            queries = [(batch[i], t) for i, t in chunk]
            options = [list(moves(t, limit)) for _, t in chunk]
            scores, values = model.evaluate(queries, options)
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
