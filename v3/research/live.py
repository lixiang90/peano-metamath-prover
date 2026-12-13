"""Run the v2.1 best-first search with a learned or hand-written first induction choice."""

import argparse
import json
import random
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

import torch

from metamath_generator.model import Theorem
from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256
from pa_prover_v21.kernel import N
from pa_prover_v21.library import source_digest
from pa_prover_v21.search import SearchConfig, search
from pa_prover_v21.strategy import Action
from v3.tokenization.pa_symbols import PASymbolTokenizer

from .induction import SEED, SOURCE, VARIABLES, cases, write_json
from .ranking import SEEDS, encode_goal, hand_choices, load_pointer


class RootRanking:
    """Only permute the two ordinary INDUCT weights at the initial choice."""

    provenance = {}

    def __init__(self, goal, tokenizer, method, pointer=None):
        self.goal = goal
        self.tokenizer = tokenizer
        self.method = method
        self.pointer = pointer
        self.root_pick = None

    @torch.inference_mode()
    def distribution(self, observation, actions, temperature):
        weights = torch.reciprocal(torch.arange(1, len(actions) + 1, dtype=torch.float64))
        if not observation["history"]:
            active = [g for g in observation["goals"] if g["active"]]
            if len(active) == 1 and active[0]["goal"] == str(self.goal):
                choices = [Action("INDUCT", active[0]["id"], variable=v).text() for v in VARIABLES]
                if all(c in actions for c in choices):
                    if self.pointer is None:
                        preferred = hand_choices(self.goal)[self.method]
                    else:
                        scores = self.pointer(*encode_goal(self.goal, VARIABLES, self.tokenizer))
                        preferred = VARIABLES[scores.argmax().item()]
                    self.root_pick = preferred
                    indices = [actions.index(c) for c in choices]
                    best, requested = min(indices), indices[VARIABLES.index(preferred)]
                    if best != requested:
                        weights[[best, requested]] = weights[[requested, best]]
        return torch.log_softmax(weights.log() / temperature, 0), 1.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fit", type=Path, help="ranking output directory")
    parser.add_argument("out", type=Path, help="a new directory for live search records")
    parser.add_argument("--metamath", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=4.)
    args = parser.parse_args()
    if not args.metamath.is_file():
        parser.error("--metamath must name an installed verifier executable")
    torch.set_num_threads(1)
    db = parse(SOURCE)
    tokenizer = PASymbolTokenizer(db)
    first_seed = SEEDS[0]
    model_name = f"pointer_{first_seed}"
    checkpoint = args.fit / f"{model_name}.pt"
    proof_plan = json.loads((args.fit / "predictions.json").read_text(encoding="utf-8"))
    plan = [c for c in cases() if c.split == "test"]
    if proof_plan["source"] != source_digest(SOURCE) or proof_plan["cases"] != [c.record() for c in plan]:
        raise ValueError("formal source or test population changed")
    pointer = load_pointer(args.fit, first_seed, tokenizer)
    methods = ["heuristic", "recursive_operand", "last_variable", model_name]
    cfg = SearchConfig(seconds=args.seconds, seed=SEED)
    cfg.validate()
    random.Random(SEED).shuffle(plan)
    args.out.mkdir(parents=True, exist_ok=False)
    write_json(args.out / "manifest.json", {
        "cases": [c.record() for c in plan], "methods": methods, "config": asdict(cfg),
        "source": proof_plan["source"], "verifier_sha256": sha256(args.metamath),
        "checkpoint_sha256": sha256(checkpoint), "predictions_sha256": sha256(args.fit / "predictions.json"),
        "library": "empty", "vampire": None, "threads": torch.get_num_threads(),
    })
    by_method = {method: [] for method in methods}
    with (args.out / "observations.jsonl").open("w", encoding="utf-8") as stream:
        for i, case in enumerate(plan):
            offset = i % len(methods)
            target = Theorem("study_" + case.id, [], N("|-", case.goal), variable_types=dict.fromkeys(VARIABLES, "var"))
            for method in methods[offset:] + methods[:offset]:
                ranker = None if method == "heuristic" else RootRanking(
                    case.goal, tokenizer, method, pointer if method == model_name else None)
                directory = args.out / case.id / method
                started = perf_counter()
                outcome = search(db, SOURCE, target, directory, args.metamath, config=cfg,
                                 policy="heuristic" if ranker is None else "learned", model=ranker)
                wall = perf_counter() - started
                row = {k: outcome[k] for k in ("certified", "status", "seconds", "expansions", "classical_calls")}
                row.update(id=case.id, method=method, call_seconds=round(wall, 4))
                if ranker is not None and ranker.root_pick is not None:
                    row["root_pick"] = ranker.root_pick
                    if row["root_pick"] != proof_plan["choices"][method][case.id]:
                        raise ValueError("live choice differs from the frozen prediction")
                if outcome.get("verification"):
                    row["verification"] = outcome["verification"]["status"]
                if row["certified"]:
                    row["fragment_sha256"] = sha256(directory / "fragment.mm")
                    by_method[method].append(case.id)
                stream.write(json.dumps(row) + "\n")
                stream.flush()
            print(f"{i+1}/{len(plan)} {case.id}", {k: len(v) for k, v in by_method.items()}, flush=True)
    write_json(args.out / "summary.json", by_method)


if __name__ == "__main__":
    main()
