"""Batched proof search from the public file. No access to a reference program."""

import argparse
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

from v3.bridges.search import setup
from v3.generic.study import save
from v3.reuse.assets import write, checksum
from v3.rounds.data import public_state
from .calculus import Problem, Library
from .certify import questions
from .data import PLAN
from .search import Frontier, STRATEGIES
from .filter import prepare, restore


class Neural:
    def __init__(self, root, weights, device):
        import torch
        from .model import Codec, load_policy

        torch.set_num_threads(2)
        torch.set_float32_matmul_precision("high")
        self.torch = torch
        self.device = torch.device(device)
        self.codec = Codec(root / "warm")
        self.net = load_policy(weights, self.codec, self.device)
        self.calls = self.tokens = 0
        self.blend = 0.0
        self.confidence = False
        self.coarse = self.extra = 0

    def prepare(self, batch, problems=None):
        torch = self.torch
        self.views = {}
        if self.blend:
            from .abstract import abstract

            if not 0 < self.blend <= 1 or problems is None:
                raise ValueError("invalid observation mix")
            batch = list(batch)
            for i, p in enumerate(problems):
                view = abstract(batch[i], p)
                if view == batch[i]:
                    continue
                self.coarse += 1
                if self.blend == 1:
                    batch[i] = view
                else:
                    self.views[i] = len(batch)
                    batch.append(view)
        inputs = [torch.tensor(self.codec.state(q), dtype=torch.int32) for q in batch]
        xx = torch.nn.utils.rnn.pad_sequence(inputs, batch_first=True).to(self.device)
        with torch.inference_mode():
            self.encoded = self.net.encode(xx)

    def predict(self, active):
        torch = self.torch
        with torch.inference_mode():
            self.calls += 1
            self.tokens += len(active)
            # Each original prefix still incurs one symbolic expansion.
            # Only model scoring can receive a second rendering of the input.
            size = len(active)
            extra = [i for i, (idx, _) in enumerate(active) if idx in self.views]
            if extra:
                self.extra += len(extra)
                active = active + [
                    (self.views[active[i][0]], active[i][1]) for i in extra
                ]
                indices = torch.tensor(extra, device=self.device)

            mix = self.blend

            def pool(data):
                if not extra:
                    return data
                raw, other = data[:size], data[size:]
                amount = mix
                if isinstance(amount, torch.Tensor) and raw.ndim == 2:
                    amount = amount[:, None]
                raw[indices] = torch.lerp(raw[indices], other, amount)
                return raw

            which, paths = zip(*active)
            ids = torch.tensor(which, device=self.device)
            prefixes = [[1, *(self.codec.ids[t] for t in path)] for path in paths]
            m = max(map(len, prefixes))
            pad = [p + [0] * (m - len(p)) for p in prefixes]
            x = torch.tensor(pad, device=self.device)
            last = torch.tensor([len(p) - 1 for p in prefixes], device=self.device)
            memory = tuple(t.index_select(0, ids) for t in self.encoded)
            where = torch.arange(len(paths), device=self.device), last
            if self.net.config.horizon:
                logits, remaining = self.net.decode(memory, x, with_remaining=True)
            else:
                logits = self.net.decode(memory, x)
            if extra and getattr(self, "confidence", False):
                # Compute separate weights at every prefix. The shape abstraction
                # contributes less if it makes the policy less certain.
                values = logits[where].float().log_softmax(-1)
                entropy = -(values.exp() * values).sum(-1)
                change = entropy[:size][indices] - entropy[size:]
                odds = self.blend / (1 - self.blend)
                mix = (
                    change * 2 + torch.tensor(odds, device=self.device).log()
                ).sigmoid()
            if self.net.config.horizon:
                self.estimates = (
                    pool(remaining[where].float()).clamp(0, 4.2).expm1().tolist()
                )
            else:
                self.estimates = [None] * size
            logits = pool(logits[where])
            probs = logits.log_softmax(-1)
            ordered = probs.argsort(dim=-1, descending=True, stable=True)
            order = ordered.tolist()
            values = probs.gather(1, ordered).tolist()
        actions = self.codec.actions
        return [
            zip(map(actions.__getitem__, idx), scores)
            for idx, scores in zip(order, values, strict=True)
        ]


def make_problems(root, items, major=False):
    libs = {}
    for name in ("pa", "k2"):
        _, parser, index = setup(root / "warm" / name, "expanded")
        libs[name] = (parser, Library(index, major))
    problems = []
    for q in items:
        parser, lib = libs[q["family"]]
        problems.append(Problem(lib, public_state(q["observation"], parser, q["id"])))
    return problems


