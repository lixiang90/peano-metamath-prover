"""Export one selected network losslessly to an array-only NumPy archive."""

import argparse
from pathlib import Path
import numpy as np
import torch

from .fit import fingerprint
from .network import restore
from .records import checksum, guard, read, text, write


def export(src, out):
    guard(src, out, out.with_suffix(".json"))
    entry = read(src / "run.json")
    file = src / "best.pt"
    if checksum(file) != entry["best"]["sha256"]:
        raise ValueError("the deployment checkpoint has changed")
    if out.exists() or out.suffix != ".npz":
        raise ValueError("choose a new .npz destination")
    data = torch.load(file, map_location="cpu", weights_only=True)
    arrays = {k: v.detach().cpu().numpy() for k, v in data["weights"].items()}
    fields = {k: data[k] for k in ("step", "codec", "config")}
    if not all(t.dtype == np.float32 for t in arrays.values()):
        raise ValueError("unexpected type")
    out.parent.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(
        out, header=np.frombuffer(text(fields).encode("ascii"), dtype=np.uint8), **arrays
    )
    model = restore(out, torch.device("cpu"), fields["codec"])
    digest = fingerprint(model)
    if digest != entry["best"]["hash"] or data["step"] != entry["best"]["step"]:
        raise ValueError("different parameters")
    write(
        out.with_suffix(".json"),
        dict(
            **fields,
            sha256=checksum(out),
            source=entry["best"],
            run=checksum(src / "run.json"),
            parameters=entry["parameters"],
        ),
    )
    print(out, entry["parameters"], digest, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    export(a.src, a.out)
