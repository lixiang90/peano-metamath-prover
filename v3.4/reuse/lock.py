"""Seal choices, proofs and a model before generating independent questions."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

import numpy as np

from evolution.dataset import save_npz
from evolution.ledger import checksum, key, read, write, stop
from evolution.proof import Derivation, replay, rules

from .common import PREV, check, load_base, require
from .policy import load
from .value import load_value


def load_lock(folder):
    plan = read(folder / "lock.json")
    for relative, digest in plan["files"].items():
        check(folder / relative, digest)
    return plan


def inheritance(g, root, n, prior, rows, expected):
    """Check the historical program behind each asserted second-generation lineage."""
    from .panel import load_shelves
    from .tail import flatten

    old, accepted, _, _ = load_shelves(root, n, ["distinct"])
    if len(accepted) != expected or prior != old + accepted:
        raise ValueError("different first-generation budget or shelf")
    db = rules(g, prior)
    previous = read(root / "banks" / (n + ".json.gz"))["bank"]
    count = 0
    for row in rows:
        entry = Derivation.read(row["derivation"])
        if "original" in row:
            if entry != Derivation.read(previous[row["original"]]["derivation"]):
                raise ValueError("misidentified reserve")
            continue
        path = tuple(row["compact"])
        replay(g, db, Derivation(entry.q, path))
        if flatten(g, prior, entry.q, path) != entry:
            raise ValueError("inconsistent expanded proof")
        if row.get("lineage") is not None:
            _, data, _ = row["lineage"]
            proof = Derivation.read(data)
            if not any(i >= len(g.blueprints) + len(old) for i in proof.path):
                raise ValueError("no ancestor")
            if proof.q.tag() != entry.q.tag():
                raise ValueError("wrong ancestor statement")
            replay(g, db, proof)
            replay(g, g.blueprints, flatten(g, prior, proof.q, proof.path))
            count += 1
    return count


def seal(folder, work, root, config, generate, ancestor=None):
    if folder.exists() and any(folder.iterdir()):
        raise FileExistsError(folder)
    p = read(config)
    source = read(generate)
    if source["stage"] != p["source"]:
        raise ValueError("different target stream")
    if bool(ancestor) != bool(p.get("committed")):
        raise ValueError("missing or extraneous predecessor")
    if ancestor:
        load_lock(ancestor)
        catalog = work / "second"
        choice = work / "finalPicks"
        signals = work / "minedSignals"
        if read(catalog / "plan.json")["lock"] != checksum(ancestor / "lock.json"):
            raise ValueError("other predecessor")
        check(work / "core/model.json", checksum(ancestor / "core/model.json"))
    else:
        catalog = work / "pool"
        choice = work / ("pick" if p["prior"] else "pickBare")
        signals = work / ("signals" if p["prior"] else "signalsBare")
    verification = work / (catalog.name + "-check")
    formulas = read(choice / "plan.json")
    cfg = read(signals / "plan.json")
    core = work / "core"
    value = work / ("renew" if ancestor else "value")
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
    if read(verification / "plan.json")["source"] != checksum(catalog / "complete.json"):
        raise ValueError("unverified catalog")
    for rel in ["core/weights.npz", "core/model.json", "value/value.json", "value/head.npz"]:
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        target = Path(rel)
        copyfile((value if target.parent.name == "value" else core) / target.name, folder / rel)
    systems = {}
    for n in formulas["origins"]:
        stop()
        g = load_base(root, n)
        proof = require(verification, n)
        if not read(verification / "plan.json")["checker"]:
            raise ValueError("missing official certification")
        for d in (choice, catalog, signals):
            if require(d, n)["base"] != g.info["sha"]:
                raise ValueError("wrong input")
        bank = read(catalog / n / "catalog.json.gz")
        items = [Derivation.read(d["derivation"]) for d in bank]
        prior = read(catalog / n / "baseline.json.gz")
        if ancestor:
            inheritance(g, ancestor, n, [Derivation.read(v) for v in prior], bank, p["committed"])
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
    if ancestor:
        result.update(ancestor=checksum(ancestor / "lock.json"), version=2)
    write(folder / "lock.json", result)
    if load_lock(folder) != result:
        raise ValueError("invalid lock")
    print("Lock", checksum(folder / "lock.json"), "theories", len(systems), "files", len(files))


def main():
    p = ArgumentParser(description=__doc__)
    for s in ["folder", "work", "config", "generate"]:
        p.add_argument(s, type=Path)
    p.add_argument("--root", type=Path, default=PREV)
    p.add_argument("--ancestor", type=Path)
    a = p.parse_args()
    seal(a.folder, a.work, a.root, a.config, a.generate, a.ancestor)
