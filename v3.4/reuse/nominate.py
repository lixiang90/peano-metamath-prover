"""Freeze a new shared value head, referrals to its proof banks, and admissions."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

import numpy as np
from evolution.dataset import save_npz
from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation, replay
from evolution.known import Inventory
from .choose import ranked
from .common import HERE, PREV, load_base, raw, require
from .diagnostics import ancestor_repeat
from .inside_dev import inventory
from .lock import load_lock
from .payout import AT, NAMES, LABELS, features, structure
from .policy import load
from .profiles import structural
from .tail import bitset
from .value import load_value, predict


def eligible(rows, cfg, label):
    """A common size per source for designated contrasts. Order is by statement digest."""
    subset = cfg.get("subsets", {}).get(label)
    if not subset:
        return [True] * len(rows)
    indices = [i for i, r in enumerate(rows) if r["method"] == subset]
    if label in cfg.get("balanced", []):
        methods = {cfg["subsets"][k] for k in cfg["balanced"]}
        count = min(sum(r["method"] == k for r in rows) for k in methods)
        indices = indices[:count]
    allowed = set(indices)
    return [i in allowed for i in range(len(rows))]


def decide(g, cfg, weights, rows, z, cover):
    pred = predict(weights, features(z, "both"))
    blind = predict(weights, features(z, "both", False))
    counts = z["both"][:, AT["strict"]].astype(np.float64)
    ds = [Derivation.read(row["derivation"]) for row in rows]
    coverage = [bitset(ids) for ids in cover["strict"]]
    short = sorted(
        range(len(ds)),
        key=lambda j: (ds[j].q.words(), len(ds[j].q.premises), sum(v >= 0 for v in ds[j].path), j),
    )
    order = np.empty(len(ds), np.float64)
    order[short] = np.arange(len(ds), 0, -1)
    values = dict(
        strict=pred[:, 0],
        clean=pred[:, 1],
        hard=pred[:, 2],
        repeat=pred[:, 3],
        blind=blind[:, 3],
        count=counts,
        plus=counts + 2 * pred[:, 0],
        short=order,
        supply=np.asarray([row["graphs"] + 0.001 * row["roots"] for row in rows]),
    )
    scores = {}
    for label, what in cfg["programs"].items():
        valid = eligible(rows, cfg, label)
        # Scores are on one half of the development data. Only the mixed
        # count uses different units, so scale its count projection by two.
        empirical = what not in ("blind", "short", "supply")
        result = ranked(
            g,
            ds,
            values[what],
            cfg["quota"],
            valid,
            coverage if empirical else None,
            cfg["discount"] if empirical else 0.0,
        )
        if len(result) != cfg["quota"]:
            raise ValueError("admission quota not met")
        scores[label] = result
    return scores


def inputs(folder, n):
    path = folder / "signals"
    with np.load(path / (n + ".npz"), allow_pickle=False) as f:
        data = {k: f[k] for k in f.files}
    rows = read(folder / "banks" / (n + ".json.gz"))["bank"]
    return data, rows, read(path / (n + ".json.gz"))


def verify(g, folder, n, spec, ancestor=None):
    details = spec["systems"][n]
    if details["base"] != g.info["sha"]:
        raise ValueError("different axiom set")
    z, rows, cover = inputs(folder, n)
    if [row["tag"] for row in rows] != sorted({row["tag"] for row in rows}):
        raise ValueError("unidentified or repeated proposals")
    model = load(folder / "core")
    weights = load_value(folder / "value", folder / "core")
    plain = structural(g, model, rows)
    for k, values in (("info", plain["info"]), ("fold", plain["fold"]), ("structure", structure(rows))):
        if not np.array_equal(values, z[k]):
            raise ValueError("wrong representation")
    z["encoding"] = plain["encoding"]
    choices = decide(g, spec["experiment"], weights, rows, z, cover)
    if choices != read(folder / "admit" / (n + ".json")):
        raise ValueError("admission mismatch")
    bank = read(folder / "banks" / (n + ".json.gz"))
    installed = [Derivation.read(v) for v in bank["prior"] + bank["installed"]]
    archive = Inventory(g, raw(g) + [x.q for x in installed])
    for item in installed:
        replay(g, g.blueprints, item)
    for row in rows:
        d = Derivation.read(row["derivation"])
        if (
            d.q.tag() != row["tag"]
            or ancestor_repeat(g, d)
            or archive.prior(d.q) is not None
            or any(-1 - k not in d.path for k in range(len(d.q.premises)))
        ):
            raise ValueError("invalid fresh entry")
    if "ancestor" in spec["inputs"]:
        from .ancestry import validate

        if ancestor is None:
            raise ValueError("ancestral bank required")
        validate(g, model, rows, folder, n, ancestor, spec["inputs"]["ancestor"])
    return choices


def assemble(a):
    out = a.out
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    cfg = read(a.config)
    generation = read(a.generation)
    if generation["stage"] != cfg["source"] or generation["batches"] != 2 * cfg["split"]:
        raise ValueError("different split")
    load_lock(a.background)
    root = read(a.bank / "plan.json")
    signals = read(a.profiles / "plan.json")
    model_info = read(a.value / "value.json")
    checked = read(a.certificate / "plan.json")
    ancestral = "ancestor" in root
    if ancestral:
        load_lock(a.ancestor)
        if (
            root["ancestor"] != checksum(a.ancestor / "lock.json")
            or checksum(a.value / "value.json") != checksum(a.ancestor / "value/value.json")
            or checksum(a.value / "head.npz") != checksum(a.ancestor / "value/head.npz")
            or not a.encounters
            or not a.acquisition
        ):
            raise ValueError("parents or model changed")
    if (
        root["books"]["successor"] != checksum(a.background / "lock.json")
        or not checked["checker"]
        or checked["source"] != checksum(a.bank / "complete.json")
        or signals["book"] != checked["source"]
        or signals["columns"] != list(NAMES)
        or signals["model"] != checksum(a.background / "core/model.json")
        or model_info["core"] != signals["model"]
        or model_info["labels"] != list(LABELS)
        or (not ancestral and model_info["sources"] != [checksum(a.profiles / "complete.json")])
    ):
        raise ValueError("different training or catalog")
    for file in ("weights.npz", "model.json"):
        dest = out / "core" / file
        dest.parent.mkdir(parents=True, exist_ok=True)
        copyfile(a.background / "core" / file, dest)
    for file in ("head.npz", "value.json"):
        dest = out / "value" / file
        dest.parent.mkdir(parents=True, exist_ok=True)
        copyfile(a.value / file, dest)
    load(out / "core")
    weights = load_value(out / "value", out / "core")
    spec = dict(
        experiment=cfg, generation=generation, inputs=root, training=signals, systems={}, version=4
    )
    for n in root["origins"]:
        stop()
        g = load_base(a.root, n)
        records = [require(folder, n) for folder in (a.bank, a.profiles, a.certificate)]
        if any(x["base"] != g.info["sha"] for x in records):
            raise ValueError("mixed origins")
        before, early, later, _ = inventory(
            g, a.background, n, root["config"]["prior"], root["config"]["prefix"]
        )
        if [Derivation.read(x) for x in read(a.bank / n / "baseline.json.gz")] != before:
            raise ValueError("wrong history")
        rows = read(a.bank / n / "catalog.json.gz")
        if [x["derivation"] for x in rows] != read(a.bank / n / "library.json.gz") or len(before) + len(
            rows
        ) != records[-1]["proofs"]:
            raise ValueError("not all entries were certified")
        write(
            out / "banks" / (n + ".json.gz"),
            dict(
                prior=[x.public() for x in before],
                installed=[x.public() for x in early + later],
                bank=rows,
            ),
        )
        if ancestral:
            from .ancestry import collect

            collect(out, a.encounters, a.acquisition, a.bank, n, cfg)
        with np.load(a.profiles / n / "features.npz", allow_pickle=False) as f:
            z = {k: f[k] for k in f.files}
        save_npz(out / "signals" / (n + ".npz"), {k: x for k, x in z.items() if k != "encoding"})
        cover = read(a.profiles / n / "sets.json.gz")
        copyfile(a.profiles / n / "sets.json.gz", out / "signals" / (n + ".json.gz"))
        chosen = decide(g, cfg, weights, rows, z, cover)
        write(out / "admit" / (n + ".json"), chosen)
        spec["systems"][n] = dict(
            base=g.info["sha"],
            counts=len(rows),
            installed=len(early + later),
            admissions=key(chosen),
            proofs=records[-1],
            filter=records[0],
            signals=records[1]["summary"],
        )
    spec["files"] = {
        p.relative_to(out).as_posix(): checksum(p) for p in sorted(out.rglob("*")) if p.is_file()
    }
    write(out / "lock.json", spec)
    load_lock(out)
    print("locked", checksum(out / "lock.json"), len(spec["files"]))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    for name in ("config", "generation", "bank", "profiles", "value", "certificate"):
        p.add_argument(name, type=Path, nargs="?")
    p.add_argument("--background", type=Path, default=HERE / "evidence/successor")
    p.add_argument("--root", type=Path, default=PREV)
    p.add_argument("--ancestor", type=Path, default=HERE / "evidence/future")
    p.add_argument("--encounters", type=Path)
    p.add_argument("--acquisition", type=Path)
    a = p.parse_args()
    if a.config:
        assemble(a)
    spec = load_lock(a.out)
    if "ancestor" in spec["inputs"]:
        load_lock(a.ancestor)
    for n in spec["systems"]:
        stop()
        g = load_base(a.root, n)
        picks = verify(g, a.out, n, spec, a.ancestor)
        print(n, len(picks), len(set(v for row in picks.values() for v in row)), flush=True)
