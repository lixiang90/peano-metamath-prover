"""Train on randomly generated polynomial identities, never on a contest item."""

import argparse
from dataclasses import asdict
import hashlib
import json
import math
import os
from pathlib import Path
import random
import time

import torch
from torch.nn import functional as F

from .combine import LIMIT, check, datasets, digest
from .network import Combine, Config


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def record(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(data, indent=2, allow_nan=False, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    os.replace(tmp, path)


def save_model(folder, model, step, name="best"):
    path = folder / (name + ".pt")
    tmp = folder / (name + ".part")
    torch.save(
        {"weights": model.state_dict(), "config": asdict(model.config), "step": step},
        tmp,
    )
    os.replace(tmp, path)
    return sha(path)


def load_model(path, device="cpu"):
    data = torch.load(path, map_location=device, weights_only=True)
    model = Combine(Config(**data["config"])).to(device)
    model.load_state_dict(data["weights"])
    return model.eval()


@torch.inference_mode()
def evaluate(model, held):
    device = next(model.parameters()).device
    model.eval()
    result = {}
    for name, batches in held.items():
        total = solved = tokens = correct = 0
        loss = 0.0
        for rows, weights in batches:
            for i in range(0, len(rows), 256):
                x = rows[i : i + 256]
                y = weights[i : i + 256]
                out = model(torch.tensor(x, device=device)).float().cpu()
                truth = torch.tensor(y, dtype=torch.long) + LIMIT
                loss += F.cross_entropy(
                    out.flatten(0, 1), truth.flatten(), reduction="sum"
                ).item()
                pred = out.argmax(-1).numpy() - LIMIT
                solved += int(check(x, pred).sum())
                correct += int((pred == y).sum())
                total += len(x)
                tokens += y.size
        result[name] = dict(
            n=total,
            exact=solved,
            accuracy=round(correct / tokens, 6),
            loss=round(loss / tokens, 6),
        )
    return result


def schedule(step, steps, lr):
    warm = min(600, max(1, steps // 12))
    if step <= warm:
        return lr * step / warm
    return lr * (
        0.08 + 0.92 * 0.5 * (1.0 + math.cos(math.pi * (step - warm) / (steps - warm)))
    )


def train(a):
    device = torch.device(a.device)
    gpu = device.type == "cuda"
    if gpu and not torch.cuda.is_bf16_supported():
        raise RuntimeError("requires CUDA BF16")
    torch.set_num_threads(2)
    torch.manual_seed(a.seed)
    chooser = random.Random(a.seed)
    c = Config(a.width, a.layers, a.heads, a.dropout)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    log = dict(
        args=vars(a),
        model=asdict(c),
        torch=str(torch.__version__),
        start=time.time(),
        device=torch.cuda.get_device_name() if gpu else "cpu",
        history=[],
    )
    print(log, flush=True)
    batches, held = datasets(a.data_seed, a.per_shape, hard=a.hard)
    log["data"] = dict(
        examples=sum(len(x) for x, _ in batches),
        sha=digest(batches),
        probes={k: digest(v) for k, v in held.items()},
    )
    data = [
        (
            torch.tensor(x, device=device),
            torch.tensor(w, device=device, dtype=torch.long) + LIMIT,
        )
        for x, w in batches
    ]
    model = Combine(c).to(device)
    log["parameters"] = sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(
        model.parameters(), lr=a.lr, betas=(0.9, 0.97), weight_decay=0.05, fused=gpu
    )
    log["prepare_s"] = round(time.monotonic() - start, 3)
    record(out / "progress.json", log)
    print(log["parameters"], "parameters", log["data"], flush=True)
    best = None
    stats, since = torch.zeros(2, device=device), 0
    for step in range(1, a.steps + 1):
        if step % 64 == 1 and (time.time() >= a.deadline or (out / "STOP").exists()):
            log["interrupted"] = True
            break
        model.train()
        lr = schedule(step, a.steps, a.lr)
        for g in opt.param_groups:
            g["lr"] = lr
        x, y = chooser.choice(data)
        take = torch.randint(len(y), (a.batch,), device=device)
        x, y = x[take], y[take]
        opt.zero_grad(set_to_none=True)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=gpu):
            logits = model(x)
            loss = F.cross_entropy(logits.flatten(0, 1), y.flatten())
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        with torch.no_grad():
            stats[0] += loss.detach()
            stats[1] += (logits.argmax(-1) == y).all(-1).float().mean()
        since += 1
        if step in (1, 100, a.steps) or step % a.eval_every == 0:
            scores = evaluate(model, held)
            tl, ta = (stats / since).tolist()
            stats.zero_()
            since = 0
            item = dict(
                step=step,
                lr=lr,
                loss=round(tl, 6),
                train_accuracy=round(ta, 6),
                dev=scores,
                elapsed_s=round(time.monotonic() - start, 2),
            )
            # Base dev only. No selection on extrapolation or contest questions.
            criterion = (scores["base"]["exact"], -scores["base"]["loss"])
            if best is None or criterion > best:
                best = criterion
                log["best"] = dict(step=step, sha=save_model(out, model, step))
            log["history"].append(item)
            log["peak_MiB"] = (
                round(torch.cuda.max_memory_allocated() / 2**20) if gpu else None
            )
            record(out / "progress.json", log)
            print(
                step,
                f"{tl:.5f}",
                f"{ta:.2%}",
                {k: v["exact"] for k, v in scores.items()},
                item["elapsed_s"],
                flush=True,
            )
    else:
        log["last"] = dict(step=a.steps, sha=save_model(out, model, a.steps, "last"))
    log["duration_s"] = round(time.monotonic() - start, 3)
    record(out / ("progress.json" if log.get("interrupted") else "run.json"), log)
    print("done", log.get("last"), log["duration_s"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out")
    parser.add_argument("--hard", action="store_true")
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--width", type=int, default=128)
    parser.add_argument("--layers", type=int, default=6)
    parser.add_argument("--heads", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--lr", type=float, default=0.0005)
    parser.add_argument("--per-shape", type=int, default=50000)
    parser.add_argument("--batch", type=int, default=384)
    parser.add_argument("--steps", type=int, default=16000)
    parser.add_argument("--seed", type=int, default=311503)
    parser.add_argument("--data-seed", type=int, default=311501)
    parser.add_argument("--eval-every", type=int, default=1000)
    parser.add_argument(
        "--deadline",
        type=float,
        default=1e12,
        help="Unix UTC timestamp at which to stop",
    )
    train(parser.parse_args())
