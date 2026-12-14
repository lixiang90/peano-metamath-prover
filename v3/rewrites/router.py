"""Predict the cost of a particular proof construction from its public inputs."""

import argparse
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

import torch
from torch import nn
from torch.nn import functional as F

from v3.generic.study import save
from v3.reuse.assets import checksum
from v3.scale.model import Layer
from v3.scale.train import lr_factor
from .features import COLUMNS
from .network import Config, SPEC
from .route_data import arrays, BUDGETS
from .train import minibatches, rename


class Cost(nn.Module):
    """Tail distribution of the number of steps, including a failure bucket."""

    def __init__(self, cfg):
        super().__init__()
        self.config = cfg
        d = cfg.width
        self.codes = nn.ModuleList(nn.Embedding(n, d) for n in COLUMNS)
        for e in self.codes:
            nn.init.normal_(e.weight, std=0.1)
        self.blocks = nn.ModuleList(Layer(cfg) for _ in range(cfg.layers))
        self.size = nn.Sequential(nn.Linear(9, d), nn.GELU(), nn.Linear(d, d))
        self.norm = nn.LayerNorm(d)
        self.readout = nn.Sequential(
            nn.Linear(3 * d, d), nn.GELU(), nn.Linear(d, len(BUDGETS) + 1)
        )
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x, sizes):
        x = x.int()
        keep = x[:, :, 0] != 0
        mask = keep[:, None, None, :]
        hidden = self.codes[0](x[:, :, 0])
        for j in range(1, len(COLUMNS)):
            hidden = hidden + self.codes[j](x[:, :, j])
        hidden = self.drop(hidden)
        for block in self.blocks:
            hidden = block(hidden, mask)
        hidden = self.norm(hidden)
        mean = (hidden * keep.unsqueeze(-1)).sum(1) / keep.sum(1, keepdim=True)
        size = self.size(sizes.float().log1p())
        return self.readout(torch.cat((hidden[:, 0], mean, size), dim=1))

    def export(self):
        return dict(
            spec=SPEC,
            budgets=BUDGETS,
            config=asdict(self.config),
            weights=self.state_dict(),
        )


def restore(path, device):
    saved = torch.load(path, weights_only=True, map_location="cpu")
    if saved["spec"] != SPEC or saved["budgets"] != BUDGETS:
        raise ValueError("incompatible routing model")
    model = Cost(Config(**saved["config"]))
    model.load_state_dict(saved["weights"])
    return model.to(device).eval()


def losses(logits, cost, thresholds):
    # A proper score on cost bins plus a Brier score at every resource level.
    target = torch.bucketize(cost.contiguous(), thresholds)
    p = logits.float().softmax(-1).cumsum(-1)[:, :-1]
    success = cost[:, None] <= thresholds
    brier = (p - success.float()).square()
    ce = F.cross_entropy(logits.float(), target)
    return ce + 1.6 * brier.mean(), ce, brier


def train(a):
    torch.manual_seed(a.seed)
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    device = torch.device(a.device)
    gpu = device.type == "cuda"
    sets = [
        (torch.from_numpy(x).to(device), torch.from_numpy(y).to(device))
        for x, y in arrays(a.root, a.data)
    ]
    net = Cost(Config(a.width, a.heads, a.layers, a.dropout)).to(device)
    opt = torch.optim.AdamW(
        net.parameters(), betas=(0.9, 0.96), weight_decay=0.03, lr=a.lr, fused=gpu
    )
    folders = a.root / "models" / a.name
    folders.mkdir(parents=True, exist_ok=False)
    info = {
        "config": asdict(net.config),
        "seed": a.seed,
        "lr": a.lr,
        "updates": a.steps,
        "warmup": a.warmup,
        "torch": str(torch.__version__),
        "batch": a.batch,
        "labels": checksum(a.root / "packs" / a.data / "manifest.json"),
        "device": torch.cuda.get_device_name(device) if gpu else "cpu",
        "params": sum(p.numel() for p in net.parameters()),
        "trace": [],
    }
    save(folders / "plan.json", info)
    thresholds = torch.tensor(BUDGETS, device=device)
    i32 = BUDGETS.index(32)
    start = perf_counter()
    meter = torch.zeros(4, device=device)
    iterator = iter(())
    print(info, flush=True)
    for i in range(a.steps):
        pair = next(iterator, None)
        if pair is None:
            iterator = minibatches(sets, a.batch, True)
            pair = next(iterator)
        x, y = pair
        rename(x)
        opt.param_groups[0]["lr"] = a.lr * lr_factor(i, a.steps, a.warmup)
        opt.zero_grad(set_to_none=True)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=gpu):
            logits = net(x, y[:, 1:])
        loss, ce, brier = losses(logits, y[:, 0], thresholds)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        with torch.no_grad():
            meter[:3] += torch.stack(
                [ce * len(x), brier[:, i32].sum(), brier[:, -1].sum()]
            )
            meter[-1] += len(x)
        if (i + 1) % 500 == 0 or i + 1 == a.steps:
            ce, b32, b128, n = meter.tolist()
            row = dict(
                step=i + 1,
                n=int(n),
                ce=round(ce / n, 6),
                brier32=round(b32 / n, 6),
                brier128=round(b128 / n, 6),
                seconds=round(perf_counter() - start, 2),
            )
            info["trace"].append(row)
            save(folders / "progress.json", info)
            print(row, flush=True)
            meter.zero_()
    torch.save(net.export(), folders / "last.pt")
    info["weights"] = checksum(folders / "last.pt")
    info["seconds"] = round(perf_counter() - start, 2)
    save(folders / "results.json", info)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("data")
    p.add_argument("name")
    p.add_argument("--device", default="cuda")
    p.add_argument("--width", type=int, default=128)
    p.add_argument("--heads", type=int, default=4)
    p.add_argument("--layers", type=int, default=4)
    p.add_argument("--dropout", type=float, default=0.09)
    p.add_argument("--batch", type=int, default=768)
    p.add_argument("--lr", type=float, default=0.0008)
    p.add_argument("--seed", type=int, default=71255)
    p.add_argument("--steps", type=int, default=7000)
    p.add_argument("--warmup", type=int, default=380)
    train(p.parse_args())