def solve(items, problems, methods, caps, net, probes=None):
    states = [{k: Frontier(p, methods[k], caps[k]) for k in methods} for p in problems]
    if probes:
        for group, costs in zip(states, probes, strict=True):
            for f in group.values():
                f.checks = costs["checks"]
                f.instances = costs["instances"]
                if f.work > f.cap[1]:
                    raise ValueError("premise probes exceeded budget")
    if net:
        if getattr(net, "blend", 0):
            net.prepare(items, problems)
        else:
            net.prepare(items)
    while True:
        # Share logits only on identical prefixes of the same public theorem.
        active = {}
        for i, group in enumerate(states):
            for frontier in group.values():
                if frontier.live:
                    key = i, frontier.queue[0][-1].path
                    active.setdefault(key, []).append(frontier)
        if not active:
            break
        if net:
            ranked = net.predict(list(active))
            for fs, ranking, steps in zip(
                active.values(), ranked, net.estimates, strict=True
            ):
                if len(fs) > 1:
                    ranking = list(ranking)
                for frontier in fs:
                    frontier.expand(ranking, steps)
        else:
            for fs in active.values():
                for frontier in fs:
                    frontier.expand()
    return [
        {"id": q["id"], "results": {k: f.result() for k, f in group.items()}}
        for q, group in zip(items, states, strict=True)
    ]


def run(a):
    root = a.root
    items = questions(root, a.split)
    methods = {k: STRATEGIES[k] for k in a.methods}
    if any((c.kind == "neural") != bool(a.weights) for c in methods.values()):
        raise ValueError("use weights only for learned policies")
    cap = a.cap or PLAN["primary_budget"]
    caps = {k: cap for k in methods}
    out = root / "runs" / a.name
    model = Neural(root, a.weights, a.device) if a.weights else None
    if a.confidence and not 0 < a.blend < 1:
        raise ValueError("confidence weighting requires both views")
    if a.blend:
        if model is None or a.strip:
            raise ValueError("abstraction requires a model and unfiltered observations")
        model.blend = a.blend
        model.confidence = a.confidence
    started = perf_counter()
    problems = make_problems(root, items, bool(model and model.net.config.major))
    probes = None
    if a.strip:
        if not model:
            raise ValueError("filtering only applies to the neural observation")
        full, small, orders, probes = zip(
            *(prepare(q, p) for q, p in zip(items, problems, strict=True))
        )
        problems = make_problems(root, full, model.net.config.major)
        items = small
    if (out / "plan.json").exists():
        raise ValueError("do not overwrite a sealed prediction")
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(0, len(items), a.batch):
        rows.extend(
            solve(
                items[i : i + a.batch],
                problems[i : i + a.batch],
                methods,
                caps,
                model,
                probes[i : i + a.batch] if probes else None,
            )
        )
        print(
            a.name,
            len(rows),
            {k: sum(r["results"][k]["won"] for r in rows) for k in methods},
            round(perf_counter() - started, 2),
            flush=True,
        )
    if a.strip:
        for q, row, order in zip(items, rows, orders, strict=True):
            restore(row, order, len(order) - len(q["observation"]["premises"]))
    elapsed = perf_counter() - started
    write(out / "predictions.jsonl", rows)
    save(
        out / "plan.json",
        {
            "split": a.split,
            "caps": caps,
            "strategies": {k: asdict(c) for k, c in methods.items()},
            "weights": checksum(a.weights) if a.weights else None,
            "strip": a.strip,
            "blend": a.blend,
            "confidence": a.confidence,
            "coarse": model.coarse if model else 0,
            "extra": model.extra if model else 0,
            "batch": a.batch,
            "seconds": elapsed,
            "calls": model.calls if model else 0,
            "prefixes": model.tokens if model else 0,
            "public": checksum(root / "data" / (a.split + ".public.jsonl")),
            "predictions": checksum(out / "predictions.jsonl"),
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("name")
    p.add_argument("--weights", type=Path)
    p.add_argument("--strip", action="store_true")
    p.add_argument(
        "--blend",
        type=float,
        default=0,
        help="mix in logits of a coarser view of the same question",
    )
    p.add_argument("--device", default="cuda")
    p.add_argument("--batch", type=int, default=192)
    p.add_argument("--cap", nargs=2, type=int)
    p.add_argument("--methods", nargs="+", choices=list(STRATEGIES), default=["policy"])
    p.add_argument("--confidence", action="store_true")
    run(p.parse_args())
