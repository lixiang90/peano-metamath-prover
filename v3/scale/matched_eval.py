"""Evaluate the paired ablation on development questions only."""

import argparse
from pathlib import Path
import subprocess
import sys

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .comparison import paired
from .data import PLAN, load
from .matched import ARMS, PANELS, SEEDS, model_name
from .outcomes import approved_job


def spec():
    """Support no final test panels and no checkpoint choices."""
    return dict(
        track="scale",
        prefix="matched",
        development=True,
        weights={
            model_name(arm, seed): model_name(arm, seed) + "/last"
            for seed in SEEDS
            for arm in ARMS
        },
        panels={
            key: dict(
                split=split,
                cap=[64, 48000] if key == "far" else [24, 16000],
                batch=dict(pm=192, lo=128, ig=128, far=96)[key],
                runs={
                    model_name(arm, seed): ["reserve10"]
                    for seed in SEEDS
                    for arm in ARMS
                },
            )
            for key, split in PANELS.items()
        },
    )


def execute(root, exe):
    from .trial import driver, jobs, verified

    config = spec()
    if checksum(exe) != read(root / "warm" / "plan.json")["verifier"]:
        raise ValueError("changed verifier")
    for j in jobs(config):
        if verified(root, j, "scale"):
            continue
        path = root / "runs" / j["name"] / "plan.json"
        if not path.exists():
            subprocess.run(driver(root, j, config, exe, 1), check=True)
        subprocess.run(
            [
                sys.executable,
                "-u",
                "-m",
                "v3.scale.certify",
                str(root),
                j["name"],
                "--metamath",
                str(exe),
            ],
            check=True,
        )


def same_budget(a, b):
    keys = (
        "seed",
        "params",
        "batch",
        "lr",
        "warmup",
        "steps",
        "initial",
        "data",
        "permuted_targets",
    )
    return all(a[k] == b[k] for k in keys) and all(
        a["train"][k] == b["train"][k] for k in ("tokens", "examples")
    )


def report(root, output):
    from .trial import jobs

    spec_ = spec()
    metadata = {}
    weights = {}
    inputs = {}
    for name, path in spec_["weights"].items():
        model = root / "models" / (path + ".pt")
        info = read(model.parent / "results.json")
        if checksum(model) != info["weights"]["last"]:
            raise ValueError("changed model")
        metadata[name] = info
        weights[name] = {"sha256": checksum(model)}
    for seed in SEEDS:
        if not same_budget(*(metadata[model_name(arm, seed)] for arm in ARMS)):
            raise ValueError("unequal training budgets")
    for split in PANELS.values():
        inputs[split] = dict(public=checksum(root / "data" / (split + ".public.jsonl")))
    lock = dict(
        spec=spec_,
        weights=weights,
        inputs=inputs,
        verifier=read(root / "warm" / "plan.json")["verifier"],
    )
    labels = {}
    records = {}
    for panel, split in PANELS.items():
        rows = load(root / "data", split if split != "shuffled" else "validation")
        visible = load(root / "data", split, visible=True)
        if [q["id"] for q in rows] != [q["id"] for q in visible]:
            raise ValueError("misaligned development targets")
        flags = {}
        for j in jobs(spec_):
            if panel != j["panel"]:
                continue
            answers, log = approved_job(root, lock, j, visible)
            flags[j["role"]] = [bool(row["reserve10"].get("proof")) for row in answers]
            records[j["name"]] = log
        labels[panel] = {}
        for seed in SEEDS:
            old, new = (model_name(arm, seed) for arm in ARMS)
            pair = paired([q["seed"] for q in rows], flags, new, [old], PLAN)
            pair.pop("comparisons")
            labels[panel][seed] = pair
            print(
                panel,
                seed,
                pair["vs_best"]["wins"],
                "->",
                pair["wins"],
                pair["vs_best"]["ci_pp"],
                flush=True,
            )
    save(
        output,
        dict(
            tensors=read(root / "matched" / "pairs.json"),
            training=metadata,
            results=labels,
            verification=records,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--metamath", type=Path)
    a = p.parse_args()
    if a.metamath:
        execute(a.root, a.metamath)
    report(a.root, a.output)
