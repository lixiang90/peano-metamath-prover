"""CPU inference for one shared model, before any proof in the current pool."""

import math
from pathlib import Path
from random import Random
from collections import defaultdict

import numpy as np

from .chronicle import short_order
from .core import Claim, head, rename, size, tokens
from .records import checksum, read
from .surface import Surface, sides, subtrees, undirected
from .time_data import TARGETS


def sigmoid(x):
    return 1 / (1 + np.exp(np.clip(-x, -40, 40)))


def activate(x):
    return x * sigmoid(x)


def inference(state, x, z, mask):
    def dense(name, values):
        return values @ state[name + ".weight"].T + state[name + ".bias"]

    x = np.clip((x - state["mean_x"]) / state["sd_x"], -5, 5)
    z = np.clip((z - state["mean_z"]) / state["sd_z"], -5, 5)
    elements = activate(dense("node2", activate(dense("node1", z))))
    mean = (elements * mask[..., None]).sum(1) / mask.sum(1, keepdims=True).astype(np.float32)
    peak = np.where(mask[..., None], elements, -1e6).max(1)
    mix = np.concatenate((x, mean, peak), axis=1)
    hidden = activate(dense("layer1", mix))
    hidden = activate(dense("layer2", hidden))
    return sigmoid(dense("out", hidden))


class Compass:
    def __init__(self, path):
        folder = Path(path)
        manifest = read(folder / "model.json")
        file = folder / "weights.npz"
        if checksum(file) != manifest["sha"] or list(TARGETS) != manifest["targets"]:
            raise ValueError("policy mismatch")
        self.identity = manifest["sha"]
        with np.load(file, allow_pickle=False) as z:
            self.state = {k: np.asarray(v) for k, v in z.items()}

    def score(self, agenda, seen):
        if not seen:
            return {}
        inputs = Surface.public(agenda, seen).matrix()
        pred = inference(self.state, *inputs)
        if not np.isfinite(pred).all():
            raise ValueError("invalid prediction")
        return {row["id"]: value.tolist() for row, value in zip(seen, pred, strict=True)}


def utility(pred, mode):
    """Conditional values. Immediate success is applied only pre-proof."""
    p, cite, use, needed, mass, later, descendant, external, other, flow = pred
    if mode == "immediate":
        return p
    if mode == "cited":
        return (cite + use) / 2
    actual = (needed + 2 * mass + later + descendant) / 5
    if mode == "needed":
        return actual
    if mode == "peer":
        return (external + other + 2 * flow) / 4
    if mode in {"delayed", "blend", "guarded", "efficient", "ties"}:
        return (actual + (external + other + 2 * flow) / 4) / 2
    raise ValueError(f"unknown policy: {mode}")


def priority(row, pred, mode, preproof):
    if mode == "coverage":
        return pred
    value = utility(pred, mode)
    if preproof and mode != "immediate":
        value *= pred[0]
    if mode == "efficient":
        value /= Claim.read(row["q"]).words()
    return value


def propose(mode, scores, pool, short):
    """Allocate public proof attempts, never assigning the same goal twice."""
    n = len(short)
    quota = {"blend": n // 2, "guarded": 3 * n // 4}.get(mode, 0)
    selected = short[:quota]
    used = {r["id"] for r in selected}
    covered = {undirected(Claim.read(r["q"])) for r in selected}
    other = [r for r in pool if r["id"] not in used]

    def order(r):
        metric = -priority(r, scores[r["id"]], mode, True)
        return (Claim.read(r["q"]).words(), metric) if mode == "ties" else (metric,)

    duplicates = []
    for r in sorted(other, key=order):
        fam = undirected(Claim.read(r["q"]))
        if fam in covered:
            duplicates.append(r)
            continue
        selected.append(r)
        covered.add(fam)
        if len(selected) >= n:
            break
    return (selected + duplicates)[:n]


def screen(mode, scores, rows):
    def order(r):
        original = short_order(r)
        value = priority(r, scores[r["id"]], mode, False)
        if mode == "ties":
            return original[0], -value, original[1:]
        if mode == "guarded":
            return original[0] - 2 * value, -value, original
        if mode == "blend":
            return original[0] - 5 * value, -value, original
        return -value, original

    return sorted(rows, key=order)


class Graft:
    """Perturb later random draws with subtrees from earlier public proposals.

    Preserve type, expression size, number of raw draws and available variables.
    Never copy a proof. The uniform ablation uses exactly the same operator.
    """

    def __init__(self, seen, scores, mode):
        self.bank = defaultdict(dict)
        for row in seen:
            q = Claim.read(row["q"])
            if len(set(dict(q.types).values())) != 1:
                continue
            kind = q.types[0][1]
            z = 1.0 if mode == "uniform" else priority(row, scores[row["id"]], mode, True)
            fields = dict(q.types)
            for side in sides(q):
                for t in subtrees(side):
                    if not isinstance(t, tuple) or head(t) in fields:
                        continue
                    names = tuple(v for v in fields if v in set(tokens(t)))
                    if not names:
                        continue
                    entries = self.bank[kind, size(t)]
                    entries[t, names] = max(entries.get((t, names), 0.0), float(z))
        self.tables = {}
        for k, options in self.bank.items():
            ordered = list(options)
            values = [options[x] for x in ordered]
            scale = max(max(values), 1e-7)
            self.tables[k] = ordered, [math.exp(6 * v / scale) for v in values]

    def mutator(self, seed, rate):
        rng = Random(51_000_000 + seed)

        def mutate(value, typ, symbols):
            if not isinstance(value, tuple) or rng.random() >= rate:
                return value
            slots = []

            def visit(node, path):
                if isinstance(node, tuple):
                    if (typ, size(node)) in self.tables:
                        slots.append((path, size(node)))
                    for j, child in enumerate(node[1:], 1):
                        visit(child, (*path, j))

            visit(value, ())
            if not slots:
                return value
            path, n = rng.choice(slots)
            candidates, weights = self.tables[typ, n]
            t, fields = rng.choices(candidates, weights=weights, k=1)[0]
            if len(fields) > len(symbols):
                return value
            replacement = rename(t, dict(zip(fields, rng.sample(symbols, len(fields)))))

            def patch(node, indices):
                if not indices:
                    return replacement
                i = indices[0]
                return (*node[:i], patch(node[i], indices[1:]), *node[i + 1 :])

            return patch(value, path)

        return mutate
