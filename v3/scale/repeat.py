"""Repeat the selected last stage with two new seeds. No new candidate is selected.

Only the original development panels appear here. These replications share the
upstream weights, data generator and training files with the selected run.
"""

import argparse
from pathlib import Path
import subprocess
import sys

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .select_policy import VIEWS, TREE_PANELS, entry, score
from .trial import HERE, fingerprint


TRIALS = {"scale": (41321, 41322), "rewrites": (71261, 71262)}
INITIAL = {
    "compactTree": "costTree/best",
    "instancesA": "compactTree/best",
    "replayAll": "instancesA/best",
}


def schedule(root, track, seed):
    if seed not in TRIALS[track]:
        raise ValueError("unexpected repeat")
    path = HERE.parent / track / "selection.json"
    selection = read(path)["main"]["selection"]
    ref, step = selection["model"].split("/")
    if entry(root, ref, step) != selection["sha256"]:
        raise ValueError("selected checkpoint changed")
    data = read(root / "models" / ref / "results.json")
    name = "repeat" + str(seed)
    program = [sys.executable, "-u", "-m", f"v3.{track}.train", str(root)]
    train = track == "scale"
    model = root / "models" / name / (step + ".pt")
    parent = root / "models" / (INITIAL[ref] + ".pt" if train else "broadB/last.pt")
    if checksum(parent) != data["initial"]:
        raise ValueError("incorrect initialization")
    common = [
        "--seed",
        seed,
        "--batch",
        data["batch"],
        "--lr",
        data["lr"],
        "--warmup",
        data["warmup"],
        "--initial",
        parent,
    ]
    if train:
        cfg = data["config"]
        program += [
            name,
            "--sets",
            *data["train"],
            "--online",
            "--shuffle-dev",
            "--dev",
            "extended",
            "--major",
            "--epochs",
            data["epochs"],
            "--width",
            cfg["width"],
            "--heads",
            cfg["heads"],
            "--enc",
            cfg["encoder"],
            "--dec",
            cfg["decoder"],
            "--dropout",
            cfg["dropout"],
            "--horizon",
            data["horizon"],
        ]
        panels = [
            (
                k,
                v[0],
                v[1],
                [64, 48000] if k == "far" else [24, 16000],
                {"pm": 192, "lo": 128, "far": 96, "ig": 128}[k],
            )
            for k, v in TREE_PANELS.items()
        ]
        view = next(
            k
            for k, v in VIEWS.items()
            if v == (selection["blend"], selection["confidence"])
        )
        method = "reserve10"
        keys = [
            "config",
            "initial",
            "train",
            "development",
            "epochs",
            "batch",
            "steps",
            "lr",
            "warmup",
            "horizon",
            "online",
            "shuffle_dev",
        ]
    else:
        program += [
            data["data"],
            name,
            "--extra",
            *data["extra"],
            "--mix",
            "--updates",
            data["updates"],
        ]
        if data["config"]["children"]:
            program.append("--children")
        panels = [
            ("wide", "dev", 1024, 32, 256),
            ("distant", "distantDev", 512, 64, 128),
        ]
        view = ""
        method = "parts"
        keys = [
            "config",
            "initial",
            "pack",
            "extra",
            "dev",
            "updates",
            "batch",
            "lr",
            "warmup",
            "mix",
            "value",
            "examples",
        ]
    program += common
    checks = []
    for key, split, n, cap, batch in panels:
        tag = "rep" + key + str(seed)
        prediction = [
            sys.executable,
            "-u",
            "-m",
            f"v3.{track}.predict",
            str(root),
            split,
            tag,
            "--weights",
            model,
            "--methods",
            method,
            "--batch",
            batch,
        ]
        if train:
            prediction += ["--cap", *cap, "--blend", selection["blend"]]
            if selection["confidence"]:
                prediction.append("--confidence")
        else:
            prediction += ["--budget", cap]
        checks.append(
            dict(
                name=tag,
                split=split,
                n=n,
                cap=cap,
                method=method,
                view=view,
                prediction=list(map(str, prediction)),
            )
        )
    return dict(
        command=list(map(str, program)),
        model=name,
        step=step,
        match={k: data[k] for k in keys},
        checks=checks,
        selection=fingerprint(path),
    )


def run(root, track, stage, seeds, exe, wsl, report):
    result = {}
    for seed in seeds:
        config = schedule(root, track, seed)
        folder = root / "models" / config["model"]
        if stage == "train" and not (folder / "results.json").exists():
            subprocess.run(config["command"], check=True)
        model = read(folder / "results.json")
        if model["seed"] != seed or any(
            model[k] != v for k, v in config["match"].items()
        ):
            raise ValueError("the replication changed more than a seed")
        digest = entry(root, config["model"], config["step"])
        results = []
        for case in config["checks"]:
            path = root / "runs" / case["name"]
            if stage in ("train", "predict"):
                if not (path / "plan.json").exists():
                    subprocess.run(case["prediction"], check=True)
                continue
            if stage == "verify":
                if not exe:
                    raise ValueError("missing verifier")
                if track == "rewrites":
                    if not (path / "verified.json").exists():
                        cmd = [
                            sys.executable,
                            "-u",
                            "-m",
                            "v3.rewrites.audit",
                            str(root),
                            case["name"],
                            "--metamath",
                            str(exe),
                            "--workers",
                            "6",
                        ]
                        if wsl:
                            cmd.append("--wsl")
                        subprocess.run(cmd, check=True)
                else:
                    if not all(
                        (path / family / "verified.json").exists()
                        for family in ("pa", "k2")
                    ):
                        subprocess.run(
                            [
                                sys.executable,
                                "-u",
                                "-m",
                                "v3.scale.certify",
                                str(root),
                                case["name"],
                                "--metamath",
                                str(exe),
                            ],
                            check=True,
                        )
            args = {k: v for k, v in case.items() if k != "prediction"}
            results.append(score(root, digest=digest, **args))
        result[seed] = dict(
            training={k: v for k, v in model.items() if k != "trace"},
            at_selection=model["trace"][
                -1 if track == "rewrites" else model["best"] - 1
            ],
            selection=config["selection"],
            runs=results,
        )
    if report:
        if stage not in ("verify", "report") or tuple(seeds) != TRIALS[track]:
            raise ValueError("report requires both seeds verified")
        save(report, result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("track", choices=list(TRIALS))
    p.add_argument("stage", choices=["train", "predict", "verify", "report"])
    p.add_argument("--seeds", nargs="+", type=int)
    p.add_argument("--metamath", type=Path)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--report", type=Path)
    a = p.parse_args()
    run(
        a.root,
        a.track,
        a.stage,
        a.seeds or TRIALS[a.track],
        a.metamath,
        a.wsl,
        a.report,
    )
