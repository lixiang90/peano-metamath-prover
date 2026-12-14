"""Mini-batched teacher forcing, with a fixed development set and versioned weights."""

import argparse
from collections import defaultdict
from dataclasses import asdict
import json
import math
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np
import torch
from torch.nn import functional as F

from v3.generic.study import save
from v3.reuse.assets import checksum
from .data import load
from .model import Codec, Config, Policy, PAD, BOS
from .permutation import reorder, SEED
from .ordering import binding_order, rearrange
from .augment import Reshuffle


def lr_factor(step, total, warmup):
    if step < warmup:
        return (step + 1) / warmup
    t = (step - warmup) / max(1, total - warmup - 1)
    return 0.1 + 0.45 * (1 + math.cos(math.pi * t))


def packed(rows, codec, device):
    """Length bucketing accelerates attention without truncating a statement or a proof."""
    groups = defaultdict(list)
    for row in rows:
        x, y = codec.state(row), codec.program(row)
        groups[((len(x) + 31) // 32 * 32, (len(y) + 15) // 16 * 16)].append((x, y))
    packs = []
    for (n, m), group in sorted(groups.items()):
        states = np.zeros((len(group), n, 4), dtype=np.int32)
        targets = np.zeros((len(group), m + 1), dtype=np.int32)
        targets[:, 0] = BOS
        for i, (x, y) in enumerate(group):
            states[i, : len(x)] = x
            targets[i, 1 : len(y) + 1] = y
        packs.append(
            (torch.from_numpy(states).to(device), torch.from_numpy(targets).to(device))
        )
    return packs


def batches(packs, size, randomize=True, augment=None):
    batches = []
    for x, y in packs:
        device = x.device
        idx = (
            torch.randperm(len(x), device=device)
            if randomize
            else torch.arange(len(x), device=device)
        )
        batches.extend((x, y, ix) for ix in idx.split(size))
    for j in (
        torch.randperm(len(batches)).tolist() if randomize else range(len(batches))
    ):
        x, y, take = batches[j]
        inputs = x.index_select(0, take)
        t = y.index_select(0, take)
        if augment is not None:
            inputs, t = augment(inputs, t)
        yield inputs, t[:, :-1], t[:, 1:].long()


def horizon_targets(y):
    # Prefix i ends just before action i. Count that action in the remaining cost.
    mask = y != PAD
    return mask.sum(-1, keepdim=True) - torch.arange(y.size(1), device=y.device)


def run(
    net, packs, size, opt=None, *, args=None, offset=0, total=0, warm=0, augment=None
):
    train = opt is not None
    net.train(train)
    if train and args.freeze:
        net.eval()
        net.remaining.train()
    device = next(net.parameters()).device
    stat = torch.zeros(6, device=device)
    errors = torch.zeros(3, device=device)
    with torch.set_grad_enabled(train):
        for i, (x, p, y) in enumerate(batches(packs, size, train, augment)):
            if train:
                lr = args.lr * lr_factor(offset + i, total, warm)
                opt.param_groups[0]["lr"] = lr
                opt.zero_grad(set_to_none=True)
            with torch.autocast(
                device.type, dtype=torch.bfloat16, enabled=device.type == "cuda"
            ):
                if net.config.horizon:
                    logits, estimate = net(x, p, with_remaining=True)
                else:
                    logits = net(x, p)
                policy_loss = F.cross_entropy(
                    logits.flatten(0, 1), y.flatten(), ignore_index=PAD
                )
            loss = policy_loss
            if net.config.horizon:
                target = horizon_targets(y).clamp_min(0).float()
                valid = y != PAD
                reg = F.smooth_l1_loss(
                    estimate.float(), target.log1p(), reduction="none"
                )
                reg = (reg * valid).sum() / valid.sum()
                if train:
                    loss = reg if args.freeze else policy_loss + args.horizon * reg
                with torch.no_grad():
                    e = (estimate.float().clamp(0, 4.2).expm1() - target).abs()
                    errors += torch.stack(
                        (reg.detach() * valid.sum(), (e * valid).sum(), e[:, 0].sum())
                    )
            if train:
                loss.backward()
                torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
                opt.step()
            with torch.no_grad():
                truth = y != PAD
                hit = logits.argmax(-1) == y
                n = truth.sum()
                stat += torch.stack(
                    [
                        policy_loss.detach() * n,
                        n,
                        (hit & truth).sum(),
                        (hit | ~truth).all(-1).sum(),
                        hit[:, 0].sum(),
                        truth[:, 0].sum(),
                    ]
                )
    loss, n, correct, exact, root, count = stat.tolist()
    if not math.isfinite(loss):
        raise ValueError("non-finite training or eval loss")
    additional = {}
    if net.config.horizon:
        reg, mae, first = errors.tolist()
        if not math.isfinite(reg + mae + first):
            raise ValueError("non-finite step estimates")
        additional = {
            "regression": round(reg / n, 6),
            "mae": round(mae / n, 5),
            "initial_mae": round(first / count, 5),
        }
    return {
        **additional,
        "loss": round(loss / n, 6),
        "token": round(correct / n, 6),
        "exact": round(exact / count, 6),
        "root": round(root / count, 6),
        "tokens": int(n),
        "examples": int(count),
    }


def train(a):
    torch.manual_seed(a.seed)
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    device = torch.device(a.device)
    gpu = torch.cuda.get_device_name() if device.type == "cuda" else "cpu"
    codec = Codec(a.root / "warm")
    print(gpu, "actions", len(codec.actions), flush=True)
    cfg = Config(
        codec.size,
        len(codec.actions),
        a.width,
        a.heads,
        a.enc,
        a.dec,
        a.dropout,
        pointer=a.pointer,
        local_layers=a.local_layers,
        major=a.major,
        horizon=a.horizon > 0,
    )
    net = Policy(cfg)
    if a.initial:
        model = torch.load(a.initial, map_location="cpu", weights_only=True)
        if model["codec"] != codec.spec:
            raise ValueError("incompatible initial weights")
        if cfg.horizon and not model["config"].get("horizon", False):
            missing, unexpected = net.load_state_dict(model["weights"], strict=False)
            if unexpected or set(missing) != {
                "remaining." + k for k in net.remaining.state_dict()
            }:
                raise ValueError("incompatible backbone")
        else:
            net.load_state_dict(model["weights"])
    if a.freeze:
        if not a.initial or not cfg.horizon:
            raise ValueError("freezing needs a trained policy and a new head")
        for name, param in net.named_parameters():
            param.requires_grad_(name.startswith("remaining."))
    net = net.to(device)
    n_params = sum(p.numel() for p in net.parameters())
    folder = a.root / "data"
    held_out = {
        f.name.removesuffix(".public.jsonl") for f in folder.glob("*.public.jsonl")
    }
    if held_out & set(a.sets):
        raise ValueError("evaluation rows cannot be used for training")
    rows = [q for name in a.sets for q in load(folder, name)]
    training_keys = {q["key"] for q in rows}
    if len(training_keys) != len(rows):
        raise ValueError("training sources overlap before augmentation")
    for tag in sorted(held_out):
        if (folder / f"{tag}.jsonl").exists() and any(
            q["key"] in training_keys for q in load(folder, tag)
        ):
            raise ValueError(f"overlap with protected split {tag}")
    del training_keys
    validations = {
        "joint": ["pilot", "composedDev"],
        "extended": ["pilot", "composedDev", "stressDev"],
    }.get(a.dev, [a.dev])
    dev = [q for tag in validations for q in load(folder, tag)]
    if {q["key"] for q in rows} & {q["key"] for q in dev}:
        raise ValueError("development question found in training")
    if a.major:
        from v3.bridges.search import setup

        orders = {}
        for f in ("pa", "k2"):
            _, _, index = setup(a.root / "warm" / f, "expanded")
            orders[f] = {
                r.name: binding_order(r) for rs in index.rules.values() for r in rs
            }
        for batch in (rows, dev):
            for q in batch:
                q["steps"] = rearrange(q["steps"], orders[q["family"]])
    if a.views:
        rng = Random(a.seed + 10000)
        rows = [reorder(q, rng) for q in rows for _ in range(a.views)]
    if a.shuffle_dev:
        dev = [reorder(q, Random(f"{SEED}/{q['id']}")) for q in dev]
    print("tensorizing", len(rows), len(dev), flush=True)
    trainset = packed(rows, codec, device)
    validation = packed(dev, codec, device)
    augment = Reshuffle(codec.symbols, device) if a.online else None
    del rows, dev
    steps = sum(math.ceil(len(x) / a.batch) for x, _ in trainset)
    total = steps * a.epochs
    warm = min(a.warmup, total // 5)
    opt = torch.optim.AdamW(
        (p for p in net.parameters() if p.requires_grad),
        lr=a.lr,
        weight_decay=0.025,
        betas=(0.9, 0.96),
        fused=device.type == "cuda",
    )
    out = a.root / "models" / a.name
    out.mkdir(parents=True, exist_ok=False)
    info = {
        "params": n_params,
        "learned": sum(p.numel() for p in net.parameters() if p.requires_grad),
        "freeze": a.freeze,
        "horizon": a.horizon,
        "config": asdict(cfg),
        "torch": str(torch.__version__),
        "device": gpu,
        "batch": a.batch,
        "seed": a.seed,
        "epochs": a.epochs,
        "steps": total,
        "lr": a.lr,
        "warmup": warm,
        "train": {n: checksum(folder / (n + ".jsonl")) for n in a.sets},
        "development": {
            tag: checksum(folder / (tag + ".jsonl")) for tag in validations
        },
        "initial": checksum(a.initial) if a.initial else None,
        "trace": [],
        "views": a.views,
        "online": a.online,
        "shuffle_dev": a.shuffle_dev,
    }
    save(out / "plan.json", info)
    print("parameters", n_params, "updates", total, flush=True)
    best = float("inf")
    before = perf_counter()
    for epoch in range(1, a.epochs + 1):
        tic = perf_counter()
        t = run(
            net,
            trainset,
            a.batch,
            opt,
            args=a,
            offset=steps * (epoch - 1),
            total=total,
            warm=warm,
            augment=augment,
        )
        d = run(net, validation, a.batch)
        row = {
            "epoch": epoch,
            "steps": steps * epoch,
            "train": t,
            "dev": d,
            "seconds": round(perf_counter() - tic, 2),
        }
        metric = d["regression"] if a.freeze else d["loss"]
        if metric < best:
            best = metric
            temp = out / "saving.pt"
            torch.save(net.export(codec), temp)
            temp.replace(out / "best.pt")
            info["best"] = epoch
        info["trace"].append(row)
        if epoch in a.keep:
            torch.save(net.export(codec), out / f"epoch{epoch}.pt")
        save(out / "progress.json", info)
        print(json.dumps(row), flush=True)
    info["seconds"] = round(perf_counter() - before, 2)
    info["peak_allocated_mib"] = (
        round(torch.cuda.max_memory_allocated() / 2**20) if device.type == "cuda" else 0
    )
    torch.save(net.export(codec), out / "last.pt")
    info["weights"] = {k: checksum(out / (k + ".pt")) for k in ("best", "last")}
    save(out / "results.json", info)
    print(
        "done",
        a.name,
        info["best"],
        info["seconds"],
        info["weights"]["best"],
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("--sets", nargs="+", default=["warm"])
    p.add_argument(
        "--dev",
        choices=["pilot", "validation", "composedDev", "joint", "extended"],
        default="pilot",
    )
    p.add_argument("--device", default="cuda")
    p.add_argument("--initial", type=Path)
    p.add_argument("--seed", type=int, default=41201)
    p.add_argument("--batch", type=int, default=256)
    p.add_argument("--width", type=int, default=256)
    p.add_argument("--heads", type=int, default=4)
    p.add_argument("--enc", type=int, default=4)
    p.add_argument("--dec", type=int, default=3)
    p.add_argument("--warmup", type=int, default=250)
    p.add_argument("--epochs", type=int, default=32)
    p.add_argument("--lr", type=float, default=0.0007)
    p.add_argument("--dropout", type=float, default=0.1)
    p.add_argument("--views", type=int, default=0)
    p.add_argument(
        "--online", action="store_true", help="fresh premise permutations per epoch"
    )
    p.add_argument("--pointer", action="store_true")
    p.add_argument("--major", action="store_true")
    p.add_argument(
        "--horizon", type=float, default=0, help="auxiliary log-remaining loss weight"
    )
    p.add_argument("--freeze", action="store_true", help="train only the new cost head")
    p.add_argument("--local-layers", type=int, default=2)
    p.add_argument("--shuffle-dev", action="store_true")
    p.add_argument("--keep", type=int, nargs="*", default=[])
    train(p.parse_args())
