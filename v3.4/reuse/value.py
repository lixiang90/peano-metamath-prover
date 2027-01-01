"""Predict future independent reuse with a shared, frozen action encoder.

A small adapter learns from alternating roles of nonoverlapping probe graphs.
A fixed surface-hash quarter is excluded from adapter optimization entirely.
The hidden states come from exactly the same network used during proof search.
"""

from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter

import numpy as np

from evolution.dataset import save_npz
from evolution.ledger import checksum, read, stop, write
from evolution.predict import act

from .common import check, isolated, require
from .profiles import FIELD, FIELDS

LABELS = ("strict", "credit", "distinct", "repeated")


def features(data, part, prior, visible=True):
    h = data["encoding"]
    static = data["info"]
    hist = data[part]

    def col(k):
        return hist[:, FIELD[k]]

    denom = 2 if part == "all" else 1
    obs = np.log1p(hist / denom)
    ratios = np.column_stack(
        [
            col("strict") / (1 + col("wins")),
            col("wins") / (1 + col("appeared")),
            col("unique") / (1 + col("strict")),
            col("solo_credit") / (1 + col("strict")),
            col("deep") / (1 + col("strict")),
            col("programs") / (1 + col("strict")),
            col("ground") / (1 + col("strict")),
            col("cost") / (1 + col("appeared")),
        ]
    )
    return np.column_stack(
        (
            h,
            static,
            np.full((len(h), 1), float(prior)),
            np.full((len(h), 1), float(visible)),
            obs * int(visible),
            ratios * int(visible),
        )
    ).astype(np.float32)


def labels(data, part):
    y = data[part]
    return np.column_stack(
        [
            y[:, FIELD["strict"]],
            y[:, FIELD["solo_credit"]],
            y[:, FIELD["programs"]],
            (y[:, FIELD["batches"]] >= 2).astype(np.float32),
        ]
    )


def predict(weights, x):
    z = np.clip((x - weights["mean"]) / weights["std"], -5, 5)
    for i in (0, 3, 5):
        z = z @ weights[f"{i}.weight"].T + weights[f"{i}.bias"]
        z = act(z) if i != 5 else z
    y = np.exp(z.clip(-12, 6))
    y[:, 3] = 1 / (1 + np.exp(-z[:, 3].clip(-16, 16)))
    return y


def load_value(path, core):
    info = read(path / "value.json")
    if info["core"] != checksum(core / "model.json"):
        raise ValueError("adapter for another core")
    with np.load(check(path / "head.npz", info["head"]), allow_pickle=False) as data:
        return {k: data[k] for k in data.files}


def dataset(paths):
    groups = []
    for folder in paths:
        spec = read(folder / "plan.json")
        if spec["fields"] != list(FIELDS):
            raise ValueError("wrong feature columns")
        for n in spec["origins"]:
            require(folder, n)
            with np.load(folder / n / "features.npz", allow_pickle=False) as archive:
                data = {k: archive[k] for k in archive.files}
            for a, b in (("a", "b"), ("b", "a")):
                groups.append(
                    (
                        features(data, a, spec["prior"]),
                        features(data, a, spec["prior"], False),
                        labels(data, b),
                        data["fold"],
                        data[a][:, FIELD["strict"]],
                    )
                )
    return [np.concatenate(xs) for xs in zip(*groups)]


def diagnostic(y, seen, raw, blind, names=LABELS):
    def summary(pred):
        order = np.argsort(-pred, kind="stable")
        groups = {}
        for frac in (0.005, 0.02, 0.10):
            k = max(1, round(len(order) * frac))
            groups[str(frac)] = {
                "n": k,
                names[0]: float(y[order[:k], 0].sum()),
                names[3]: int(y[order[:k], 3].sum()),
                names[1]: float(y[order[:k], 1].sum()),
            }
            if names != LABELS:
                groups[str(frac)][names[2]] = float(y[order[:k], 2].sum())
        return groups

    return dict(
        samples=len(y),
        true_sum=y.sum(0).tolist(),
        visible=summary(raw[:, 0]),
        early=summary(blind[:, 0]),
        probe=summary(seen),
        predicted_repeats=summary(raw[:, 3]),
    )


