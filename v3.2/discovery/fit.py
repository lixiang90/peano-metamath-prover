"""From-scratch paired training. Input tables contain no previous model assets."""

import argparse
from dataclasses import asdict
from hashlib import sha256
from math import cos, pi
from pathlib import Path
import os
from time import perf_counter

import numpy as np
import torch
from .network import Config, Policy, criterion, prepare
from .records import check_time, guard, checksum, read, write


def tensors(path, device):
    meta = read(path / "table.json")
    file = path / "table.npz"
    if checksum(file) != meta["sha"]:
        raise ValueError("table changed")
    with np.load(file, allow_pickle=False) as item:
        return prepare(item, device), meta


def fingerprint(model):
    h = sha256()
    for k, t in model.state_dict().items():
        h.update(k.encode())
        h.update(t.detach().cpu().numpy().tobytes())
    return h.hexdigest()


def save(path, model, step, meta, *, full=None):
    data = dict(
        config=asdict(model.config), step=step, weights=model.state_dict(), codec=meta["codec"]
    )
    if full is not None:
        data.update(full)
    temp = path.with_suffix(".partial")
    torch.save(data, temp)
    os.replace(temp, path)
    return dict(step=step, sha256=checksum(path), hash=fingerprint(model))


def update(model, t, idx, device, mix):
    with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device.type == "cuda"):
        pred = model(t["x"][idx], t["a"][idx], t["f"][idx], t["valid"][idx], t["schema"])
        return criterion(pred, t["pi"][idx], t["v"][idx], t["cost"][idx], mix)


@torch.inference_mode()
def evaluate(model, table, device):
    model.eval()
    n = table["x"].shape[0]
    measures = torch.zeros(3, device=device)
    for i in range(0, n, 128):
        _, r = update(model, table, slice(i, i + 128), device, 0)
        measures += r * min(128, n - i)
    loss, _, accuracy = (measures / n).tolist()
    return dict(loss=round(loss, 6), first=round(accuracy, 6), n=n)


