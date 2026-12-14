"""Matched continuation on 96-160 step walks, followed by one fresh evaluation."""

import argparse
from pathlib import Path
import subprocess
import sys

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from v3.scale.trial import fingerprint, freeze, jobs
from .extend import HERE, TEST, TRAIN

PARAMS = dict(batch=320, updates=4000, seed=71288, warmup=300, lr=0.00012)
ARMS = {"one": ("farOne", TRAIN), "paired": ("farPair", "extendedPaired")}
PARENT = "originalOrder/last"
EXTRA = "practiceWalk"


def run(root, role):
    model, data = ARMS[role]
    args = [part for key, value in PARAMS.items() for part in ("--" + key, str(value))]
    command = [
        sys.executable,
        "-u",
        "-m",
        "v3.rewrites.train",
        str(root),
        data,
        model,
        "--extra",
        EXTRA,
        "--children",
        "--mix",
        "--initial",
        str(root / "models" / (PARENT + ".pt")),
        *args,
    ]
    print(" ".join(command), flush=True)
    subprocess.run(command, check=True)


def design():
    prev = HERE / "longer_lock.json"
    spec = read(prev)["spec"]
    panel = spec["panels"]["primary"]
    if spec["weights"][spec["policy_model"]] != PARENT:
        raise ValueError("wrong previous main policy")
    weights = {"parent": PARENT, **{k: name + "/last" for k, (name, _) in ARMS.items()}}
    arms = {k: ["parts"] for k in weights}
    arms.update({k: v for k, v in panel["runs"].items() if k.startswith("hand")})
    code = {
        name: fingerprint(HERE / (name + ".py"))
        for name in [
            "longer",
            "extend",
            "extend_trial",
            "bounds",
            "train",
            "pack",
            "recover",
        ]
    }
    return dict(
        track="rewrites",
        prefix="extended",
        policy_model="paired",
        weights=weights,
        panels=dict(primary=dict(panel, split=TEST, runs=arms)),
        previous=fingerprint(prev),
        settings=PARAMS,
        additional_code=code,
    )


def check(root):
    data = read(HERE / "extend_data.json")
    for tag in (TEST, TRAIN):
        if (
            read(root / "data" / (tag + ".json")) != data[tag]
            or checksum(root / "data" / (tag + ".jsonl")) != data[tag]["sha256"]
        ):
            raise ValueError("changed data")
    parent = read(root / "models/originalOrder/results.json")
    result = {}
    for role, (model, pack) in ARMS.items():
        folder = root / "models" / model
        record = read(folder / "results.json")
        file = root / "packs" / pack / "manifest.json"
        corpus = read(file)
        if (
            record["config"] != parent["config"]
            or any(record[k] != v for k, v in PARAMS.items())
            or record["initial"] != parent["weights"]["last"]
            or record["pack"] != checksum(file)
            or not record["mix"]
            or record["data"] != pack
            or record["extra"]
            != {EXTRA: checksum(root / "packs" / EXTRA / "manifest.json")}
            or record["weights"]["last"] != checksum(folder / "last.pt")
            or record["trace"][-1]["step"] != PARAMS["updates"]
            or corpus.get("paired", False) != (role == "paired")
            or corpus["improve"]
            or corpus["sha256"] != data[TRAIN]["sha256"]
            or corpus["stats"]["length"] != data[TRAIN]["actions"]
        ):
            raise ValueError("matched training invariant violated")
        result[role] = dict(training=record, counts=corpus["stats"])
    return result


def seal(root, dest, report):
    spec = design()
    if (
        dest.exists()
        or report.exists()
        or any((root / "runs" / j["name"]).exists() for j in jobs(spec))
    ):
        raise FileExistsError("need a fresh trial")
    stats = check(root)
    lock = freeze(root, spec)
    save(report, stats)
    save(dest, lock)
    print("locked", fingerprint(dest), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("role", choices=[*ARMS, "seal"])
    p.add_argument("--lock", type=Path, default=HERE / "extend_lock.json")
    p.add_argument("--report", type=Path, default=HERE / "extend_training.json")
    a = p.parse_args()
    if a.role == "seal":
        seal(a.root, a.lock, a.report)
    else:
        run(a.root, a.role)
