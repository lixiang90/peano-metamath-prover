"""Fit one shared, randomly initialized model for all tasks of one theory.

Minibatches mix three kinds of data: four-way causal games, per-target
rule effects, and observed proof actions. A single encoder and a common
pair scorer are used at proposal time and by the search harness.
"""

import argparse
import os

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
from dataclasses import asdict, dataclass
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from .dataset import load_arrays, save_npz
from .features import PAIR_DIM
from .ledger import checksum, guard, stop, write
from .signals import NITEM, NPAIR, crossfit


@dataclass(frozen=True)
class Recipe:
    seed: int = 413875
    steps: int = 1600
    width: int = 64
    slates: int = 48
    probes: int = 192
    rate: float = 0.0013
    decay: float = 0.016
    dropout: float = 0.095


class Core(nn.Module):
    def __init__(self, spec, x, ctx, y, z, frequencies, prior_avg):
        super().__init__()
        width = spec.width
        self.p = spec.dropout

        def stats(name, a, lower):
            v = a.reshape(-1, a.shape[-1])
            self.register_buffer(name + "_avg", torch.tensor(v.mean(0), dtype=torch.float32))
            self.register_buffer(
                name + "_sd", torch.tensor(np.maximum(v.std(0), lower), dtype=torch.float32)
            )

        stats("input", x, 0.28)
        stats("context", ctx, 0.22)
        stats("item", y, 0.012)
        stats("pair", z, 0.009)
        self.register_buffer("frequency", torch.as_tensor(frequencies, dtype=torch.float32))
        self.register_buffer("prior", torch.as_tensor(prior_avg, dtype=torch.float32))
        self.enc1 = nn.Linear(x.shape[-1], 2 * width)
        self.enc2 = nn.Linear(2 * width, width)
        self.condition = nn.Linear(width + ctx.shape[-1] + NITEM + 2, width)
        self.value = nn.Linear(width, NITEM)
        self.mix = nn.Linear(3 * width + 2 * PAIR_DIM, width)
        self.interaction = nn.Linear(width, NPAIR)
        self.combine = nn.Linear(4 * width + PAIR_DIM, 2 * width)
        self.compare = nn.Linear(2 * width, width)
        self.prediction = nn.Linear(width, 4)
        pairs = list(combinations(range(x.shape[1]), 2))
        self.register_buffer("a", torch.tensor([i for i, j in pairs]))
        self.register_buffer("b", torch.tensor([j for i, j in pairs]))

    def drop(self, x):
        return F.dropout(x, p=self.p, training=self.training)

    def encode(self, x):
        u = ((x - self.input_avg) / self.input_sd).clamp(-5, 5)
        return F.silu(self.enc2(self.drop(F.silu(self.enc1(u)))))

    def game(self, x, ctx, history, edge):
        u = self.encode(x)
        v = ((ctx - self.context_avg) / self.context_sd).clamp(-5, 5)
        prior = history[..., :NITEM]
        forecast = ((prior - self.item_avg) / self.item_sd).clamp(-6, 6)
        count = torch.log1p(history[..., NITEM:]) * 0.35
        h = F.silu(self.condition(torch.cat((u, v, forecast, count), -1)))
        y = prior + self.value(self.drop(h)) * self.item_sd
        left = h[:, self.a]
        right = h[:, self.b]
        forward = edge[:, :, 0]
        backward = edge[:, :, 1]
        pairs = torch.cat(
            (
                left + right,
                (left - right).abs(),
                left * right,
                forward + backward,
                (forward - backward).abs(),
            ),
            -1,
        )
        z = self.pair_avg + self.interaction(self.drop(F.silu(self.mix(pairs)))) * self.pair_sd
        return y, z

    def compare_rules(self, targets, candidates, features, after=None):
        b = self.encode(candidates)
        a = self.encode(targets)[:, None].expand_as(b)
        joint = torch.cat((a, b, a * b, (a - b).abs(), features), -1)
        pre = self.combine(joint)
        if after is not None:
            state = ((after - self.change_avg) / self.change_sd).clamp(-5, 5)
            pre = pre + self.branch(state)
        cross = F.silu(pre)
        return self.prediction(self.drop(F.silu(self.compare(self.drop(cross)))))