def run(a):
    import torch
    from torch import nn
    from torch.nn import functional as F

    from .train import configure

    tic = perf_counter()
    cfg = read(a.config)
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    if any(read(f / "plan.json")["model"] != checksum(a.model / "model.json") for f in a.sources):
        raise ValueError("no mixing cores")
    configure(cfg["seed"], a.device)
    names = LABELS
    if cfg.get("target") == "qualified":
        from .rolemodel import inputs, LABELS as qualified_labels

        if len(a.sources) != 1:
            raise ValueError("one common development stream required")
        full, masked, targets, fold, counts = inputs(a.sources[0])
        names = qualified_labels
    elif cfg.get("target") == "live":
        from .payout import inputs, LABELS as live_labels

        if len(a.sources) != 1:
            raise ValueError("one common live measurement expected")
        full, masked, targets, fold, counts = inputs(a.sources[0])
        names = live_labels
    else:
        full, masked, targets, fold, counts = dataset(a.sources)
    test = fold == cfg["heldout"]
    use = ~test
    x = np.stack([full[use], masked[use]])
    mean = x.mean((0, 1), dtype=np.float64).astype(np.float32)
    std = np.maximum(x.std((0, 1), dtype=np.float64), 0.14).astype(np.float32)
    inputs = torch.as_tensor(((x - mean) / std).clip(-5, 5), device=a.device)
    y = torch.as_tensor(targets[use], device=a.device)
    w = cfg["width"]
    head = nn.Sequential(
        nn.Linear(x.shape[-1], w),
        nn.SiLU(),
        nn.Dropout(cfg["dropout"]),
        nn.Linear(w, w // 2),
        nn.SiLU(),
        nn.Linear(w // 2, 4),
    ).to(a.device)
    opt = torch.optim.AdamW(head.parameters(), lr=cfg["rate"], weight_decay=cfg["decay"])
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, cfg["rate"], total_steps=cfg["steps"], pct_start=0.1
    )
    history = []
    for i in range(1, cfg["steps"] + 1):
        if not i % 32:
            stop()
        idx = torch.randint(len(y), (cfg["batch"],), device=a.device)
        blind = (torch.rand(len(idx), device=a.device) < cfg["blind"]).long()
        target = y[idx]
        z = head(inputs[blind, idx])
        rates = z[:, :3].clamp(-12, 6)
        poisson = (rates.exp() - rates * target[:, :3]).mean()
        repeated = F.binary_cross_entropy_with_logits(z[:, 3], target[:, 3])
        loss = poisson + repeated
        opt.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(head.parameters(), 1.5)
        opt.step()
        schedule.step()
        if not i % (max(1, cfg["steps"] // 10)):
            history.append([i, float(loss.detach())])
    head.eval()
    weights = {k: v.detach().cpu().numpy() for k, v in head.state_dict().items()}
    weights.update(mean=mean, std=std)
    reference = head(inputs[0, :256]).detach().cpu().numpy()
    expected = np.exp(reference[:, :3].clip(-12, 6))
    err = np.max(abs(predict(weights, full[use][:256])[:, :3] - expected) / (1 + expected))
    if not err < 1e-4:
        raise ValueError("inconsistent portable scores")
    diag = diagnostic(
        targets[test], counts[test], predict(weights, full[test]), predict(weights, masked[test]), names
    )
    save_npz(a.out / "head.npz", weights)
    info = dict(
        core=checksum(a.model / "model.json"),
        sources=[checksum(f / "complete.json") for f in a.sources],
        training_rows=len(y),
        labels=names,
        config=cfg,
        diagnostic=diag,
        loss=history,
        parameters=sum(p.numel() for p in head.parameters()),
        export_error=float(err),
        seconds=perf_counter() - tic,
        head=checksum(a.out / "head.npz"),
    )
    write(a.out / "value.json", info)
    print(len(y), info["parameters"], info["export_error"], round(info["seconds"], 1))
    for k, v in diag.items():
        if isinstance(v, dict):
            print(k, v["0.02"])


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("config", type=Path)
    p.add_argument("model", type=Path)
    p.add_argument("sources", nargs="+", type=Path)
    p.add_argument("--device", default="cuda")
    a = p.parse_args()
    isolated([a.config, a.out, a.model, *a.sources], None)
    run(a)
