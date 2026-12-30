"""Rebuild the training table from admissions and retest the single published net.

Each reader gets an isolated process with the ordinary data provenance guard.
The optional fit is a fresh random initialization and never resumes a checkpoint.
"""

import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from .evidence_pack import BASIS, PRIMARY
from .records import check_time, checksum, read


def call(name, *inputs):
    check_time()
    env = dict(
        os.environ,
        PYTHONHASHSEED="0",
        PYTHONDONTWRITEBYTECODE="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
    )
    subprocess.run(
        [sys.executable, "-m", "discovery." + name, *map(str, inputs)],
        env=env,
        check=True,
        stdout=subprocess.DEVNULL,
    )


def reproduce(root, train):
    base = root / "autoBasis"
    initial = base / "relay.mm"
    model = root / "models" / "value"
    if checksum(initial) != BASIS or checksum(model / "weights.npz") != PRIMARY:
        raise ValueError("not the published experiment")
    inputs = [
        "--events",
        *(root / f"lag{j}" for j in range(3)),
        "--peers",
        *(root / f"peers{j}" for j in range(3)),
    ]
    # No previous optimizer, hidden tasks, or checkpoint is a training input.
    with TemporaryDirectory(dir=root) as tmp:
        tmp = Path(tmp)
        call("return_audit", tmp / "audit.json", *inputs)
        if read(tmp / "audit.json") != read(root / "audit.json"):
            raise ValueError("reconstructed delayed labels differ")
        print("paired removal audit reproduced", flush=True)
        call("time_data", base, initial, tmp / "primary", *inputs, "--require-peers")
        call("time_data", base, initial, tmp / "blocked", *inputs, "--require-peers", "--disjoint")
        for branch, expected in (("primary", "cohort"), ("blocked", "unfamiliar")):
            call("further", tmp / branch, root / "lagFour", tmp / (branch + "4"))
            extra = "four" if branch == "primary" else "fourBlind"
            for new, original in ((branch, expected), (branch + "4", extra)):
                actual = read(tmp / new / "manifest.json")
                recorded = read(root / original / "manifest.json")
                if actual != recorded:
                    different = [
                        k
                        for k in actual.keys() | recorded.keys()
                        if actual.get(k) != recorded.get(k)
                    ]
                    raise ValueError(f"training table {new} differs on {different}")
                print("reconstructed", original, actual["data"], flush=True)
        call("forecast_report", tmp / "primary", model, tmp / "held.json")
        call("longer", tmp / "primary", model, root / "beyond", tmp / "late.json")
        for name in ("held", "late"):
            # Held metrics include exact pair comparisons. No rank changes
            # are waived when replaying a result on the original hardware.
            if read(tmp / (name + ".json")) != read(model / (name + ".json")):
                raise ValueError("held-out forecast changed: " + name)
        print("all held and late scores reproduced", flush=True)
        if train:
            m = read(model / "model.json")
            opts = [
                str(x)
                for k in ("updates", "seed", "rate", "batch", "contrast")
                for x in ("--" + k, m[k])
            ]
            call("forecaster", tmp / "primary", tmp / "fit", *opts)
            digest = checksum(tmp / "fit" / "weights.npz")
            if digest != PRIMARY:
                raise ValueError("non-identical fresh training weights on this runtime: " + digest)
            print("fresh training weights verified", digest, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--fit", action="store_true", help="also reproduce the CUDA run byte for byte")
    args = p.parse_args()
    reproduce(args.root, args.fit)
