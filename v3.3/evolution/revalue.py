"""A second cycle of self-play with a fixed, shared proof policy.

Update only the admission readouts of the same model after a new batch of
counterfactual experiments. Reranking, target retrieval and the entire symbol
encoder retain identical weights for a clean comparison of library growth.
"""

from argparse import ArgumentParser
from dataclasses import asdict
from pathlib import Path
from time import perf_counter

import numpy as np

from .dataset import load_arrays, save_npz
from .learn import Core, Recipe, loss_game, torch, validate_export
from .ledger import checksum, guard, read, stop, write
from .predict import Portable
from .signals import crossfit


def refit(parent, rows, spec, device):
    torch.manual_seed(spec.seed)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.set_float32_matmul_precision("highest")
    table, prior, fold = crossfit(rows)
    rows["history"] = prior
    net = Core(spec, rows["x"], rows["ctx"], rows["y"], rows["z"], parent.w["frequency"], table.avg)
    fixed = {k: torch.as_tensor(parent.w[k]) for k in net.state_dict()}
    fixed["prior"] = torch.as_tensor(table.avg)
    net.load_state_dict(fixed, strict=True)
    net = net.to(device)
    allowed = ("condition.", "value.", "mix.", "interaction.")
    changed = []
    for k, p in net.named_parameters():
        p.requires_grad_(k.startswith(allowed))
        if p.requires_grad:
            changed.append(p)
    count = sum(p.numel() for p in changed)
    fields = ("x", "ctx", "history", "edge", "valid", "y", "z")
    a = {k: torch.as_tensor(rows[k], device=device) for k in fields}
    opt = torch.optim.AdamW(changed, lr=spec.rate, weight_decay=spec.decay)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, spec.steps, eta_min=0.1 * spec.rate)
    log = []
    losses = []
    tic = perf_counter()
    net.train()
    for i in range(spec.steps):
        if not i % 20:
            stop()
        indices = torch.randint(len(a["x"]), (spec.slates,), device=device)
        opt.zero_grad(set_to_none=True)
        loss = loss_game(net, a, indices)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(changed, 2.0)
        opt.step()
        schedule.step()
        losses.append(loss.detach())
        if (i + 1) % 100 == 0 or i + 1 == spec.steps:
            value = float(torch.stack(losses).mean())
            if not np.isfinite(value):
                raise ValueError("invalid training loss")
            log.append([i + 1, value])
            losses.clear()
    net.eval()
    output = dict(parent.w)
    for name, tensor in net.state_dict().items():
        v = tensor.detach().cpu().numpy()
        if not name.startswith(allowed) and name != "prior" and not np.array_equal(v, parent.w[name]):
            raise ValueError("the proof policy changed")
        output[name] = v
    meta = dict(
        updated=count,
        history=log,
        seconds=perf_counter() - tic,
        crossfit=np.bincount(fold).tolist(),
        export_error=validate_export(net, output, rows, device),
    )
    # Assert bit-identical portable predictions, including the extra branch
    # projection that is not needed by the value loss.
    old = parent
    new = Portable(output)
    masks = rows["am"][:64]
    args = (rows["aq"][:64], rows["av"][masks.clip(min=0)], rows["ar"][:64])
    after = np.zeros((*masks.shape, len(output["change_avg"])), np.float32)
    for state in (None, after):
        if not np.array_equal(old.compare(*args, state), new.compare(*args, state)):
            raise ValueError("the action readout changed")
    return output, table, meta


def train(a, name):
    root = a.previous / name
    out = a.out / name
    newer = a.data / name
    old, rates, info = Portable.load(root)
    if info["theory"] != name or "branch.weight" not in old.w:
        raise ValueError("wrong model")
    recipe = Recipe(seed=a.seed, steps=a.steps, rate=a.rate)
    identity = dict(
        parent=checksum(root / "model.json"),
        observations=checksum(newer / "summary.json"),
        recipe=asdict(recipe),
        prospect=a.prospect,
    )
    if (out / "model.json").exists():
        if not a.resume:
            raise ValueError("existing run")
        candidate = Portable.load(out)[2]
        if candidate["cycle"] != identity:
            raise ValueError("different cycle")
        return
    log, rows = load_arrays(newer)
    if log["source"] != checksum(a.run / "complete.json") or log["base"] != info["base"]:
        raise ValueError("wrong measurement")
    plan = read(a.run / "plan.json")
    subset = [j for j in plan["jobs"] if j["name"] == name]
    if not subset or any(
        j["feedback"]["mode"] != "fork" or j["feedback"]["model"] != identity["parent"] for j in subset
    ):
        raise ValueError("mismatched self-play policy")
    meta = read(a.fit / name / "summary.json")
    if info["source"] != checksum(a.fit / name / "summary.json"):
        raise ValueError("mismatched training cohort")
    if checksum(a.fit / name / "arrays.npz") != meta["feature"]:
        raise ValueError("wrong data")
    with np.load(a.fit / name / "arrays.npz", allow_pickle=False) as f:
        if not set(rows["seed"]).isdisjoint(f["seed"]):
            raise ValueError("self-play seed reused")
    weights, table, training = refit(old, rows, recipe, a.device)
    if a.prospect:
        from .prospect import fit_output, outcomes

        labels = outcomes(a.run, name, rows)
        training["prospect"] = fit_output(weights, rows, labels)
    out.mkdir(parents=True, exist_ok=True)
    save_npz(out / "weights.npz", weights)
    write(out / "rates.json.gz", table.public())
    write(out / "empirical.json", read(root / "empirical.json"))
    if checksum(out / "empirical.json") != info["empirical"]:
        raise ValueError("action table changed")
    result = dict(
        info,
        weights=checksum(out / "weights.npz"),
        table=checksum(out / "rates.json.gz"),
        cycle=identity,
        update=training,
        support=len(table.entries),
    )
    if a.prospect:
        result["params"] += training["prospect"]["parameters"]
    write(out / "model.json", result)
    print(name, training["updated"], round(training["seconds"], 1), training["history"][-1])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for n in ("fit", "previous", "run", "data", "out"):
        p.add_argument(n, type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--steps", type=int, default=560)
    p.add_argument("--rate", type=float, default=0.00055)
    p.add_argument("--seed", type=int, default=451299)
    p.add_argument("--device", default="cuda")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--prospect", action="store_true")
    a = p.parse_args()
    guard(a.fit, a.previous, a.run, a.data, a.out)
    for n in a.names:
        stop()
        train(a, n)
