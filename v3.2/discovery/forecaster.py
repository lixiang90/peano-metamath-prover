"""Train one random-initialized Deep Sets encoder on complete time windows."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import math
import os
from pathlib import Path
from time import perf_counter

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from .compass import inference
from .records import check_time, checksum, guard, read, write
from .time_data import TARGETS


class Forecaster(nn.Module):
    def __init__(self, nx, nz):
        super().__init__()
        self.node1 = nn.Linear(nz, 32)
        self.node2 = nn.Linear(32, 32)
        self.layer1 = nn.Linear(nx + 64, 96)
        self.layer2 = nn.Linear(96, 64)
        self.out = nn.Linear(64, len(TARGETS))
        self.drop = nn.Dropout(0.12)

    def forward(self, x, z, mask):
        nodes = F.silu(self.node2(F.silu(self.node1(z))))
        avg = (nodes * mask.unsqueeze(-1)).sum(1) / mask.sum(1, keepdim=True)
        peak = nodes.masked_fill(~mask.unsqueeze(-1), -1e6).amax(1)
        hidden = self.drop(F.silu(self.layer1(torch.cat([x, avg, peak], dim=-1))))
        hidden = self.drop(F.silu(self.layer2(hidden)))
        return self.out(hidden)


def read_data(folder):
    meta = read(folder / "manifest.json")
    data = folder / "data.npz"
    if tuple(meta["targets"]) != TARGETS or checksum(data) != meta["data"]:
        raise ValueError("training table changed")
    with np.load(data, allow_pickle=False) as z:
        arr = {name: np.array(z[name]) for name in z.files}
    fit = ~arr["held"]
    if set(arr["seed"][fit]) & set(arr["seed"][~fit]) or not fit.any() or fit.all():
        raise ValueError("disjoint trajectory splits required")
    return meta, arr


def normalize(arr):
    fit = ~arr["held"]
    state = {}
    features = []
    for name in ("x", "z"):
        values = arr[name]
        train = values[fit] if name == "x" else values[fit][arr["mask"][fit]]
        m = state["mean_" + name] = np.mean(train, axis=0, dtype=np.float64).astype(np.float32)
        s = state["sd_" + name] = np.maximum(
            np.std(train, axis=0, dtype=np.float64).astype(np.float32), 0.025
        )
        features.append(np.clip((values - m) / s, -5, 5))
    return state, (*features, arr["mask"])


def ranking_pairs(data, fit, y):
    # Form pairs only within a real decision context. No fabricated negatives.
    sets = defaultdict(list)
    for i in np.where(fit & (y[:, 1] >= 0))[0]:
        sets[int(data["seed"][i]), int(data["generation"][i])].append(i)
    pairs = []
    for source in sets.values():
        pairs.extend(
            (i, j)
            for i, j in combinations(source, 2)
            if np.any((y[i, 1:] >= 0) & (y[j, 1:] >= 0) & (y[i, 1:] != y[j, 1:]))
        )
    return np.asarray(pairs, dtype=np.int64).reshape(-1, 2)


def run(a):
    guard(a.data, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    manifest, data = read_data(a.data)
    initial, features = normalize(data)
    rng = np.random.default_rng(a.seed)
    torch.manual_seed(a.seed)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    device = torch.device(a.device)
    fit = ~data["held"]
    y = data["y"].copy()
    eligible = np.flatnonzero(fit & (y[:, 1] >= 0))
    if not len(eligible):
        raise ValueError("no complete windows")
    if a.control == "permutation":
        # Within-world, whole-signal permutation; preserve masks, exposure and
        # immediate success, destroy the mapping from admission to return.
        for seed in np.unique(data["seed"][eligible]):
            ids = eligible[data["seed"][eligible] == seed]
            y[ids, 1:] = y[rng.permutation(ids), 1:]
    elif a.control == "immediate":
        y[fit, 1:] = -1
    pairs = ranking_pairs(data, fit, y)
    train = np.where(fit)[0]
    val = np.where(~fit)[0]
    if any(np.intersect1d(val, index).size for index in (pairs.reshape(-1), eligible)):
        raise ValueError("validation leakage")
    model = Forecaster(data["x"].shape[-1], data["z"].shape[-1]).to(device)
    parameters = sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(model.parameters(), lr=a.rate, weight_decay=0.025)

    def tensor(t):
        return torch.as_tensor(t, device=device)

    inputs = tuple(tensor(t) for t in features)
    target = tensor(y)
    weights = tensor(np.asarray([2.0, 0.7, 0.8, 1.1, 1.4, 0.7, 0.55, 0.6, 1.0, 1.2], np.float32))
    # Under repeated observations, many renewals of a common goal ought not
    # to dominate the supervision. Frequencies use fit cases only.
    freq = Counter(data["family"][fit])
    importance = tensor(np.array([max(1, freq[n]) ** (-0.35) for n in data["family"]], np.float32))
    # Use full validation to report progress, never select an epoch from it.
    history = []

    def diagnostics(step):
        model.eval()
        with torch.no_grad():
            indexes = tensor(val)
            out = torch.cat([model(*(t[i] for t in inputs)) for i in indexes.split(2048)])
            expected = target[indexes]
            mask = expected.ge(0)
            brier = ((out.sigmoid() - expected).square() * mask).sum(0) / mask.sum(0).clamp_min(1)
            stats = brier.cpu().tolist()
            history.append(dict(step=step, validation_brier=stats))
        model.train()
        return out.sigmoid().cpu().numpy()

    diagnostics(0)
    for i in range(a.updates):
        if i % 20 == 0:
            check_time(a.out)
        # Keep the marginal solve target on an unconditional random minibatch.
        # Oversampling mature observations only affects the conditional heads.
        first = rng.choice(train, a.batch)
        second = rng.choice(eligible, a.batch // 2)
        if len(pairs):
            edges = pairs[rng.integers(len(pairs), size=a.batch // 4)]
        else:
            edges = np.empty((0, 2), dtype=np.int64)
        indices = tensor(np.concatenate([first, second, edges.reshape(-1)]))
        output = model(*(z[indices] for z in inputs))
        observations = target[indices]
        n = len(first) + len(second)
        valid = observations[:n].ge(0)
        valid[: len(first), 1:] = False
        valid[len(first) :, 0] = False
        importance_batch = valid * importance[indices[:n], None]
        loss = F.binary_cross_entropy_with_logits(
            output[:n], observations[:n].clamp_min(0), reduction="none"
        )
        mean = (loss * importance_batch).sum(0) / importance_batch.sum(0).clamp_min(1)
        absolute = (mean * weights).sum() / (weights * valid.any(0)).sum().clamp_min(1)
        objective = absolute
        if len(edges):
            left, right = observations[n::2, 1:], observations[n + 1 :: 2, 1:]
            gap = left - right
            mask = left.ge(0) & right.ge(0) & gap.ne(0)
            logits = output[n::2, 1:] - output[n + 1 :: 2, 1:]
            w = mask * weights[1:] * gap.abs().sqrt()
            contrast = (F.softplus(-gap.sign() * logits) * w).sum() / w.sum().clamp_min(1)
            objective = objective + a.contrast * contrast
        opt.zero_grad(set_to_none=True)
        objective.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        fraction = i / max(1, a.updates - 1)
        for group in opt.param_groups:
            group["lr"] = a.rate * (0.1 + 0.9 * (1 + math.cos(math.pi * fraction)) / 2)
        opt.step()
        if (i + 1) % 100 == 0 or i == a.updates - 1:
            final = diagnostics(i + 1)
            print(
                i + 1,
                round(objective.item(), 5),
                [round(v, 4) for v in history[-1]["validation_brier"]],
                flush=True,
            )
    state = {name: t.detach().cpu().numpy() for name, t in model.state_dict().items()} | initial
    prediction = inference(state, data["x"][val], data["z"][val], data["mask"][val])
    err = float(np.max(np.abs(final - prediction)))
    if not math.isfinite(err) or err > 3e-5:
        raise ValueError("CPU export mismatch")
    output = a.out / "weights.npz"
    np.savez_compressed(output, **state)
    report = dict(
        targets=TARGETS,
        seed=a.seed,
        control=a.control,
        updates=a.updates,
        rate=a.rate,
        batch=a.batch,
        contrast=a.contrast,
        params=parameters,
        training=manifest["data"],
        fit=manifest["stats"]["fit"],
        pairs=len(pairs),
        history=history,
        device=torch.cuda.get_device_name(device) if device.type == "cuda" else "cpu",
        seconds=perf_counter() - start,
        torch=str(torch.__version__),
        max_error=err,
        sha=checksum(output),
    )
    write(a.out / "model.json", report)
    print(report["sha"], parameters, "weights,", err, "maximum export error", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--device", default="cuda")
    p.add_argument("--seed", type=int, default=3599669)
    p.add_argument("--updates", type=int, default=600)
    p.add_argument("--batch", type=int, default=384)
    p.add_argument("--rate", type=float, default=0.0018)
    p.add_argument("--contrast", type=float, default=0.32)
    p.add_argument("--control", choices=("none", "immediate", "permutation"), default="none")
    args = p.parse_args()
    if args.batch < 8 or args.updates <= 0:
        p.error("positive updates and batch>=8 required")
    run(args)
