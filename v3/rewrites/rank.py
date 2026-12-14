"""Learn the cost of presenting a witness to a constructive prover.

The split used to choose a checkpoint is grouped *within training*. All
scores at inference precede a single call to the chosen proof constructor.
"""

import argparse
import math
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .witnesses import OPTIONS, execute, proposals


class Ranker(nn.Module):
    def __init__(self, width, features):
        super().__init__()
        self.register_buffer("mean", torch.zeros(features))
        self.register_buffer("std", torch.ones(features))
        self.layers = nn.Sequential(
            nn.Linear(2 * features, width),
            nn.GELU(),
            nn.Linear(width, width),
            nn.GELU(),
            nn.Dropout(0.05),
            nn.Linear(width, width // 2),
            nn.GELU(),
            nn.Linear(width // 2, len(OPTIONS)),
        )

    def forward(self, x, mask):
        z = (x - self.mean) / self.std
        avg = (z * mask[:, :, None]).sum(1, keepdim=True) / mask.sum(1)[:, None, None]
        return self.layers(torch.cat((z, z - avg), -1)).masked_fill(
            ~mask[:, :, None], 100.0
        )


def padded(xs, counts):
    valid = np.arange(max(counts))[None, :] < np.asarray(counts)[:, None]
    x = np.zeros((*valid.shape, len(xs[0])), np.float32)
    x[valid] = xs
    return x, valid


def load_data(folder, device):
    meta = read(folder / "manifest.json")
    f = folder / "data.npz"
    if meta["options"] != list(OPTIONS) or checksum(f) != meta["sha256"]:
        raise ValueError("changed labels")
    with np.load(f) as arrays:
        x, valid = padded(arrays["x"], arrays["counts"])
        y = np.full((*valid.shape, len(OPTIONS)), 512, np.float32)
        y[valid] = arrays["y"]
        hold = arrays["groups"] == 0
    if (
        len(x) != meta["n"]
        or hold.sum() != meta["holdout"]
        or valid.sum() != meta["variants"]
    ):
        raise ValueError("incorrect split")

    def part(mask):
        return tuple(torch.from_numpy(z[mask]).to(device) for z in (x, valid, y))

    return meta, part(~hold), part(hold)


@torch.inference_mode()
def evaluate(net, batch):
    x, mask, y = batch
    net.eval()
    order = net(x, mask).flatten(1).argmin(1)
    n = len(order)
    a = y.flatten(1)
    chosen = a[torch.arange(n, device=order.device), order]
    oracle = a.min(1).values
    return dict(
        n=n,
        cost=chosen.sum().item(),
        regret=(chosen - oracle).mean().item(),
        default=a[:, 0].sum().item(),
        lower_bound=oracle.sum().item(),
        within128=(chosen <= 128).sum().item(),
        first128=(a[:, 0] <= 128).sum().item(),
        min128=(oracle <= 128).sum().item(),
        over32=(chosen > 32).sum().item(),
        first_over32=(a[:, 0] > 32).sum().item(),
    )


@torch.inference_mode()
def choose(batch, ranker, budget, device):
    rows = [proposals(q) for q in batch]
    x, mask = padded([s for options in rows for _, s in options], list(map(len, rows)))
    cost = ranker(torch.from_numpy(x).to(device), torch.from_numpy(mask).to(device))
    labels = cost.flatten(1).argmin(1).tolist()
    out = []
    for q, candidates, label in zip(batch, rows, labels, strict=True):
        i, k = divmod(label, len(OPTIONS))
        end = candidates[i][0]
        result = execute(q, budget, end, OPTIONS[k])
        out.append(dict(result, variants=len(candidates), variant=i))
    return out


def restore(weight, device):
    if weight["methods"] != list(OPTIONS):
        raise ValueError("incompatible witness constructor")
    net = Ranker(**weight["config"])
    net.load_state_dict(weight["weights"])
    return net.to(device).eval()


def train(a):
    torch.manual_seed(a.seed)
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    device = torch.device(a.device)
    folder = a.root / "packs" / a.pack
    meta, train, held = load_data(folder, device)
    if checksum(a.root / "data" / (meta["source"] + ".jsonl")) != meta["source_sha256"]:
        raise ValueError("changed training data")
    config = dict(features=meta["features"], width=a.width)
    net = Ranker(**config).to(device)
    x, mask, y = train
    z = x[mask]
    net.mean.copy_(z.mean(0))
    net.std.copy_(z.std(0).clamp_min(0.3))
    del z
    opt = torch.optim.AdamW(
        net.parameters(), lr=a.lr, fused=device.type == "cuda", weight_decay=0.02
    )
    run = dict(
        pack=a.pack,
        data=checksum(folder / "manifest.json"),
        params=sum(p.numel() for p in net.parameters()),
        config=config,
        train=len(x),
        holdout=meta["holdout"],
        seed=a.seed,
        batch=a.batch,
        lr=a.lr,
        updates=a.steps,
        device=torch.cuda.get_device_name() if device.type == "cuda" else "cpu",
        torch=torch.__version__,
        trace=[],
    )
    out = a.root / "models" / a.name
    out.mkdir(parents=True, exist_ok=False)
    save(out / "plan.json", run)
    start = perf_counter()
    best = math.inf
    for i in range(1, a.steps + 1):
        net.train()
        ix = torch.randint(len(x), (a.batch,), device=device)
        lr = a.lr * min(1.0, i / 160) * (0.55 + 0.45 * math.cos(math.pi * i / a.steps))
        opt.param_groups[0]["lr"] = lr
        pred = net(x[ix], mask[ix])
        truth = y[ix] / 32
        # Calibrate all plan costs and emphasize choices near the optimum.
        mse = F.smooth_l1_loss(pred, truth, beta=0.15, reduction="none")
        loss = (mse * mask[ix, :, None]).sum() / mask[ix].sum()
        preference = (-truth.flatten(1) * 8).softmax(1)
        ce = F.cross_entropy(-pred.flatten(1) * 8, preference)
        joint = loss + 0.15 * ce
        opt.zero_grad(set_to_none=True)
        joint.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 2.0)
        opt.step()
        if i % 500 == 0 or i == a.steps:
            metrics = evaluate(net, held)
            record = dict(step=i, seconds=round(perf_counter() - start, 2), **metrics)
            run["trace"].append(record)
            print(
                i,
                metrics["within128"],
                metrics["first128"],
                round(metrics["regret"], 3),
                record["seconds"],
                flush=True,
            )
            state = dict(config=config, methods=list(OPTIONS), weights=net.state_dict())
            if metrics["cost"] < best:
                best = metrics["cost"]
                run["best"] = i
                torch.save(state, out / "best.pt")
            if i == a.steps:
                torch.save(state, out / "last.pt")
            save(out / "progress.json", run)
    save(
        out / "results.json",
        dict(
            run,
            seconds=round(perf_counter() - start, 2),
            weights={k: checksum(out / (k + ".pt")) for k in ("best", "last")},
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("pack")
    p.add_argument("name")
    p.add_argument("--device", default="cuda")
    p.add_argument("--seed", type=int, default=71259)
    p.add_argument("--steps", type=int, default=7000)
    p.add_argument("--batch", type=int, default=384)
    p.add_argument("--width", type=int, default=192)
    p.add_argument("--lr", type=float, default=0.0015)
    train(p.parse_args())
