"""From scratch: one core, shared across rule credit, interactions and legal branches."""

from argparse import ArgumentParser
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .dataset import load_arrays, save_npz
from .forks import load
from .learn import Recipe, learn, torch, validate_export
from .ledger import checksum, guard, read, stop, write
from .predict import Portable


def check_branch(net, arrays, data, device):
    runtime = Portable(arrays)
    sl = slice(0, min(300, len(data["goals"])))
    args = (
        data["goals"][sl],
        data["values"][data["options"][sl].clip(min=0)],
        data["relations"][sl],
        data["changes"][sl],
    )
    with torch.no_grad():
        y = net.compare_rules(*(torch.as_tensor(v, device=device) for v in args))
    output = runtime.compare(*args)
    error = float(np.max(np.abs(output - y.detach().cpu().numpy())))
    if not error <= 2e-4:
        raise ValueError("different branch readout")
    return error


def train(a, n):
    src = a.source / n
    branches = a.decisions / n
    out = a.out / n
    spec = Recipe(steps=a.steps, seed=a.seed)
    identity = dict(
        source=checksum(src / "summary.json"),
        theory=n,
        branchset=checksum(branches / "forks.json"),
        recipe=asdict(spec),
    )
    if (out / "model.json").is_file():
        if not a.resume:
            raise ValueError("existing model")
        _, _, meta = Portable.load(out, allow_pilot=a.pilot)
        if any(meta[k] != v for k, v in identity.items()):
            raise ValueError("different data")
        if checksum(out / "empirical.json") != meta["empirical"]:
            raise ValueError("different count table")
        return
    report, arrays = load_arrays(src, require=not a.pilot)
    log, data = load(branches)
    if log["plan"].get("pilot") and not a.pilot:
        raise ValueError("pilot decisions")
    if log["plan"]["source"] != report["source"] or report["system"] != n or log["plan"]["system"] != n:
        raise ValueError("inconsistent trajectories")
    if not a.pilot and (report["episodes"] != log["episodes"] or log["plan"]["limit"]):
        raise ValueError("truncated training data")
    if not set(data["seeds"]) <= set(arrays["seed"]):
        raise ValueError("foreign branch")
    net, weights, history, metrics = learn(arrays, spec, a.device, data)
    metrics["export_error"] = validate_export(net, weights, arrays, a.device) + [
        check_branch(net, weights, data, a.device)
    ]
    out.mkdir(parents=True, exist_ok=True)
    save_npz(out / "weights.npz", weights)
    write(out / "rates.json.gz", history.public())
    write(out / "empirical.json", read(branches / "empirical.json"))
    if checksum(out / "empirical.json") != log["history"]:
        raise ValueError("counts drift")
    info = dict(
        identity,
        base=report["base"],
        pilot=a.pilot,
        weights=checksum(out / "weights.npz"),
        table=checksum(out / "rates.json.gz"),
        empirical=log["history"],
        support=len(history.entries),
        **metrics,
    )
    write(out / "model.json", info)
    print(
        n,
        info["params"],
        round(info["seconds"], 1),
        info["export_error"],
        info["history"][-1],
        flush=True,
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("source", "decisions", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--steps", type=int, default=Recipe.steps)
    p.add_argument("--seed", type=int, default=Recipe.seed)
    p.add_argument("--device", default="cuda")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--pilot", action="store_true")
    a = p.parse_args()
    guard(a.source, a.decisions, a.out)
    for name in a.names:
        stop(a.out)
        train(a, name)
