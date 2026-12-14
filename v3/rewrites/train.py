"""Matched-update training for the arithmetic policy and its distance head."""

import argparse
import json
import math
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

import torch
from torch.nn import functional as F

from v3.generic.study import save
from v3.reuse.assets import checksum
from v3.scale.train import lr_factor

from .network import Config, Policy, load_policy
from .pack import arrays


def tensors(root, tag, role, device):
    return [
        (torch.from_numpy(x).to(device), torch.from_numpy(y).to(device))
        for x, y in arrays(root, tag, role)
    ]


def minibatches(data, size, train):
    batches = []
    for x, y in data:
        indices = (
            torch.randperm(len(x), device=x.device)
            if train
            else torch.arange(len(x), device=x.device)
        )
        batches.extend((x, y, idx) for idx in indices.split(size))
    for i in torch.randperm(len(batches)).tolist() if train else range(len(batches)):
        x, y, idx = batches[i]
        yield x.index_select(0, idx), y.index_select(0, idx)


def rename(x):
    # Fresh variable permutations preserve structure, all masks and labels.
    n = len(x)
    slots = torch.rand((n, 16), device=x.device).argsort(dim=1) + 8
    ids = torch.cat((torch.arange(8, device=x.device).expand(n, -1), slots), 1)
    x[:, :, 0] = ids.gather(1, x[:, :, 0].long())


class Meter:
    def __init__(self, device):
        self.total = torch.zeros(7, device=device, dtype=torch.float64)

    def measure(self, probs, value, y, policy, distance):
        with torch.no_grad():
            top = probs.argmax(-1)
            correct = top == y[:, 0]
            n = len(y)
            self.total += torch.stack(
                [
                    policy.detach() * n,
                    distance.detach() * n,
                    correct.sum(),
                    (top % 10 == y[:, 0] % 10).sum(),
                    (value.float().clamp(-1, 5).expm1() - y[:, 1]).abs().sum(),
                    (1.0 / (probs > -9000).sum(-1)).sum(),
                    torch.ones_like(top).sum(),
                ]
            )

    def stats(self):
        p, d, acc, op, err, baseline, n = self.total.tolist()
        if not math.isfinite(p + d):
            raise ValueError("non-finite metric")
        return {
            "policy": round(p / n, 6),
            "distance": round(d / n, 6),
            "accuracy": round(acc / n, 6),
            "law": round(op / n, 6),
            "mae": round(err / n, 6),
            "random": round(baseline / n, 6),
            "n": int(n),
        }


def forward(net, x, y, stats, weight, mix=False):
    if mix:
        rename(x)
    with torch.autocast("cuda", dtype=torch.bfloat16, enabled=x.is_cuda):
        logits, value = net(x)
        policy = F.cross_entropy(logits, y[:, 0].long())
        regression = F.smooth_l1_loss(value.float(), y[:, 1].float().log1p())
        loss = policy + weight * regression
    stats.measure(logits, value, y, policy, regression)
    return loss


@torch.inference_mode()
def validate(net, data, size):
    net.eval()
    meter = Meter(data[0][0].device)
    for x, y in minibatches(data, size, False):
        forward(net, x, y, meter, 0)
    net.train()
    return meter.stats()


