"""Portable CPU inference for all four readouts of the same learned network."""

from itertools import combinations

import numpy as np

from .ledger import checksum, read
from .signals import NITEM, History


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(np.clip(-x, -60.0, 60.0)))


def act(x):
    return x * sigmoid(x)


def join(*parts):
    return np.concatenate(parts, axis=-1)


class Portable:
    def __init__(self, weights):
        self.w = weights
        for _, a in weights.items():
            if not np.isfinite(a).all():
                raise ValueError("invalid parameters")

    def layer(self, name, x):
        return x @ self.w[name + ".weight"].T + self.w[name + ".bias"]

    def standard(self, name, x):
        return np.clip((x - self.w[name + "_avg"]) / self.w[name + "_sd"], -5, 5)

    def encode(self, x):
        u = self.standard("input", x)
        return act(self.layer("enc2", act(self.layer("enc1", u))))

    def items(self, x, ctx, history):
        w = self.w
        v = self.standard("context", ctx)
        prior = history[..., :NITEM]
        y0 = np.clip((prior - w["item_avg"]) / w["item_sd"], -6, 6)
        count = np.log1p(history[..., NITEM:]) * 0.35
        h = act(self.layer("condition", join(self.encode(x), v, y0, count)))
        return prior + self.layer("value", h) * w["item_sd"], h

    def pairs(self, h, edge, indices=None):
        if indices is None:
            pairs = np.array(list(combinations(range(h.shape[-2]), 2)), dtype=np.int64)
            a, b = pairs.T if len(pairs) else ([], [])
        else:
            a, b = indices
        left = h[..., a, :]
        right = h[..., b, :]
        lo = edge[..., 0, :]
        hi = edge[..., 1, :]
        features = join(left + right, np.abs(left - right), left * right, lo + hi, np.abs(lo - hi))
        return (
            self.w["pair_avg"]
            + self.layer("interaction", act(self.layer("mix", features))) * self.w["pair_sd"]
        )

    def game(self, x, ctx, history, edge):
        y, h = self.items(x, ctx, history)
        z = self.pairs(h, edge)
        return y, z

    def relevance(self, a, b, features, after=None):
        a = np.broadcast_to(a[..., None, :], b.shape)
        joint = join(a, b, a * b, np.abs(a - b), features)
        pre = self.layer("combine", joint)
        if after is not None:
            pre = pre + self.standard("change", after) @ self.w["branch.weight"].T
        middle = act(pre)
        return self.layer("prediction", act(self.layer("compare", middle)))

    def compare(self, targets, candidates, features, after=None):
        return self.relevance(self.encode(targets), self.encode(candidates), features, after)

    def events(self, v):
        # Undo the log-odds displacement induced by class weighting.
        return sigmoid(v[..., :3] - np.log(self.w["frequency"]))

    def prospect(self, queries):
        return sigmoid(self.layer("prospect", self.encode(queries))[..., 0])

    @classmethod
    def load(cls, folder, allow_pilot=False):
        meta = read(folder / "model.json")
        if meta["pilot"] and not allow_pilot:
            raise ValueError("development-only checkpoint")
        if (
            checksum(folder / "weights.npz") != meta["weights"]
            or checksum(folder / "rates.json.gz") != meta["table"]
        ):
            raise ValueError("weight or rate table changed")
        with np.load(folder / "weights.npz", allow_pickle=False) as archive:
            runtime = cls({k: archive[k] for k in archive.files})
        history = History(**read(folder / "rates.json.gz"))
        if len(history.entries) != meta["support"] or not np.array_equal(
            history.avg, runtime.w["prior"]
        ):
            raise ValueError("wrong history")
        return runtime, history, meta
