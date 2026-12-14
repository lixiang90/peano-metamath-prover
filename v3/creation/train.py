"""Paired, fixed-shape training of the existing Decisions formula head."""

import argparse
from hashlib import sha256
from pathlib import Path
from random import Random
from shutil import copyfile
from time import perf_counter
import torch
from torch.nn import functional as F

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records
from v3.rounds.model import Decisions, Codec
from v3.rounds.formula import tensorize
from .data import PLAN as P, HERE


def schedule(size, seed):
    rng = Random(seed)
    values = []
    while len(values) < P["batch"] * P["updates"]:
        values.extend(rng.sample(range(size), size))
    return values[: P["batch"] * P["updates"]]


def fingerprint(net):
    h = sha256()
    for name, t in net.state_dict().items():
        h.update(name.encode())
        h.update(t.detach().cpu().numpy().tobytes())
    return h.hexdigest()


def setup(codec, encoder, seed, device):
    if checksum(encoder) != P["encoder"]:
        raise ValueError("wrong shared encoder")
    torch.manual_seed(seed)
    model = Decisions(len(codec.tok))
    model.load_state_dict(torch.load(encoder, map_location="cpu", weights_only=True))
    model.requires_grad_(False).eval()
    model.attach_decoder(len(codec.tok))
    return model.to(device)


@torch.no_grad()
def cache(model, codec, examples, device):
    n = len(examples)
    xs = torch.zeros(n, P["state_width"], 3, dtype=torch.long)
    targets = torch.full((n, P["formula_width"] + 1), -100, dtype=torch.long)
    boundaries = torch.zeros(n, 2, P["state_width"], dtype=torch.bool)
    for i, r in enumerate(examples):
        x, y, pairs, weight = tensorize(r, codec)
        if weight != 1 or len(x) > xs.shape[1] or len(y) > targets.shape[1]:
            raise ValueError("unequal weight or clipped input")
        xs[i, : len(x)] = x
        targets[i, : len(y)] = y
        for left, right in pairs:
            boundaries[i, 0, left] = True
            boundaries[i, 1, right] = True
    memory, mask = model.encode(xs.to(device))
    return memory, mask, targets.to(device), boundaries.to(device)


def fit_one(model, batch, seed, dest, device):
    start = perf_counter()
    initial = fingerprint(model)
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=P["lr"])
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, P["updates"], eta_min=P["lr_min"])
    indices = schedule(len(batch[0]), seed)
    batches = torch.tensor(indices, device=device).view(-1, P["batch"])
    torch.manual_seed(seed)
    losses = []
    for idx in batches:
        memory, mask, target, bounds = (x[idx] for x in batch)
        logits = model.generate(memory, mask, target[:, :-1].clamp_min(0))
        token = F.cross_entropy(logits.transpose(1, 2), target[:, 1:], reduction="none")
        seq = token.sum(1) / (target[:, 1:] != -100).sum(1)
        labels = bounds[:, 0].any(-1).long()
        mode = F.cross_entropy(model.copy(memory[:, 0]), labels, reduction="none")
        scores = model.span(memory).transpose(1, 2).masked_fill(mask[:, None, :], -1e5)
        span = -scores.log_softmax(-1).masked_fill(~bounds, -1e5).logsumexp(-1).mean(1) * labels
        loss = (seq + 0.45 * mode + 0.5 * span).mean()
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        optimizer.step()
        sched.step()
        losses.append(loss.detach())
    curve = torch.stack(losses)
    if not torch.isfinite(curve).all():
        raise ValueError("training diverged")
    head = {k: t.detach().cpu() for k, t in model.named_parameters() if t.requires_grad}
    if {k.split(".")[0] for k in head} != {"decoder", "out", "copy", "span"}:
        raise ValueError("unexpected trainable parameters")
    torch.save(head, dest)
    return {
        "initial": initial,
        "seed": seed,
        "examples": len(batch[0]),
        "seen": len(indices),
        "distinct_examples": len(set(indices)),
        "updates": len(losses),
        "label_tokens": int((batch[2][batches][:, :, 1:] != -100).sum()),
        "parameters": sum(v.numel() for v in head.values()),
        "sha256": checksum(dest),
        "seconds": round(perf_counter() - start, 2),
        "loss_every_32": curve.reshape(-1, 32).mean(1).tolist(),
    }


def train(root, encoder, device):
    torch.set_num_threads(2)
    codec = Codec()
    meta = read(root / "freeze/manifest.json")
    if checksum(HERE / "plan.json") != meta["plan"]:
        raise ValueError("changed training plan")
    dest = root / "models"
    dest.mkdir()
    copyfile(encoder, dest / "encoder.pt")
    starter = setup(codec, dest / "encoder.pt", P["seeds"][0], device)
    cache_data = {}
    for name in P["data"]:
        path = root / "freeze" / (name + ".jsonl")
        if checksum(path) != meta["train"][name]["sha256"]:
            raise ValueError("training source changed")
        cache_data[name] = cache(starter, codec, records(path), device)
    info = {
        "plan": meta["plan"],
        "train": meta["train"],
        "encoder": P["encoder"],
        "tokenizer": codec.tok.fingerprint(),
        "torch": str(torch.__version__),
        "device": torch.cuda.get_device_name() if device == "cuda" else device,
        "runs": {},
    }
    for seed in P["seeds"]:
        initial = set()
        for arm in P["data"]:
            name = f"{arm}-{seed}"
            model = setup(codec, dest / "encoder.pt", seed, device)
            result = fit_one(model, cache_data[arm], seed, dest / (name + ".pt"), device)
            initial.add(result["initial"])
            info["runs"][name] = result
            print(name, round(result["loss_every_32"][-1], 4), result["seconds"], flush=True)
            save(dest / "progress.json", info)
        if len(initial) != 1:
            raise ValueError("unequal initialization")
    save(dest / "manifest.json", info)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--encoder", type=Path, default=Path("outputs/v3-rounds-dec12/fit/decisions.pt"))
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = p.parse_args()
    train(args.root, args.encoder, args.device)
