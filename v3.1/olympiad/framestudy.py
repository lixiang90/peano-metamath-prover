"""Evaluate the same exact centre solver with multiple matrix priorities."""

from pathlib import Path
import argparse
import numpy as np
import torch

from .coach import restore
from .lattice import CATALOGUE, table, datasets, matches
from .frames import isotropy, recover, search
from .orbitfit import OrbitNet, order_matrices
from .framefit import FrameNet
from .orbit import CUBIC
from .fit import record, sha


@torch.inference_mode()
def study(out, raw, frame):
    torch.set_num_threads(2)
    _, dev = datasets(410201, 1)
    a = restore(OrbitNet, raw)
    b = restore(FrameNet, frame)
    report = {"o01": sha(raw), "o02": sha(frame), "cases": {}}
    dev["public"] = [(np.array([table(CUBIC)], dtype=np.int64), None)]
    for name, [(x, y)] in dev.items():
        tensor = torch.as_tensor(x)
        old = order_matrices(a(tensor))[0].numpy()
        new = b(tensor).numpy()
        if y is not None:
            ordered = np.array([CATALOGUE.index(tuple(f[:4])) for f in y])
            # Check the centre itself, and re-check every thus recovered label.
            for z, f, i in zip(x, y, ordered, strict=True):
                m = CATALOGUE[i]
                uv = recover(z, m)
                if uv != tuple(map(int, f[4:])) or not matches(z, m, *uv):
                    raise ValueError("exact centre recovery failed")
        results = {}
        for mode, score in [
            ("size", np.tile(-np.arange(len(CATALOGUE)), (len(x), 1))),
            ("direct", old),
            ("shared", new),
            ("moment", isotropy(x)),
        ]:
            priorities = (-score).argsort(1, kind="stable")
            if y is None:
                results[mode] = search(x[0], priorities[0])
            else:
                ok = priorities == ordered[:, None]
                results[mode] = dict(
                    n=len(x),
                    first=int(ok[:, 0].sum()),
                    top3=int(ok[:, :3].sum()),
                    calls=int((1 + ok.argmax(1)).sum()),
                )
        report["cases"][name] = results
        print(name, results, flush=True)
    record(out, report)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("raw", type=Path)
    p.add_argument("frame", type=Path)
    args = p.parse_args()
    study(args.out, args.raw, args.frame)
