"""One shared encoder, portable inference. No historical or domain-specific model."""

from pathlib import Path

import numpy as np

from evolution.ledger import read
from evolution.predict import Portable

from .common import check


class Policy(Portable):
    def scores(self, goal, actions, edges, deltas):
        return super().relevance(goal, actions, edges, deltas)[..., 0]

    def relevance(self, a, b, features, after=None):
        # Interoperate with the v3.3 branch harness. Only column 3 is its branch score.
        scores = self.scores(a, b, features, after)
        out = np.zeros((*scores.shape, 4), dtype=scores.dtype)
        out[..., 3] = scores
        return out


def load(folder):
    folder = Path(folder)
    meta = read(folder / "model.json")
    file = check(folder / "weights.npz", meta["weights"])
    with np.load(file, allow_pickle=False) as arch:
        model = Policy({k: arch[k] for k in arch.files})
    if sum(w.size for k, w in model.w.items() if k.endswith((".weight", ".bias"))) != meta["parameters"]:
        raise ValueError("parameter count changed")
    return model