def order_loss(predicted, target, scale, valid):
    # Sample pairs within the same generation only. A tie in the returns
    # is not an artificial preference for the first element.
    score = (predicted[:, :, None] - predicted[:, None, :]) / scale
    truth = (target[:, :, None] - target[:, None, :]) / scale
    weight = truth.abs().clamp(max=2) * valid[:, None, None, :]
    return (F.softplus(-score * truth.sign()) * weight).sum() / weight.sum().clamp(min=1)


def loss_game(net, a, ix):
    y, z = net.game(a["x"][ix], a["ctx"][ix], a["history"][ix], a["edge"][ix])
    target = a["y"][ix]
    both = a["z"][ix]
    v = a["valid"][ix]
    valid = v.repeat_interleave(3, -1)
    visible = v.repeat_interleave(2, -1)
    primary = ((((y - target) / net.item_sd) ** 2) * valid[:, None]).mean()
    interactions = ((((z - both) / net.pair_sd) ** 2) * visible[:, None]).mean()

    def total(single, pair):
        return single[:, net.a, ::3] + single[:, net.b, ::3] + pair[:, :, ::2]

    positions = order_loss(y, target, net.item_sd, valid)
    double = order_loss(total(y, z), total(target, both), net.item_sd[::3], v)
    return primary + 0.42 * interactions + 0.17 * positions + 0.12 * double


def learn(data, spec, device, forks=None):
    torch.manual_seed(spec.seed)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.set_float32_matmul_precision("highest")
    # One table for deployment. Every training row gets a table fitted on
    # other histories. All rounds of a trajectory remain in the same fold.
    history, prior, fold = crossfit(data)
    data["history"] = prior
    freq = data["qy"].mean((0, 1))
    weight = np.clip(np.sqrt((1 - freq) / np.maximum(1e-5, freq)), 1, 12)
    net = Core(spec, data["x"], data["ctx"], data["y"], data["z"], weight, history.avg).to(device)
    if forks is not None:
        valid = forks["options"] >= 0
        values = forks["changes"][valid]
        net.register_buffer("change_avg", torch.as_tensor(values.mean(0), device=device))
        net.register_buffer("change_sd", torch.as_tensor(np.maximum(values.std(0), 0.1), device=device))
        net.branch = nn.Linear(values.shape[-1], 2 * spec.width, bias=False).to(device)
        f = {
            name: torch.as_tensor(
                forks[name], device=device, dtype=torch.int64 if name == "options" else torch.float32
            )
            for name in ("goals", "values", "relations", "changes", "options")
        }
        nf = len(f["goals"])
        if not nf:
            raise ValueError("no legal alternatives")
    skip = {"tag", "shape", "short", "cost", "count", "wins", "u", "qt", "seed", "ag"}
    a = {
        k: torch.as_tensor(
            v, dtype=torch.int64 if v.dtype.kind in ("u", "i") else torch.float32, device=device
        )
        for k, v in data.items()
        if k not in skip
    }
    n = len(a["x"])
    nq = len(a["qx"])
    na = len(a["aq"])
    if min(n, nq, na) == 0:
        raise ValueError("empty task")
    opt = torch.optim.AdamW(net.parameters(), lr=spec.rate, weight_decay=spec.decay)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, spec.steps, eta_min=0.08 * spec.rate)
    losses = []
    log = []
    steps = spec.steps
    started = perf_counter()
    net.train()
    for step in range(steps):
        if step % 20 == 0:
            stop()
        selected = torch.randint(n, (spec.slates,), device=device)
        q = torch.randint(nq, (spec.probes,), device=device)
        p = torch.randint(na, (spec.probes,), device=device)
        opt.zero_grad(set_to_none=True)
        primary = loss_game(net, a, selected)
        estimate = net.compare_rules(a["qx"][q], a["x"][a["qi"][q]], a["qr"][q])
        local = F.binary_cross_entropy_with_logits(
            estimate[:, :, :3], a["qy"][q], pos_weight=net.frequency
        )
        moves = a["am"][p]
        action = net.compare_rules(a["aq"][p], a["av"][moves.clamp(min=0)], a["ar"][p])[:, :, 3]
        action = action.masked_fill(moves < 0, -1e4)
        rank = F.cross_entropy(action, torch.zeros(len(p), dtype=torch.long, device=device))
        if forks is not None:
            t = torch.randint(nf, (spec.probes,), device=device)
            moves = f["options"][t]
            score = net.compare_rules(
                f["goals"][t], f["values"][moves.clamp(min=0)], f["relations"][t], f["changes"][t]
            )[:, :, 3]
            score = score.masked_fill(moves < 0, -1e4)
            branches = F.cross_entropy(score, torch.zeros(len(t), dtype=torch.long, device=device))
            loss = primary + 1.4 * local + 0.12 * rank + 0.65 * branches
        else:
            loss = primary + 1.4 * local + 0.45 * rank
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 2.0)
        opt.step()
        schedule.step()
        pieces = [primary.detach(), local.detach(), rank.detach()]
        if forks is not None:
            pieces.append(branches.detach())
        losses.append(torch.stack(pieces))
        if (step + 1) % 100 == 0 or step + 1 == steps:
            current = torch.stack(losses).mean(0).cpu().tolist()
            if not np.isfinite(current).all():
                raise ValueError("nonfinite training loss")
            losses.clear()
            log.append([step + 1, *current])
    end = perf_counter()
    net.eval()
    values = {n: w.detach().cpu().numpy() for n, w in net.state_dict().items()}
    return (
        net,
        values,
        history,
        dict(
            history=log,
            seconds=end - started,
            params=sum(p.numel() for p in net.parameters()),
            positive=freq.tolist(),
            crossfit=np.bincount(fold).tolist(),
            device=str(device),
            torch=str(torch.__version__),
        ),
    )


