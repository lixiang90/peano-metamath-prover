"""Fit one encoder and two decision heads before seeing any holdout search outcomes."""

import argparse
from pathlib import Path
from time import perf_counter
import torch

from v3.generic.study import save
from v3.reuse.assets import checksum
from .data import PILOT, examples
from .model import Codec, EPOCHS, SEED, WIDTH, train


def fit(root, dest, device, seed=SEED):
    dest.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(3)
    codec = Codec()
    rows, catalog, stats = examples(root)
    t = perf_counter()
    model, history = train(rows, catalog, codec, device, seed=seed)
    torch.save(model.cpu().state_dict(), dest / "decisions.pt")
    save(
        dest / "train.json",
        {
            "seed": seed,
            "epochs": EPOCHS,
            "width": WIDTH,
            "device": device,
            "training_seconds": round(perf_counter() - t, 3),
            "counts": stats,
            "loss": history,
            "parameters": sum(p.numel() for p in model.parameters()),
            "tokenizer": codec.tok.fingerprint(),
            "train_sha256": [checksum(p / "train.jsonl") for p in [PILOT, root / "release"]],
            "weights": checksum(dest / "decisions.pt"),
        },
    )
    print(stats)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = p.parse_args()
    fit(args.root, args.dest, args.device)
