"""Bundle a move network and a witness-cost estimator into one fixed policy."""

import argparse
from collections import Counter
from pathlib import Path
from time import perf_counter

import torch

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from .generate import load, question
from .network import load_policy
from .predict import Inference, solve
from .rank import choose, restore
from .witnesses import plan_first


def bundle(root, name, base, ranker):
    models = root / "models"

    def load_one(path):
        model, epoch = path.split("/")
        file = models / model / (epoch + ".pt")
        value = checksum(file)
        if value != read(file.parent / "results.json")["weights"][epoch]:
            raise ValueError("unregistered checkpoint")
        return torch.load(file, map_location="cpu", weights_only=True), value

    state, m = load_one(base)
    planner, c = load_one(ranker)
    if "planner" in state:
        raise ValueError("expected an ordinary policy")
    state["planner"] = planner
    path = models / name
    path.mkdir(parents=True, exist_ok=False)
    torch.save(state, path / "last.pt")
    info = dict(
        base=base,
        move_sha256=m,
        ranker=ranker,
        rank_sha256=c,
        weights=dict(last=checksum(path / "last.pt")),
    )
    save(path / "results.json", info)
    print(info)


def select(batch, budget, ranker, model, device):
    """Single choice per goal. No retry is allowed even if that choice fails."""
    neural, construct = [], []
    for i, q in enumerate(batch):
        (construct if plan_first(q, budget) else neural).append(i)
    answers = [None] * len(batch)
    if construct:
        outputs = choose([batch[i] for i in construct], ranker, budget, device)
        for i, ans in zip(construct, outputs, strict=True):
            answers[i] = ans
    if neural:
        outputs = solve([batch[i] for i in neural], ["parts"], budget, model)
        for i, row in zip(neural, outputs, strict=True):
            answers[i] = dict(row["results"]["parts"], branch="parts")
    return [
        dict(id=q.key(), results={"planned": r})
        for q, r in zip(batch, answers, strict=True)
    ]


def run(a):
    if a.methods != ["planned"]:
        raise ValueError("one planned policy expected")
    torch.set_num_threads(2)
    device = torch.device(a.device)
    model = Inference(load_policy(a.weights, device), device)
    planner = restore(
        torch.load(a.weights, map_location="cpu", weights_only=True)["planner"], device
    )
    data = a.root / "data"
    items = load(data, a.split, visible=True)
    out = a.root / "runs" / a.name
    out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    rows, branches, hits = [], Counter(), 0
    for j in range(0, len(items), a.batch):
        qs = list(map(question, items[j : j + a.batch]))
        batch = select(qs, a.budget, planner, model, device)
        for row in batch:
            r = row["results"]["planned"]
            branches[r["branch"]] += 1
            hits += r["path"] is not None
        rows.extend(batch)
        print(len(rows), hits, branches, round(perf_counter() - start, 2), flush=True)
    write(out / "predictions.jsonl", rows)
    save(
        out / "plan.json",
        dict(
            split=a.split,
            methods=a.methods,
            budget=a.budget,
            limit=95,
            branches=branches,
            batch=a.batch,
            weights=checksum(a.weights),
            seconds=perf_counter() - start,
            calls=model.calls,
            nodes=model.nodes,
            public=checksum(data / (a.split + ".public.jsonl")),
            predictions=checksum(out / "predictions.jsonl"),
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("name")
    p.add_argument("--methods", nargs="+", default=["planned"])
    p.add_argument("--budget", type=int, default=128)
    p.add_argument("--batch", type=int, default=128)
    p.add_argument("--device", default="cuda")
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument("--weights", type=Path)
    action.add_argument("--combine", nargs=2, metavar=("BASE", "PLANNER"))
    a = p.parse_args()
    if a.combine:
        if a.split != "bundle":
            p.error("use bundle in place of a split to combine checkpoints")
        bundle(a.root, a.name, *a.combine)
    else:
        run(a)
