"""Fit a single anonymous action model to random proof graphs from every system."""

from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from evolution.dataset import save_npz
from evolution.ledger import checksum, read, stop, write

from .common import isolated, require
from .policy import Policy


class Core(nn.Module):
    def __init__(self, cfg, data):
        super().__init__()
        w = cfg["width"]
        self.dropout = nn.Dropout(cfg["dropout"])
        for name, x, floor in (
            ("input", data["goals"], 0.28),
            ("change", data["changes"][data["options"] >= 0], 0.16),
        ):
            self.register_buffer(name + "_avg", x.mean(0))
            self.register_buffer(name + "_sd", x.std(0, unbiased=False).clamp(min=floor))
        self.enc1 = nn.Linear(data["goals"].shape[-1], w * 2)
        self.enc2 = nn.Linear(w * 2, w)
        self.combine = nn.Linear(4 * w + data["relations"].shape[-1], 2 * w)
        self.branch = nn.Linear(data["changes"].shape[-1], 2 * w, bias=False)
        self.compare = nn.Linear(2 * w, w)
        self.prediction = nn.Linear(w, 1)

    def encode(self, x):
        u = ((x - self.input_avg) / self.input_sd).clamp(-5, 5)
        return F.silu(self.enc2(self.dropout(F.silu(self.enc1(u)))))

    def forward(self, q, a, edge, delta):
        x, y = self.encode(q)[:, None], self.encode(a)
        pair = torch.cat((x.expand_as(y), y, x * y, (x - y).abs(), edge), -1)
        v = ((delta - self.change_avg) / self.change_sd).clamp(-5, 5)
        j = F.silu(self.combine(pair) + self.branch(v))
        return self.prediction(self.dropout(F.silu(self.compare(j))))[..., 0]


def configure(seed, device):
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    torch.set_num_threads(1)
    if device.startswith("cuda"):
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False


def merged(folder, names, hold, device):
    rows = {k: [] for k in ("options", "goals", "values", "changes", "relations", "seeds")}
    counts, cursor = {}, 0
    for n in names:
        stop()
        note = require(folder, n)
        with np.load(folder / n / "decisions.npz", allow_pickle=False) as f:
            for k in rows:
                x = f[k]
                if k == "options":
                    x = np.where(x < 0, x, x + cursor)
                rows[k].append(x)
        cursor += len(rows["values"][-1])
        if len(rows["goals"][-1]) != note["counts"]["rows"]:
            raise ValueError("missing decision rows")
        counts[n] = int((rows["seeds"][-1] < hold).sum())
    # Split by entire generation batches before calculating normalization.
    split = np.concatenate(rows.pop("seeds")) < hold
    if not split.any() or split.all():
        raise ValueError("training and internal diagnostic sets must be nonempty")
    data = {}
    for k in list(rows):
        data[k] = torch.as_tensor(np.concatenate(rows.pop(k)), device=device)
    pools = []
    for mask in (split, ~split):
        idx = torch.as_tensor(np.flatnonzero(mask), device=device)
        pools.append({k: v if k == "values" else v[idx] for k, v in data.items()})
    return *pools, counts


def draw(x, idx):
    actions = x["options"][idx].long()
    return (
        x["goals"][idx],
        x["values"][actions.clamp(min=0)],
        x["relations"][idx],
        x["changes"][idx],
    ), actions < 0


@torch.no_grad()
def metrics(net, data):
    net.eval()
    values = []
    for start in range(0, len(data["goals"]), 1024):
        args, missing = draw(data, slice(start, start + 1024))
        scores = net(*args).masked_fill(missing, -1e5)
        positive = scores[:, 0, None]
        wins = (scores > positive).sum(1)
        ties = (scores == positive).sum(1)
        rank1 = (wins == 0).float() / ties
        chance = 1.0 / (~missing).sum(1)
        nll = -F.log_softmax(scores, dim=1)[:, 0]
        values.append(torch.stack((rank1, chance, nll), 1))
    return dict(zip(("first", "chance", "loss"), torch.cat(values).mean(0).tolist()))


def fit(source, cfg, device):
    configure(cfg["seed"], device)
    names = list(read(source / "plan.json")["origins"])
    train, test, counts = merged(source, names, cfg["hold_from"], device)
    net = Core(cfg, train).to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=cfg["rate"], weight_decay=cfg["weight_decay"])
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=cfg["rate"], total_steps=cfg["steps"], pct_start=0.10
    )
    history = []
    timer = perf_counter()
    n = len(train["goals"])
    log_every = max(1, cfg["steps"] // 10)
    y = torch.zeros(cfg["batch"], dtype=torch.long, device=device)
    for step in range(1, cfg["steps"] + 1):
        if step % 32 == 1:
            stop()
        idx = torch.randint(n, (cfg["batch"],), device=device)
        args, mask = draw(train, idx)
        opt.zero_grad(set_to_none=True)
        loss = F.cross_entropy(net(*args).masked_fill(mask, -1e5), y)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 2.0)
        opt.step()
        schedule.step()
        if step % log_every == 0 or step == cfg["steps"]:
            history.append([step, float(loss.detach())])
            print(step, f"loss {history[-1][1]:.4f} elapsed {perf_counter() - timer:.1f}", flush=True)
    result = metrics(net, test)
    arrays = {k: v.detach().cpu().numpy() for k, v in net.state_dict().items()}
    args, _ = draw(test, slice(0, 512))
    model = Policy(arrays)
    x, a, r, d = [arg.cpu().numpy() for arg in args]
    portable = model.scores(model.encode(x), model.encode(a), r, d)
    err = float(np.max(np.abs(portable - net(*args).detach().cpu().numpy())))
    if not err < 0.0003:
        raise ArithmeticError("training and CPU inference disagree")
    report = dict(
        initialization="random",
        config=cfg,
        counts=counts,
        training_rows=n,
        diagnostics=len(test["goals"]),
        diagnostic=result,
        export_error=err,
        train_seconds=perf_counter() - timer,
        history=history,
        parameters=sum(p.numel() for p in net.parameters()),
        torch=str(torch.__version__),
        device=device,
        hardware=torch.cuda.get_device_name() if device.startswith("cuda") else device,
        gpu_peak=torch.cuda.max_memory_allocated() if device.startswith("cuda") else None,
    )
    return arrays, report


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("source", type=Path)
    p.add_argument("config", type=Path)
    p.add_argument("--device", default="cuda")
    a = p.parse_args()
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    isolated([a.source, a.config, a.out], None)
    cfg = read(a.config)
    data, info = fit(a.source, cfg, a.device)
    file = a.out / "weights.npz"
    save_npz(file, data)
    info.update(weights=checksum(file), source=checksum(a.source / "complete.json"))
    write(a.out / "model.json", info)
    print(info["parameters"], info["training_rows"], info["diagnostic"], info["export_error"])