def learning_rate(step, total, peak):
    warm = min(240, max(1, total // 8))
    if step <= warm:
        return peak * step / warm
    q = (step - warm) / (total - warm)
    return peak * (0.1 + 0.9 * (1 + cos(pi * q)) * 0.5)


def fit(a):
    device = torch.device(a.device)
    gpu = device.type == "cuda"
    torch.set_num_threads(2)
    if gpu:
        if not torch.cuda.is_bf16_supported():
            raise RuntimeError("requires BF16")
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.cuda.reset_peak_memory_stats()
    # No model or training data can be imported other than these tables.
    guard(*[p / name for p in [*a.train, a.dev] for name in ["table.json", "table.npz"]], a.out)
    start = perf_counter()
    check_time()
    a.out.mkdir(parents=True, exist_ok=a.round > 1)
    banks = [tensors(p, device) for p in a.train]
    dev, info = tensors(a.dev, device)
    for t, m in banks:
        if m["codec"] != info["codec"] or m["library"] != info["library"]:
            raise ValueError("training and development snapshots differ")
    if a.steps % len(banks):
        raise ValueError("uneven curriculum")
    torch.manual_seed(a.seed)
    model = Policy(Config(info["vocab"], a.width, a.layers, a.heads, a.dropout)).to(device)
    opt = torch.optim.AdamW(
        model.parameters(), lr=a.lr, weight_decay=0.04, betas=(0.9, 0.97), fused=gpu
    )
    log = dict(
        args=vars(a) | dict(train=list(map(str, a.train)), out=str(a.out), dev=str(a.dev)),
        initial=fingerprint(model),
        parameters=sum(p.numel() for p in model.parameters()),
        device=torch.cuda.get_device_name() if gpu else "cpu",
        version=str(torch.__version__),
        training=[m["sha"] for _, m in banks],
        dev=info["sha"],
        history=[],
        elapsed=0,
    )
    print("new", log["initial"][:16], log["parameters"], log["device"], flush=True)
    best = float("inf")
    report = torch.zeros(3, device=device)
    count = 0
    start_step = 0
    prior_time = 0
    end_step = a.steps
    if a.round:
        if len(banks) != 1 or a.steps % 4:
            raise ValueError("four equal rounds, one input per invocation")
        start_step = (a.round - 1) * (a.steps // 4)
        end_step = start_step + a.steps // 4
        if start_step:
            prev = read(a.out / "progress.json")
            latest = a.out / "latest.pt"
            if (
                prev["initial"] != log["initial"]
                or prev["latest"]["step"] != start_step
                or prev["dev"] != log["dev"]
                or prev["latest"]["sha256"] != checksum(latest)
            ):
                raise ValueError("wrong trajectory or checkpoint")
            for k in log["args"]:
                if k not in ("train", "round") and prev["args"][k] != log["args"][k]:
                    raise ValueError("hyperparameters changed")
            state = torch.load(latest, weights_only=True, map_location="cpu")
            model.load_state_dict(state["weights"])
            opt.load_state_dict(state["optimizer"])
            torch.set_rng_state(state["cpu"])
            if gpu:
                torch.cuda.set_rng_state(state["gpu"])
            prev["args"]["round"] = a.round
            prev["args"]["train"] += log["args"]["train"]
            prev["training"] += log["training"]
            log = prev
            prior_time = log["elapsed"]
            best = min(item["val"]["loss"] for item in log["history"])
            print("continue", start_step, fingerprint(model)[:16], flush=True)
    for step in range(start_step + 1, end_step + 1):
        if step % 25 == 1:
            check_time(a.out)
        t, meta = banks[(step - 1) * len(banks) // a.steps]
        model.train()
        idx = torch.randint(t["x"].shape[0], (a.batch,), device=device)
        for group in opt.param_groups:
            group["lr"] = learning_rate(step, a.steps, a.lr)
        opt.zero_grad(set_to_none=True)
        loss, stats = update(model, t, idx, device, a.aux)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        report += stats
        count += 1
        if step in (1, 100, a.steps) or step % a.every == 0:
            val = evaluate(model, dev, device)
            train = (report / count).tolist()
            report.zero_()
            count = 0
            if not np.isfinite(train).all() or not np.isfinite(val["loss"]):
                raise ArithmeticError("nonfinite training")
            if val["loss"] < best:
                best = val["loss"]
                log["best"] = save(a.out / "best.pt", model, step, meta)
            log["elapsed"] = round(prior_time + perf_counter() - start, 2)
            log["history"].append(dict(step=step, val=val, train=train, elapsed=log["elapsed"]))
            print(
                step,
                "val",
                val["loss"],
                val["first"],
                "train",
                round(train[2], 4),
                log["elapsed"],
                flush=True,
            )
            if step % a.save_every == 0 or step == a.steps:
                log["latest"] = save(
                    a.out / "latest.pt",
                    model,
                    step,
                    meta,
                    full=dict(
                        optimizer=opt.state_dict(),
                        cpu=torch.get_rng_state(),
                        gpu=torch.cuda.get_rng_state() if gpu else None,
                    ),
                )
            write(a.out / "progress.json", log)
    log["memory_MiB"] = round(torch.cuda.max_memory_allocated() / 2**20, 1) if gpu else None
    if end_step == a.steps:
        write(a.out / "run.json", log)
    print("selected", log["best"]["step"], log["elapsed"], log["memory_MiB"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("dev", type=Path)
    p.add_argument("train", type=Path, nargs="+")
    p.add_argument("--round", type=int, choices=(0, 1, 2, 3, 4), default=0)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--steps", type=int, default=4000)
    p.add_argument("--batch", type=int, default=64)
    p.add_argument("--width", type=int, default=128)
    p.add_argument("--layers", type=int, default=3)
    p.add_argument("--heads", type=int, default=4)
    p.add_argument("--dropout", type=float, default=0.06)
    p.add_argument("--lr", type=float, default=0.00065)
    p.add_argument("--aux", type=float, default=0.35)
    p.add_argument("--every", type=int, default=250)
    p.add_argument("--save-every", type=int, default=1000)
    p.add_argument("--device", choices=["cuda", "cpu"], default="cuda")
    fit(p.parse_args())
