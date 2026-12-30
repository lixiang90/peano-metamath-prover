"""A fixed-length update of the same randomly initialized research trajectory.

The last weights are scored by whole-problem development games. The optimizer
is reset at each intervention for an identical comparison in both arms.
"""

import argparse
from pathlib import Path
from time import perf_counter

import torch
from .fit import tensors, fingerprint, update, save, learning_rate
from .network import restore
from .records import read, write, checksum, guard, check_time


def adapt(a):
    if (
        a.parent.parent.resolve() != a.out.parent.resolve()
        or a.train.parent.resolve() != a.out.parent.resolve()
    ):
        raise ValueError("parent and bank must be in the same experiment")
    checkpoint = a.parent / "best.pt"
    record = a.parent / "run.json"
    guard(checkpoint, record, a.train / "table.npz", a.train / "table.json", a.out)
    start = perf_counter()
    a.out.mkdir(parents=True, exist_ok=False)
    previous = read(record)
    if checksum(checkpoint) != previous["best"]["sha256"]:
        raise ValueError("wrong trajectory")
    device = torch.device(a.device)
    torch.set_num_threads(2)
    if device.type == "cuda":
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.cuda.reset_peak_memory_stats()
    t, meta = tensors(a.train, device)
    model = restore(checkpoint, device, meta["codec"])
    if fingerprint(model) != previous["best"]["hash"]:
        raise ValueError("invalid parent checksum")
    log = dict(
        args={k: str(v) if isinstance(v, Path) else v for k, v in vars(a).items()},
        initial=previous["initial"],
        parent=previous["best"],
        parent_run=checksum(record),
        parameters=sum(p.numel() for p in model.parameters()),
        training=[*previous["training"], meta["sha"]],
        history=[],
    )
    torch.manual_seed(a.seed)
    opt = torch.optim.AdamW(
        model.parameters(),
        lr=a.lr,
        weight_decay=0.04,
        betas=(0.9, 0.97),
        fused=device.type == "cuda",
    )
    model.train()
    stats = torch.zeros(3, device=device)
    for step in range(1, a.steps + 1):
        if step % 20 == 1:
            check_time(a.out)
        ids = torch.randint(t["x"].shape[0], (a.batch,), device=device)
        for group in opt.param_groups:
            group["lr"] = learning_rate(step, a.steps, a.lr)
        opt.zero_grad(set_to_none=True)
        loss, row = update(model, t, ids, device, a.aux)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        stats += row
        if step % 100 == 0 or step == a.steps:
            values = (stats / step).tolist()
            log["history"].append(dict(step=step, train=values))
            print(step, values, flush=True)
    log["best"] = save(a.out / "best.pt", model, a.steps, meta)
    log["elapsed"] = round(perf_counter() - start, 2)
    write(a.out / "run.json", log)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent", type=Path)
    p.add_argument("train", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--steps", type=int, default=500)
    p.add_argument("--seed", type=int, default=32811)
    p.add_argument("--batch", type=int, default=64)
    p.add_argument("--lr", type=float, default=0.00016)
    p.add_argument("--aux", type=float, default=0.35)
    p.add_argument("--device", default="cuda")
    adapt(p.parse_args())
