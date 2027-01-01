"""Recompute three admissions from the same locked representations and test a label change."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
import numpy as np

from evolution.ledger import checksum, read, write, stop
from evolution.proof import Derivation
from .choose import ranked
from .common import HERE, PREV, load_base, require
from .lock import load_lock
from .nominate import inputs
from .payout import features
from .policy import load
from .profiles import structural
from .rolemodel import LABELS
from .tail import bitset
from .value import load_value, predict


def decide(g, bank, folder, n):
    z, rows, cover = inputs(bank, n)
    support = read(folder / "support" / (n + ".json.gz"))
    if len(support) != len(rows) or any(
        not set(x) <= set(y) or len(set(x)) != len(x)
        for x, y in zip(support, cover["clean"], strict=True)
    ):
        raise ValueError("unexpected support")
    z["encoding"] = structural(g, load(bank / "core"), rows)["encoding"]
    outputs = predict(load_value(folder / "value", bank / "core"), features(z, "both"))
    ds = [Derivation.read(x["derivation"]) for x in rows]
    strict = [bitset(x) for x in cover["strict"]]
    audited = [bitset(x) for x in support]
    values = {
        "role": (outputs[:, 3], strict),
        "success": (outputs[:, 2], strict),
        "evidence": ([len(x) for x in support], audited),
        "matched": (outputs[:, 3], audited),
        "hybrid": (np.asarray([len(x) for x in support]) + 2 * outputs[:, 2], audited),
    }
    cfg = read(bank / "lock.json")["experiment"]
    result = {}
    for name, (scores, coverage) in values.items():
        choice = ranked(
            g, ds, np.asarray(scores), cfg["quota"], [True] * len(ds), coverage, cfg["discount"]
        )
        if len(choice) != cfg["quota"]:
            raise ValueError("not enough options")
        result[name] = choice
    return result


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--signals", type=Path)
    p.add_argument("--value", type=Path)
    p.add_argument("--bank", type=Path, default=HERE / "evidence/future")
    p.add_argument("--root", type=Path, default=PREV)
    a = p.parse_args()
    frozen = load_lock(a.bank)
    create = bool(a.signals)
    if create:
        if a.out.exists() and any(a.out.iterdir()):
            raise FileExistsError(a.out)
        plan = read(a.signals / "plan.json")
        head = read(a.value / "value.json")
        if (
            plan["lock"] != checksum(a.bank / "lock.json")
            or head["labels"] != list(LABELS)
            or head["sources"] != [checksum(a.signals / "complete.json")]
            or head["core"] != frozen["training"]["model"]
        ):
            raise ValueError("unrelated head")
        (a.out / "value").mkdir(parents=True)
        (a.out / "support").mkdir()
        for name in ("value.json", "head.npz"):
            copyfile(a.value / name, a.out / "value" / name)
        spec = dict(plan=plan, systems={})
    else:
        spec = load_lock(a.out)
        if spec["plan"]["lock"] != checksum(a.bank / "lock.json"):
            raise ValueError("other study")
    for n in frozen["systems"]:
        stop()
        if create:
            spec["systems"][n] = require(a.signals, n)
            copyfile(a.signals / n / "support.json.gz", a.out / "support" / (n + ".json.gz"))
        selected = decide(load_base(a.root, n), a.bank, a.out, n)
        path = a.out / "admit" / (n + ".json")
        if create:
            write(path, selected)
        elif read(path) != selected:
            raise ValueError("incorrect assignments")
        print(n, len(set(j for group in selected.values() for j in group)))
    if create:
        spec["files"] = {
            p.relative_to(a.out).as_posix(): checksum(p) for p in sorted(a.out.rglob("*")) if p.is_file()
        }
        write(a.out / "lock.json", spec)
        load_lock(a.out)
        print(checksum(a.out / "lock.json"))
