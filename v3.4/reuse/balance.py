"""Jointly select a compact bank for reach and nonredundant use.

Only development probe observations and the previously sealed readout are read.
No new predictor is fitted. Each axis is discounted by its own observed overlap.
"""

from argparse import ArgumentParser
from pathlib import Path
from heapq import heapify, heappop, heappush
import numpy as np
from evolution.ledger import checksum, read, write, stop
from evolution.match import Table
from evolution.proof import Derivation
from .common import HERE, PREV, load_base
from .lock import load_lock
from .nominate import inputs
from .payout import features
from .policy import load
from .profiles import structural
from .tail import bitset
from .value import predict, load_value


def marginal(total, gain):
    """Relative change in (1+reach)*(1+qualified), a decreasing upper bound."""
    a, b = (v / (1 + s) for v, s in zip(gain, total, strict=True))
    return a + b + a * b


def portfolio(g, rules, scores, masks, size, discount):
    scores = np.asarray(scores, dtype=float)
    if (
        scores.shape != (len(rules), 2)
        or len(masks) != len(rules)
        or not 0 <= discount <= 1
        or not np.isfinite(scores).all()
        or (scores < 0).any()
    ):
        raise ValueError("unexpected utility")
    seen = [0, 0]
    totals = [0.0, 0.0]
    chosen = []
    history = Table(g, [])
    pool = [(-marginal(totals, s), i, 0) for i, s in enumerate(scores)]
    heapify(pool)
    while pool and len(chosen) < size:
        _, j, version = heappop(pool)
        add = [
            s * (1 - discount + discount * ((x & ~m).bit_count() / x.bit_count() if x else 1.0))
            for s, x, m in zip(scores[j], masks[j], seen, strict=True)
        ]
        if version != len(chosen):
            heappush(pool, (-marginal(totals, add), j, len(chosen)))
            continue
        if history.direct(rules[j].q) is not None:
            continue
        history.add(rules[j].q)
        chosen.append(j)
        for k, v in enumerate(add):
            seen[k] |= masks[j][k]
            totals[k] += v
    if len(chosen) != size:
        raise ValueError("insufficient candidates")
    return chosen


def decide(g, bank, selection, n, config):
    z, rows, observed = inputs(bank, n)
    support = read(selection / "support" / (n + ".json.gz"))
    z["encoding"] = structural(g, load(bank / "core"), rows)["encoding"]
    predictions = predict(load_value(selection / "value", bank / "core"), features(z, "both"))
    masks = [(bitset(x), bitset(y)) for x, y in zip(observed["strict"], support, strict=True)]
    if any(b & ~a for a, b in masks):
        raise ValueError("support outside achievements")
    actual = np.array([[a.bit_count(), b.bit_count()] for a, b in masks], dtype=float)
    entries = [Derivation.read(r["derivation"]) for r in rows]
    values = dict(product=actual, prospect=predictions[:, [0, 2]], repeat=predictions[:, [0, 3]])
    return {
        k: portfolio(g, entries, v, masks, config["quota"], config["discount"])
        for k, v in values.items()
    }


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--bank", type=Path, default=HERE / "evidence/future")
    p.add_argument("--selection", type=Path, default=HERE / "evidence/selection")
    p.add_argument("--root", type=Path, default=PREV)
    a = p.parse_args()
    old = load_lock(a.bank)
    labels = load_lock(a.selection)
    plan = {"lock": checksum(a.bank / "lock.json"), "revised": checksum(a.selection / "lock.json")}
    if labels["plan"]["lock"] != plan["lock"]:
        raise ValueError("mismatched development data")
    create = not (a.out / "lock.json").exists()
    if create and a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    if not create and load_lock(a.out)["plan"] != plan:
        raise ValueError("different predecessor")
    files = {}
    for n in old["systems"]:
        stop()
        new = decide(load_base(a.root, n), a.bank, a.selection, n, old["experiment"])
        file = "admit/" + n + ".json"
        if create:
            write(a.out / file, new)
        elif new != read(a.out / file):
            raise ValueError("selection changed")
        files[file] = checksum(a.out / file)
        print(n, len(set(j for items in new.values() for j in items)))
    if create:
        write(a.out / "lock.json", dict(plan=plan, files=files))
    print(checksum(a.out / "lock.json"))
