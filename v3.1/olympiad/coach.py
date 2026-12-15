"""Fixed-update training for small decision policies. All labels are local."""

import argparse
import math
from pathlib import Path
import random
import time

import torch

from .fit import record, save_model, schedule
from .network import Config
from .residues import fingerprint


def options(description):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("out")
    p.add_argument("--device", default="cuda")
    p.add_argument("--width", type=int, default=160)
    p.add_argument("--layers", type=int, default=4)
    p.add_argument("--heads", type=int, default=4)
    p.add_argument("--dropout", type=float, default=0.05)
    p.add_argument("--lr", type=float, default=0.00055)
    p.add_argument("--batch", type=int, default=512)
    p.add_argument("--steps", type=int, default=20000)
    p.add_argument("--seed", type=int, default=311511)
    p.add_argument("--data-seed", type=int, default=311510)
    p.add_argument("--eval-every", type=int, default=1000)
    p.add_argument("--deadline", type=float, default=1e12)
    return p


def fit(a, task):
    device = torch.device(a.device)
    gpu = device.type == "cuda"
    if gpu and not torch.cuda.is_bf16_supported():
        raise RuntimeError("requires CUDA BF16")
    torch.set_num_threads(2)
    torch.manual_seed(a.seed)
    c = Config(a.width, a.layers, a.heads, a.dropout, features=a.features)
    chooser = random.Random(a.seed)
    start = time.monotonic()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=False)

    def stopping():
        return time.time() >= a.deadline or (out / "STOP").exists()

    log = dict(
        args=vars(a),
        torch=str(torch.__version__),
        start=time.time(),
        history=[],
        device=torch.cuda.get_device_name() if gpu else "cpu",
    )
    print(log, flush=True)
    train, dev = task.data(a)
    log["data"] = dict(
        n=sum(len(x) for x, y in train),
        sha=fingerprint(train),
        validation={name: fingerprint(b) for name, b in dev.items()},
    )
    model = task.model(c).to(device)
    if hasattr(task, "initialize"):
        task.initialize(model, a)
    log["parameters"] = sum(p.numel() for p in model.parameters())
    data = [tuple(torch.as_tensor(z, device=device) for z in batch) for batch in train]
    print(log["data"], log["parameters"], flush=True)
    log["prepare_s"] = round(time.monotonic() - start, 3)
    opt = torch.optim.AdamW(
        model.parameters(), lr=a.lr, weight_decay=0.04, betas=(0.9, 0.97), fused=gpu
    )
    best = None
    stats = torch.zeros(2, device=device)
    since = 0
    for step in range(1, a.steps + 1):
        if step % 64 == 1 and stopping():
            log["interrupted"] = True
            break
        model.train()
        lr = schedule(step, a.steps, a.lr)
        for g in opt.param_groups:
            g["lr"] = lr
        index = chooser.randrange(len(data))
        bx, by = data[index]
        ii = torch.randint(len(bx), (a.batch,), device=device)
        x, y = bx[ii], by[ii]
        opt.zero_grad(set_to_none=True)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=gpu):
            loss, metric = task.loss(model, x, y, a)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        with torch.no_grad():
            stats[0] += loss.detach()
            stats[1] += metric.detach()
            since += 1
        if step in (1, 100, a.steps) or step % a.eval_every == 0:
            model.eval()
            with torch.inference_mode():
                scores = task.evaluate(model, dev, device)
            tr, acc = (stats / since).tolist()
            stats.zero_()
            since = 0
            if not math.isfinite(tr):
                raise ArithmeticError("non-finite loss")
            score = task.criterion(scores["base"])
            if best is None or score > best:
                log["best"] = dict(step=step, sha=save_model(out, model, step))
                best = score
            item = dict(
                step=step,
                loss=round(tr, 6),
                metric=round(acc, 6),
                dev=scores,
                elapsed_s=round(time.monotonic() - start, 3),
            )
            log["history"].append(item)
            log["peak_MiB"] = (
                round(torch.cuda.max_memory_allocated() / 2**20) if gpu else None
            )
            record(out / "progress.json", log)
            print(
                step,
                round(tr, 5),
                round(acc, 4),
                {k: v["first"] for k, v in scores.items()},
                item["elapsed_s"],
                flush=True,
            )
    else:
        log["last"] = dict(step=a.steps, sha=save_model(out, model, a.steps, "last"))
    log["duration_s"] = round(time.monotonic() - start, 3)
    record(out / ("progress.json" if log.get("interrupted") else "run.json"), log)
    print("done", log.get("last"), log["duration_s"], flush=True)
    return log


def restore(cls, checkpoint, device="cpu"):
    blob = torch.load(checkpoint, weights_only=True, map_location=device)
    model = cls(Config(**blob["config"])).to(device)
    model.load_state_dict(blob["weights"])
    return model.eval()
