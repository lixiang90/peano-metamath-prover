"""Pick either constructive regrouping or the learned move policy before search."""

import argparse
from collections import Counter
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .features import FEATURES
from .generate import load, question
from .hand import prefer_regroup
from .network import load_policy
from .predict import Inference, METHODS, solve
from .regroup import solve as construct
from .route_data import observe, BUDGETS
from .router import restore

THRESHOLDS = {
    "certain": 0.999,
    "high": 0.99,
    "likely": 0.95,
    "normal": 0.8,
    "even": 0.5,
    "layout": None,
}


@torch.inference_mode()
def scores(questions, model, device, budget):
    examples = [observe(q) for q in questions]
    n = max(len(x) // FEATURES for x, _ in examples)
    x = np.zeros((len(examples), n, FEATURES), dtype=np.uint8)
    for i, (s, _) in enumerate(examples):
        x[i, : len(s) // FEATURES] = np.frombuffer(s, np.uint8).reshape(-1, FEATURES)
    src = torch.from_numpy(x).to(device)
    sizes = torch.tensor([s for _, s in examples], device=device)
    out = model(src, sizes).float().softmax(-1)
    return out[:, : BUDGETS.index(budget) + 1].sum(1).tolist()


def choose(questions, thresholds, budget, router, model, policy):
    # Finalize routing first. Both engines see the same caps. Shared results
    # across threshold ablations never influence the decision.
    ps = scores(questions, router, model.device, budget)
    decisions = [
        {
            k: prefer_regroup(q, budget) if cut is None else prob >= cut
            for k, cut in thresholds.items()
        }
        for q, prob in zip(questions, ps, strict=True)
    ]
    ac = {
        i: construct(q, budget, 95)
        for i, q in enumerate(questions)
        if any(decisions[i].values())
    }
    indices = [i for i, d in enumerate(decisions) if not all(d.values())]
    answers = (
        solve([questions[i] for i in indices], [policy], budget, model)
        if indices
        else []
    )
    policies = {i: r["results"][policy] for i, r in zip(indices, answers, strict=True)}
    return [
        {
            "id": q.key(),
            "probability": float(ps[i]),
            "results": {
                k: {
                    **(ac[i] if decision else policies[i]),
                    "branch": "regroup" if decision else policy,
                }
                for k, decision in decisions[i].items()
            },
        }
        for i, q in enumerate(questions)
    ]


def run(a):
    torch.set_num_threads(2)
    device = torch.device(a.device)
    model = Inference(load_policy(a.weights, device), device)
    selector = restore(a.router, device)
    thresholds = {k: THRESHOLDS[k] for k in a.methods}
    data = a.root / "data"
    rows = load(data, a.split, visible=True)
    out = a.root / "runs" / a.name
    out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    choices, hits = Counter(), Counter()
    results = []
    for i in range(0, len(rows), a.batch):
        questions = [question(q) for q in rows[i : i + a.batch]]
        batch = choose(questions, thresholds, a.budget, selector, model, a.policy)
        for item in batch:
            for method, r in item["results"].items():
                choices[method] += r["branch"] == "regroup"
                hits[method] += r["path"] is not None
        results.extend(batch)
        print(len(results), dict(hits), dict(choices), flush=True)
    write(out / "predictions.jsonl", results)
    save(
        out / "plan.json",
        {
            "split": a.split,
            "methods": a.methods,
            "budget": a.budget,
            "limit": 95,
            "thresholds": thresholds,
            "policy": a.policy,
            "regroup": choices,
            "router": checksum(a.router),
            "weights": checksum(a.weights),
            "batch": a.batch,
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
        "--methods", nargs="+", choices=list(THRESHOLDS), default=list(THRESHOLDS)
    )
    p.add_argument("--budget", type=int, choices=BUDGETS, default=32)
    p.add_argument("--policy", choices=list(METHODS), default="first")
    p.add_argument("--batch", type=int, default=256)
    p.add_argument("--device", default="cuda")
    p.add_argument("--weights", type=Path, required=True)
    p.add_argument("--router", type=Path, required=True)
    run(p.parse_args())
