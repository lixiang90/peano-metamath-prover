"""Seal choices, proofs and a model before generating independent questions."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

import numpy as np

from evolution.dataset import save_npz
from evolution.ledger import checksum, key, read, write, stop
from evolution.proof import Derivation, replay

from .common import PREV, check, load_base, require
from .policy import load
from .value import load_value


def load_lock(folder):
    plan = read(folder / "lock.json")
    for relative, digest in plan["files"].items():
        check(folder / relative, digest)
    return plan


def seal(folder, work, root, config, generate):
    if folder.exists() and any(folder.iterdir()):
        raise FileExistsError(folder)
    p = read(config)
    source = read(generate)
    if source["stage"] != p["source"]:
        raise ValueError("different target stream")
    catalog = work / "pool"
    choice = work / ("pick" if p["prior"] else "pickBare")
    signals = work / ("signals" if p["prior"] else "signalsBare")
    formulas = read(choice / "plan.json")
    cfg = read(signals / "plan.json")
    core = work / "core"
    value = work / "value"
    load(core)
    load_value(value, core)
    if formulas["model"] != checksum(core / "model.json") or formulas["value"] != checksum(
        value / "value.json"
    ):
        raise ValueError("models changed")
    if formulas["profiles"] != checksum(signals / "complete.json") or formulas["catalog"] != checksum(
        catalog / "complete.json"
    ):
        raise ValueError("different selection inputs")
    if checksum(signals / "complete.json") not in read(value / "value.json")["sources"]:
        raise ValueError("unrelated estimator")
    if read(work / "pool-check" / "plan.json")["source"] != checksum(catalog / "complete.json"):
        raise ValueError("unverified catalog")
    for rel in ["core/weights.npz", "core/model.json", "value/value.json", "value/head.npz"]:
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        copyfile(work / rel, folder / rel)
    systems = {}
    for n in formulas["origins"]:
        stop()
        g = load_base(root, n)
        proof = require(work / "pool-check", n)
        if not read(work / "pool-check" / "plan.json")["checker"]:
            raise ValueError("missing official certification")
        for d in (choice, catalog, signals):
            if require(d, n)["base"] != g.info["sha"]:
                raise ValueError("wrong input")
        bank = read(catalog / n / "catalog.json.gz")
        items = [Derivation.read(d["derivation"]) for d in bank]
        prior = read(catalog / n / "baseline.json.gz")
        if proof["proofs"] != len(prior) + len(bank):
            raise ValueError("incomplete catalog verification")
        if [d.public() for d in items] != [
            Derivation.read(r).public() for r in read(catalog / n / "library.json.gz")
        ]:
            raise ValueError("altered catalog order")
        tags = [d.q.tag() for d in items]
        if len(tags) != len(set(tags)) or tags != sorted(tags):
            raise ValueError("unstable catalog order")
        selected = read(choice / n / "chosen.json.gz")
        chosen = {k: selected[k][: p["quota"]] for k in p["arms"]}
        for label, ids in chosen.items():
            if (
                len(ids) != p["quota"]
                or len(set(ids)) != len(ids)
                or min(ids) < 0
                or max(ids) >= len(items)
            ):
                raise ValueError("invalid admission budget: " + label)
            for i in ids:
                replay(g, g.blueprints, items[i])
        # Released feature columns exclude hidden activation arrays. The latter can
        # be regenerated exactly by the public encoder and the formal statements.
        with np.load(signals / n / "features.npz", allow_pickle=False) as f:
            save_npz(folder / "signals" / (n + ".npz"), {k: f[k] for k in f.files if k != "encoding"})
        copyfile(signals / n / "sets.json.gz", folder / "signals" / (n + ".json.gz"))
        copy_to = folder / "banks" / (n + ".json.gz")
        write(copy_to, dict(prior=prior if p["prior"] else [], bank=bank))
        write(folder / "admit" / (n + ".json"), chosen)
        systems[n] = dict(
            base=g.info["sha"],
            counts=len(items),
            prior=len(prior) if p["prior"] else 0,
            selected=key({k: [tags[i] for i in ids] for k, ids in chosen.items()}),
            checker=proof,
            source=checksum(catalog / n / "receipt.json"),
        )
    files = {
        f.relative_to(folder).as_posix(): checksum(f) for f in sorted(folder.rglob("*")) if f.is_file()
    }
    result = dict(
        systems=systems,
        experiment=p,
        generation=source,
        admission=formulas,
        observation=cfg,
        files=files,
        version=1,
    )
    write(folder / "lock.json", result)
    if load_lock(folder) != result:
        raise ValueError("invalid lock")
    print("Lock", checksum(folder / "lock.json"), "theories", len(systems), "files", len(files))


def main():
    p = ArgumentParser(description=__doc__)
    for s in ["folder", "work", "config", "generate"]:
        p.add_argument(s, type=Path)
    p.add_argument("--root", type=Path, default=PREV)
    a = p.parse_args()
    seal(a.folder, a.work, a.root, a.config, a.generate)
