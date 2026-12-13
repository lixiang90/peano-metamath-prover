"""Fit a small variable pointer, then freeze all choices before evaluating the held-out families."""

import argparse
import json
import math
from pathlib import Path
from time import perf_counter

import torch
from torch import nn

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256
from pa_prover_v21.library import source_digest
from v3.tokenization.pa_symbols import PASymbolTokenizer

from .induction import SEED, SOURCE, VARIABLES, cases, stress_cases, write_json


SEEDS = (11, 23, 47)
EPOCHS = 60
WIDTH = 32


def encode_goal(goal, names, tokenizer):
    """Use the existing formal token IDs. Only the pointers carry the variable identities."""
    ids, occurrences = [], {name: [] for name in names}
    for node in goal.walk():
        if node.op in occurrences:
            occurrences[node.op].append(len(ids))
            ids.append(tokenizer.ids["var"])
        else:
            ids.append(tokenizer.ids[node.op])
    if not all(occurrences.values()):
        raise ValueError("every candidate variable must occur in the goal")
    return torch.tensor(ids), [occurrences[name] for name in names]


class VariablePointer(nn.Module):
    def __init__(self, vocabulary):
        super().__init__()
        self.embedding = nn.Embedding(vocabulary, WIDTH)
        self.encoder = nn.TransformerEncoderLayer(WIDTH, 4, 2 * WIDTH, dropout=0.,
                                                  batch_first=True, activation="gelu")
        self.score = nn.Linear(WIDTH, 1, bias=False)
        self.register_buffer("frequency", torch.exp(-math.log(10000.) * torch.arange(0, WIDTH, 2) / WIDTH))

    def forward(self, ids, occurrences):
        phase = torch.arange(len(ids), device=ids.device)[:, None] * self.frequency
        position = torch.stack((phase.sin(), phase.cos()), dim=-1).flatten(1)
        hidden = self.encoder((self.embedding(ids) + position).unsqueeze(0))
        scores = self.score(hidden)[0, :, 0]
        return torch.stack([scores[places].mean() for places in occurrences])


def hand_choices(goal):
    names = [n.op for n in goal.walk() if n.op in VARIABLES]
    counts = {name: 0 for name in VARIABLES}
    for node in goal.walk():
        if node.op in {"+", "*"} and node.args[1].op in counts:
            counts[node.args[1].op] += 1
    return {"enumeration": VARIABLES[0], "last_variable": names[-1],
            "recursive_operand": max(VARIABLES, key=counts.get)}


def load_training(directory, plan, tokenizer):
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    expected = [case.record() for case in plan]
    if manifest["cases"] != expected or manifest["source"] != source_digest(SOURCE):
        raise ValueError("training manifest disagrees with the study plan or the formal source")
    rows = [json.loads(line) for line in (directory / "observations.jsonl").read_text(encoding="utf-8").splitlines()]
    if len(rows) != len(plan):
        raise ValueError("missing training observations")
    samples = []
    for case, row in zip(plan, rows):
        if any(row.get(k) != value for k, value in case.record().items()):
            raise ValueError(f"training observation disagrees with case {case.id}")
        branches = row["branches"]
        if row["root"]["status"] != "open" or set(branches) != set(VARIABLES):
            continue
        if any(b["status"] not in {"open", "certified"} for b in branches.values()):
            continue
        positive = [i for i, name in enumerate(VARIABLES) if branches[name]["status"] == "certified"]
        if not 0 < len(positive) < len(VARIABLES):
            continue
        for i in positive:
            name = VARIABLES[i]
            fragment = directory / case.id / name / "fragment.mm"
            if branches[name]["verification"] != "passed" or sha256(fragment) != branches[name]["fragment_sha256"]:
                raise ValueError(f"training evidence changed for {case.id}/{name}")
        samples.append((encode_goal(case.goal, VARIABLES, tokenizer), positive))
    if not samples:
        raise ValueError("no training root has a verified choice and a distinguishing alternative")
    return manifest, samples


def fit(vocabulary, samples, seed):
    torch.manual_seed(seed)
    model = VariablePointer(vocabulary)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.003)
    for _ in range(EPOCHS):
        losses = []
        for inputs, positive in samples:
            logits = model(*inputs)
            losses.append(torch.logsumexp(logits, 0) - torch.logsumexp(logits[positive], 0))
        optimizer.zero_grad()
        torch.stack(losses).mean().backward()
        optimizer.step()
    return model.eval()


def load_pointer(directory, seed, tokenizer):
    stored = torch.load(directory / f"pointer_{seed}.pt", map_location="cpu", weights_only=True)
    if stored["seed"] != seed or stored["tokenizer_sha256"] != tokenizer.fingerprint():
        raise ValueError("incompatible pointer checkpoint")
    model = VariablePointer(len(tokenizer))
    model.load_state_dict(stored["state"])
    return model.eval()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="training run, or the original fitted models with --stress")
    parser.add_argument("out", type=Path, help="a new directory for weights and the frozen test choices")
    parser.add_argument("--stress", action="store_true", help="reuse frozen weights on the paired rewrites")
    args = parser.parse_args()
    torch.set_num_threads(1)
    train = [c for c in cases() if c.split == "train"]
    test = stress_cases() if args.stress else [c for c in cases() if c.split == "test"]
    tokenizer = PASymbolTokenizer(parse(SOURCE))
    if args.stress:
        manifest = json.loads((args.input / "predictions.json").read_text(encoding="utf-8"))
        if manifest["source"] != source_digest(SOURCE):
            raise ValueError("formal environment differs from the frozen study")
        details = {"parent_predictions_sha256": sha256(args.input / "predictions.json"),
                   "checkpoint_sha256": {s: sha256(args.input / f"pointer_{s}.pt") for s in SEEDS}}
    else:
        manifest, samples = load_training(args.input, train, tokenizer)
        details = {"training_observations_sha256": sha256(args.input / "observations.jsonl"),
                   "training_decisions": len(samples), "epochs": EPOCHS, "training_top_one": {}}
    args.out.mkdir(parents=True, exist_ok=False)
    choices = {}
    for case in test:
        for method, choice in hand_choices(case.goal).items():
            choices.setdefault(method, {})[case.id] = choice
    inputs = [encode_goal(c.goal, VARIABLES, tokenizer) for c in test]
    prediction_times = {}
    for seed in SEEDS:
        name = f"pointer_{seed}"
        if args.stress:
            model = load_pointer(args.input, seed, tokenizer)
        else:
            model = fit(len(tokenizer), samples, seed)
            with torch.inference_mode():
                details["training_top_one"][name] = sum(model(*x).argmax().item() in good for x, good in samples)
            torch.save({"state": model.state_dict(), "tokenizer_sha256": tokenizer.fingerprint(),
                        "seed": seed, "width": WIDTH}, args.out / f"{name}.pt")
        with torch.inference_mode():
            start = perf_counter()
            choices[name] = {c.id: VARIABLES[model(*x).argmax().item()] for c, x in zip(test, inputs)}
            prediction_times[name] = round(perf_counter() - start, 6)
    prediction = {"seed": SEED, "cases": [c.record() for c in test], "choices": choices,
                  "source": manifest["source"], "verification_executable": manifest["verification_executable"],
                  "config": manifest["config"], **details,
                  "trainable_parameters": sum(p.numel() for p in model.parameters()),
                  "tokenizer_sha256": tokenizer.fingerprint(),
                  "torch_version": str(torch.__version__), "test_forward_seconds": prediction_times}
    write_json(args.out / "predictions.json", prediction)
    print("Frozen choices for", len(test), "problems.", details)


if __name__ == "__main__":
    main()
