"""Learn a CPU-efficient decision readout of a single fixed core per theory."""

from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter

import numpy as np

from .dataset import save_npz
from .forks import load
from .learn import F, nn, torch
from .ledger import checksum, guard, read, stop, write
from .predict import Portable
from .rapid import COLUMNS, coefficients


def train(a, name):
    parent = a.models / name
    decisions = a.forks / name
    out = a.out / name
    spec = dict(
        previous=checksum(parent / "model.json"),
        forks=checksum(decisions / "forks.json"),
        steps=a.steps,
        batch=512,
        seed=a.seed,
        width=64,
        rate=0.003,
        columns=list(COLUMNS),
    )
    if (out / "model.json").is_file():
        if not a.resume:
            raise ValueError("existing run")
        if Portable.load(out)[2]["exit"] != spec:
            raise ValueError("different run")
        return
    model, rates, info = Portable.load(parent)
    if info["branchset"] != spec["forks"] or info["theory"] != name:
        raise ValueError("wrong core")
    stats, data = load(decisions)
    torch.manual_seed(a.seed)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.set_float32_matmul_precision("highest")
    device = a.device
    tic = perf_counter()
    # Computed once from the same encoder as all other model outputs.
    features = model.encode(data["values"])
    values = np.concatenate((features, np.zeros((1, features.shape[-1]), np.float32)))
    fields = data["changes"][..., list(COLUMNS)]
    legal = data["options"] >= 0
    if not (legal[:, 0].all() and np.all(legal.sum(1) >= 2)):
        raise ValueError("no alternative to rank")
    idx = np.where(fields[..., 0] > 0, len(features), data["options"])
    valid = fields[legal]
    center = valid.mean(0)
    scale = valid.std(0).clip(0.12)
    changes = (fields - center) / scale
    codes = torch.as_tensor(values, device=device)
    rows = torch.as_tensor(idx, dtype=torch.long, device=device)
    obs = torch.as_tensor(changes, device=device)
    mask = torch.as_tensor(legal, device=device)
    layer = nn.Sequential(
        nn.Linear(features.shape[1], spec["width"]),
        nn.SiLU(),
        nn.Linear(spec["width"], len(COLUMNS) + 1),
    ).to(device)
    opt = torch.optim.AdamW(layer.parameters(), lr=spec["rate"], weight_decay=0.015)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, spec["steps"], eta_min=0.00015)

    def forward(ix):
        factors = layer(codes[rows[ix]])
        scores = (factors[:, :, :-1] * obs[ix]).sum(-1) + factors[:, :, -1]
        return scores.masked_fill(~mask[ix], -1e6)

    losses = []
    log = []
    for i in range(a.steps):
        if not i % 20:
            stop(a.out)
        indices = torch.randint(len(rows), (spec["batch"],), device=device)
        opt.zero_grad(set_to_none=True)
        score = forward(indices)
        loss = -F.log_softmax(score, -1)[:, 0].mean()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(layer.parameters(), 3.0)
        opt.step()
        schedule.step()
        losses.append(loss.detach())
        if (i + 1) % 100 == 0 or i + 1 == a.steps:
            log.append([i + 1, float(torch.stack(losses).mean())])
            losses.clear()
    params = dict(model.w, cheap_sd=scale, cheap_avg=center)
    for k, link in [("early", layer[0]), ("coeff", layer[2])]:
        for field in ("weight", "bias"):
            params[k + "." + field] = getattr(link, field).detach().cpu().numpy()
    saved = Portable(params)
    with torch.no_grad():
        part = slice(0, 512)
        ref = forward(part).cpu().numpy()
        comp = coefficients(saved, values[idx[part]])
        vals = (comp[..., :-1] * fields[part]).sum(-1) + comp[..., -1]
        error = float(abs(ref - vals)[legal[part]].max())
        if not error < 0.00015:
            raise ValueError("changed readout after exporting")
    out.mkdir(parents=True, exist_ok=True)
    save_npz(out / "weights.npz", params)
    for filename, field in [("empirical.json", "empirical"), ("rates.json.gz", "table")]:
        write(out / filename, read(parent / filename))
        if checksum(out / filename) != info[field]:
            raise ValueError("changed table")
    count = sum(p.numel() for p in layer.parameters())
    note = dict(
        info,
        exit=spec,
        params=info["params"] + count,
        weights=checksum(out / "weights.npz"),
        exit_fit=dict(
            history=log, samples=len(rows), seconds=perf_counter() - tic, error=error, parameters=count
        ),
    )
    write(out / "model.json", note)
    print(name, len(rows), count, round(perf_counter() - tic, 1), error, log[-1])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for n in ("models", "forks", "out"):
        p.add_argument(n, type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--steps", type=int, default=1000)
    p.add_argument("--seed", type=int, default=478800)
    p.add_argument("--device", default="cuda")
    p.add_argument("--resume", action="store_true")
    a = p.parse_args()
    guard(a.models, a.forks, a.out)
    for n in a.names:
        train(a, n)