def train(a):
    torch.manual_seed(a.seed)
    torch.set_float32_matmul_precision("high")
    torch.set_num_threads(2)
    device = torch.device(a.device)
    cuda = device.type == "cuda"
    gpu = torch.cuda.get_device_name(device) if cuda else "cpu"
    if len(set([a.data, *a.extra])) != 1 + len(a.extra):
        raise ValueError("duplicated training pack")
    training = tensors(a.root, a.data, "train", device)
    for tag in a.extra:
        training.extend(tensors(a.root, tag, "train", device))
    dev = tensors(a.root, "monitor", "dev", device)
    cfg = Config(
        a.width,
        a.heads,
        a.layers,
        a.dropout,
        positional=a.positional,
        children=a.children,
    )
    model = Policy(cfg).to(device)
    if a.initial:
        parent = load_policy(a.initial, device)
        if a.children and not parent.config.children:
            missing, unexpected = model.load_state_dict(
                parent.state_dict(), strict=False
            )
            if unexpected or set(missing) != {
                "operands." + k for k in model.operands.state_dict()
            }:
                raise ValueError("only the operand messages may be new")
        else:
            model.load_state_dict(parent.state_dict())
        del parent
    out = a.root / "models" / a.name
    out.mkdir(parents=True, exist_ok=False)
    updates = a.updates
    warmup = min(a.warmup, updates // 5)
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=a.lr, betas=(0.9, 0.96), weight_decay=0.03, fused=cuda
    )
    manifest = {
        "torch": str(torch.__version__),
        "device": gpu,
        "data": a.data,
        "pack": checksum(a.root / "packs" / a.data / "manifest.json"),
        "extra": {
            tag: checksum(a.root / "packs" / tag / "manifest.json") for tag in a.extra
        },
        "dev": checksum(a.root / "packs" / "monitor" / "manifest.json"),
        "initial": checksum(a.initial) if a.initial else None,
        "seed": a.seed,
        "config": asdict(cfg),
        "updates": updates,
        "batch": a.batch,
        "warmup": warmup,
        "lr": a.lr,
        "mix": a.mix,
        "value": a.value,
        "params": sum(p.numel() for p in model.parameters()),
        "examples": sum(len(x) for x, _ in training),
        "trace": [],
    }
    save(out / "plan.json", manifest)
    print(
        gpu,
        manifest["params"],
        "parameters",
        manifest["examples"],
        "examples",
        flush=True,
    )
    stats = Meter(device)
    batch_iter = iter(())
    start = perf_counter()
    best = float("inf")
    model.train()
    for i in range(updates):
        batch = next(batch_iter, None)
        if batch is None:
            batch_iter = minibatches(training, a.batch, True)
            batch = next(batch_iter)
        optimizer.param_groups[0]["lr"] = a.lr * lr_factor(i, updates, warmup)
        optimizer.zero_grad(set_to_none=True)
        loss = forward(model, *batch, stats, a.value, a.mix)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        step = i + 1
        if step % a.every and step != updates:
            continue
        score = validate(model, dev, a.batch)
        row = {
            "step": step,
            "train": stats.stats(),
            "dev": score,
            "seconds": round(perf_counter() - start, 2),
        }
        if score["policy"] < best:
            best = score["policy"]
            manifest["best"] = step
            tmp = out / "saving.pt"
            torch.save(model.export(), tmp)
            tmp.replace(out / "best.pt")
        if step in a.keep:
            torch.save(model.export(), out / f"step{step}.pt")
        manifest["trace"].append(row)
        save(out / "progress.json", manifest)
        print(json.dumps(row), flush=True)
        stats = Meter(device)
    torch.save(model.export(), out / "last.pt")
    manifest["seconds"] = round(perf_counter() - start, 2)
    manifest["peak_allocated_mib"] = (
        round(torch.cuda.max_memory_allocated(device) / 2**20) if cuda else 0
    )
    manifest["weights"] = {k: checksum(out / (k + ".pt")) for k in ("best", "last")}
    save(out / "results.json", manifest)
    print("done", a.name, manifest["best"], manifest["seconds"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("data")
    p.add_argument("name")
    p.add_argument("--extra", nargs="*", default=[])
    p.add_argument("--width", type=int, default=192)
    p.add_argument("--heads", type=int, default=3)
    p.add_argument("--layers", type=int, default=6)
    p.add_argument("--lr", type=float, default=0.0007)
    p.add_argument("--dropout", type=float, default=0.12)
    p.add_argument("--value", type=float, default=0.35)
    p.add_argument("--seed", type=int, default=71249)
    p.add_argument("--warmup", type=int, default=900)
    p.add_argument("--updates", type=int, default=16000)
    p.add_argument("--batch", type=int, default=768)
    p.add_argument("--every", type=int, default=1000)
    p.add_argument("--initial", type=Path)
    p.add_argument("--keep", type=int, nargs="*", default=[])
    p.add_argument(
        "--mix", action="store_true", help="permute variable tokens per batch"
    )
    p.add_argument("--positional", action="store_true")
    p.add_argument("--children", action="store_true")
    p.add_argument("--device", default="cuda")
    a = p.parse_args()
    if min(a.every, a.batch, a.updates) < 1 or a.width % a.heads:
        p.error("invalid training schedule or head width")
    train(a)