def validate_export(net, arrays, data, device):
    from .predict import Portable

    runtime = Portable(arrays)
    count = min(16, len(data["x"]))
    qcount = min(256, len(data["qx"]))
    values = {k: data[k][:count] for k in ("x", "ctx", "history", "edge")}

    def tensor(v):
        return torch.as_tensor(v, device=device)

    query = (data["qx"][:qcount], data["x"][data["qi"][:qcount]], data["qr"][:qcount])
    with torch.no_grad():
        item, pair = net.game(*(tensor(v) for v in values.values()))
        pred = net.compare_rules(*map(tensor, query))
    single, edge = runtime.game(*values.values())
    decision = runtime.compare(*query)
    errors = [
        float(np.max(np.abs(v.detach().cpu().numpy() - w)))
        for v, w in ((item, single), (pair, edge), (pred, decision))
    ]
    if max(errors) > 2e-4:
        raise ValueError(f"different exported model {errors}")
    return errors


def train(path, out, recipe, device, pilot=False):
    report, arrays = load_arrays(path, require=not pilot)
    if (out / "model.json").exists():
        raise ValueError("new output directory required")
    net, weights, history, metrics = learn(arrays, recipe, device)
    metrics["export_error"] = validate_export(net, weights, arrays, device)
    out.mkdir(parents=True, exist_ok=True)
    save_npz(out / "weights.npz", weights)
    write(out / "rates.json.gz", history.public())
    data = dict(
        recipe=asdict(recipe),
        source=checksum(path / "summary.json"),
        base=report["base"],
        theory=report["system"],
        pilot=pilot,
        table=checksum(out / "rates.json.gz"),
        weights=checksum(out / "weights.npz"),
        support=len(history.entries),
        **metrics,
    )
    write(out / "model.json", data)
    print(
        data["theory"],
        metrics["params"],
        round(metrics["seconds"], 2),
        metrics["export_error"],
        metrics["history"][-1],
        data["weights"],
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--steps", type=int, default=Recipe.steps)
    p.add_argument("--seed", type=int, default=Recipe.seed)
    p.add_argument("--device", default="cuda")
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--resume", action="store_true")
    a = p.parse_args()
    guard(a.source, a.out)
    for name in a.names:
        stop(a.out)
        if a.resume and (a.out / name / "model.json").is_file():
            from .predict import Portable

            _, _, data = Portable.load(a.out / name, allow_pilot=a.pilot)
            if data["source"] != checksum(a.source / name / "summary.json") or data["recipe"] != asdict(
                Recipe(steps=a.steps, seed=a.seed)
            ):
                raise ValueError("wrong previous model")
            continue
        train(a.source / name, a.out / name, Recipe(steps=a.steps, seed=a.seed), a.device, a.pilot)
