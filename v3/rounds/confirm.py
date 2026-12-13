"""Independent replication with frozen policies and two additional training seeds."""

import argparse
from pathlib import Path
from random import Random

import torch
from metamath_generator.parser import MetamathParser
from v3.generic.study import save
from v3.generic.transfer import bank, read
from v3.pipeline.dataset import auxiliary_key
from v3.pipeline.freeze import history, pick, statement
from v3.pipeline.measure import teacher
from v3.reuse.assets import NAME, checksum, records, write
from .data import examples, public_state
from .evaluate import predict, register_extension, score
from .fit import fit
from .formula import extra
from .model import Codec, Decisions, SEED

SEEDS = (7001, 7013, 7019, 7027, 7039, 7043, 7057, 7069)
REPEATS = (6139, 6143)


def cohort(root, dest):
    manifest = read(root / "frozen" / "manifest.json")
    plan = manifest["plan"]
    seen = history(plan)
    seen.update(r["id"] for role in plan["splits"] for r in records(root / "frozen" / f"{role}.jsonl"))
    training = examples(root)[0]
    for row in training + list(extra(root, training)):
        seen.add(row["metadata"]["id"])
        formula = row["target"].get("formula", row.get("proposal"))
        if formula:
            seen.add(auxiliary_key(row["observation"], formula))
    seen.update(r["problem"] for r in read(root / "promote" / "results.json")["credit"].values())
    private = []
    for seed in SEEDS:
        pools = []
        for mode in plan["modes"]:
            folder = root / "fresh" / NAME / mode / str(seed)
            run = read(folder / "run.json")
            if (
                run["source_hash"] != manifest["source"]
                or run["steps"] != plan["attempts_per_batch"]
                or run["seed"] != seed
                or run["mode"] != mode
            ):
                raise ValueError("incompatible replication cohort")
            pool = [
                {
                    "id": r["problem"],
                    "observation": statement(rule)[0],
                    "seed": seed,
                    "mode": mode,
                    "shape": r["shape"],
                    "depth": r["depth"],
                    "label": rule.label,
                }
                for r, rule in bank(folder)
                if r["direct"] == "excluded" and r["depth"] >= plan["min_depth"]
            ]
            Random(f"{plan['seed']}/{mode}/{seed}").shuffle(pool)
            pools.append(pool)
        private.extend(pick(pools, seen, 64, None))
    write(dest / "private.jsonl", private)
    write(
        dest / "questions.jsonl",
        ({"id": r["id"], "observation": r["observation"], "source": str(r["seed"])} for r in private),
    )
    return [(r["source"], r) for r in records(dest / "questions.jsonl")]


@torch.inference_mode()
def policies(root, dest, models, questions, device):
    codec = Codec()
    data, arms = teacher()
    parser = MetamathParser()
    parser.database = data.db
    extension = register_extension(root, data, parser)
    save(dest / "libraries.json", extension)
    plans = []
    for seed, path in models.items():
        config = read(path / "train.json")
        if (
            checksum(path / "decisions.pt") != config["weights"]
            or config["seed"] != seed
            or codec.tok.fingerprint() != config["tokenizer"]
        ):
            raise ValueError("incompatible checkpoint")
        model = Decisions(len(codec.tok))
        model.load_state_dict(torch.load(path / "decisions.pt", map_location="cpu", weights_only=True))
        model.to(device).eval()
        output = predict(root, questions, model, codec, parser, arms["full"], device, extension=extension)
        if seed == SEED:
            plans = output
            for (_, row), p in zip(questions, plans, strict=True):
                opts = p["options"]
                for k in ("uniform1", "empty", "retrieved1", "frequent1", "grown_retrieved4"):
                    del opts[k]
                target = public_state(row["observation"], parser, row["id"])
                # Use an implication consequent only, never a generic subformula.
                consequents = {
                    str(h.expr.args[0].args[1]) for h in target.hypotheses if h.expr.args[0].op == "implies"
                }
                opts["consequent"] = opts["visible"] if opts["visible"] in consequents else "all"
        else:
            for p, t in zip(plans, output, strict=True):
                if p["id"] != t["id"] or p["options"]["visible"] != t["options"]["visible"]:
                    raise ValueError("changed public inputs")
                p["options"]["gate_" + str(seed)] = t["options"]["gate"]
    write(dest / "predictions.jsonl", plans)
    return plans, data, arms, parser


def confirm(root, dest, verifier, device):
    dest.mkdir(parents=True, exist_ok=False)
    questions = cohort(root, dest)
    models = {SEED: root / "fit"}
    for seed in REPEATS:
        models[seed] = dest / str(seed)
        fit(root, models[seed], device, seed)
    save(
        dest / "protocol.json",
        {
            "seeds": SEEDS,
            "per_seed": 64,
            "questions": checksum(dest / "questions.jsonl"),
            "primary": "gate",
            "baseline": "head",
            "controls": ["full", "visible", "consequent"],
            "training": {k: checksum(v / "decisions.pt") for k, v in models.items()},
            "work": 16000,
            "expansions": 24,
            "metric": "paired certified wins",
        },
    )
    plans, data, arms, parser = policies(root, dest, models, questions, device)
    score(root, dest, "confirm", verifier, plans, data, arms, parser, questions)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = p.parse_args()
    confirm(a.root, a.dest, a.metamath, a.device)
