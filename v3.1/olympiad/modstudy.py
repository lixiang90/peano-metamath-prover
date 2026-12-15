"""Compare neural and fixed candidate orders on identical polynomial systems."""

from pathlib import Path
import argparse
import numpy as np
import torch

from .coach import restore
from .fit import sha, record
from .modfit import ModNet, metrics, order_model, predict
from .residues import MODS, datasets, solve, square_obstruction, fingerprint


def greedy(y, cost):
    """Choose the most still-uncovered training tasks per unit of work."""
    left = np.ones(len(y), dtype=bool)
    order = []
    for _ in MODS:
        scores = y[left].sum(0) / cost
        scores[order] = -1
        m = int(scores.argmax())
        order.append(m)
        left &= ~y[:, m]
    return order


def evaluate(checkpoints, out, device="cpu", train_count=60000):
    torch.set_num_threads(2)
    train, dev = datasets(311510, train_count)
    labels = np.concatenate([y for x, y in train])
    system = square_obstruction((2, 5, 13))
    results = {
        "data": fingerprint(train),
        "probes": {k: fingerprint(v) for k, v in dev.items()},
        "methods": {},
    }
    fixed = {
        "ascending": list(range(len(MODS))),
        "frequency": greedy(labels, 1.0),
        "per_residue": greedy(labels, np.asarray(MODS, dtype=float)),
    }
    for name, order in fixed.items():
        perm = [MODS[i] for i in order]
        entry = {"order": perm, "public": solve(system, perm)}
        for key, group in dev.items():
            y = np.concatenate([v for x, v in group])
            entry[key] = metrics(np.tile(order, (len(y), 1)), y)
        results["methods"][name] = entry

    for path in checkpoints:
        model = restore(ModNet, path, device)
        name = path.parent.name
        if name in results["methods"]:
            raise ValueError("duplicate experiment")
        order = predict(model, system)
        entry = {"weights": sha(path), "order": order, "public": solve(system, order)}
        with torch.inference_mode():
            for key, group in dev.items():
                y = np.concatenate([v for x, v in group])
                order = np.concatenate(
                    [order_model(model, x, device) for x, v in group]
                )
                entry[key] = metrics(order, y)
        results["methods"][name] = entry

    for name, entry in results["methods"].items():
        case = entry["public"]
        print(
            name,
            case["tried"],
            case["modulus"],
            {k: (entry[k]["first"], entry[k]["scanned"]) for k in dev},
        )
    record(out, results)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("weights", type=Path, nargs="+")
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    evaluate(args.weights, args.out, args.device)
