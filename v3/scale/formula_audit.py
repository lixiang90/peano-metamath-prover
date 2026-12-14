"""Stricter audit of intermediate conclusions ignoring the surrounding proof.

Match a formula anywhere (even an assumption) in training, modulo a consistent
renaming of variables of the same type. Also compare with the corresponding
reference proof modulo that renaming. Does not assert non-derivability.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records, write
from v3.rounds.data import public_state
from .calculus import Problem, resolve, symbols
from .intermediates import PANELS
from .outcomes import source
from .overlap import blocks, library
from .trial import fingerprint, load_lock


def key(tokens, types):
    names = {}
    return tuple(
        names.setdefault(v, (types.get(v, "var"), len(names)))
        if v in types or v.startswith("scale-dummy-")
        else v
        for v in tokens
    )


def formulas(root, r):
    obs = r["observation"]
    vs = obs["variable_types"]
    parser, lib = library(root / "warm" / r["family"])
    p = Problem(lib, public_state(obs, parser, r["id"]))
    state = p.root
    for label in r["steps"]:
        state = p.apply(state, label)
        if state is None:
            raise ValueError("invalid proof")
    if state.goals or (env := p.fill(state, lambda: None)) is None:
        raise ValueError("open proof")
    yield key(obs["goal"].split(), vs)
    for premise in obs["premises"]:
        yield key(premise.split(), vs)
    for i, label in enumerate(r["steps"]):
        if i and not label.startswith("@"):
            rule = lib.compile(label, i)
            yield key(symbols(resolve(rule.conclusion, env), {}), vs)


def init(root, keys):
    global WORK
    WORK = root, keys


def scan(lines):
    root, keys = WORK
    hits = set()
    for line in lines:
        for k in formulas(root, json.loads(line)):
            if k in keys:
                hits.add(k)
    return len(lines), hits


def examine(root, lockfile, labels, audit, report, workers):
    lock = load_lock(root, lockfile)
    info = read(audit)
    if (
        info["claims"] != checksum(root / "claims.jsonl")
        or info["lock"] != fingerprint(lockfile)
        or info["audit"] != checksum(labels)
    ):
        raise ValueError("stale claim audit")
    rows = records(root / "claims.jsonl")
    by_id = {r["id"]: r for r in rows}
    if len(by_id) != len(rows):
        raise ValueError("duplicate claim result")
    keys = set()
    for tag in PANELS:
        panel = lock["spec"]["panels"][tag]
        for item in source(root, panel["split"], False, labels):
            r = by_id[item["id"]]
            if r["panel"] != tag:
                raise ValueError("wrong panel")
            if not r["claims"]:
                continue
            reference = set(formulas(root, item))
            for c in r["claims"]:
                k = key(c["formula"].split(), item["observation"]["variable_types"])
                keys.add(k)
                c["key"] = k
                c["reference_mod_rename"] = k in reference
                if c["reference"] and k not in reference:
                    raise ValueError("lost reference")
    print("conclusion shapes", len(keys), flush=True)
    seen = set()
    total = 0
    with ProcessPoolExecutor(workers, initializer=init, initargs=(root, keys)) as pool:
        for name, manifest in read(labels)["training"].items():
            f = root / "data" / (name + ".jsonl")
            if checksum(f) != manifest["sha256"]:
                raise ValueError("training bytes changed")
            n = 0
            with f.open("rb") as stream:
                for count, hits in pool.map(scan, blocks(stream)):
                    n += count
                    seen.update(hits)
            if n != manifest["counts"]["programs_reconstructed"]:
                raise ValueError("not all programs checked")
            total += n
            print(name, total, len(seen), flush=True)
    stats = defaultdict(Counter)
    for r in rows:
        for c in r["claims"]:
            c["formula_in_training"] = c.pop("key") in seen
            if c["trained_in"] and not c["formula_in_training"]:
                raise ValueError("disagreement with context audit")
        novel = [c for c in r["claims"] if not c["formula_in_training"]]
        outside = [c for c in novel if not c["reference_mod_rename"]]
        counts = dict(
            n=1,
            solved=int(bool(r["proof"])),
            candidate=int(bool(r["claims"])),
            unmatched=int(bool(novel)),
            also_outside_reference=int(bool(outside)),
            two_or_more=int(any(len(c["used"]) >= 2 for c in outside)),
        )
        for k in [
            r["panel"],
            r["panel"] + "/" + r["group"],
            r["panel"] + "/" + r["family"],
        ]:
            stats[k].update(counts)
    dest = root / "formula_claims.jsonl"
    write(dest, rows)
    save(
        report,
        dict(
            panels=stats,
            claims=checksum(dest),
            parent=fingerprint(audit),
            training_rows=total,
            signatures=len(keys),
            unmatched=len(keys - seen),
        ),
    )
    for k in PANELS:
        print(k, stats[k])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("overlap", type=Path)
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args()
    here = Path(__file__).parent
    examine(
        a.root,
        here / "frozen.json",
        a.overlap,
        here / "intermediates.json",
        here / "formula_audit.json",
        a.workers,
    )
