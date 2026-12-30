"""Normalize discovery histories without reading any weights or external tasks."""

from collections import Counter
import gzip
from hashlib import sha256

from .core import Claim
from .horizon import label, read_world
from .official import confirmed
from .prune import parse
from .records import checksum, load, read


def legacy(folder):
    """Load a trajectory already authenticated by lineage.audit."""
    info = read(folder / "lineage.json")
    rounds = []
    for g in info["rounds"]:
        j = g["generation"]
        batch = folder / f"batch{j}"
        shelf = folder / f"shelf{j}"
        summary = read(batch / "summary.json")
        report = read(shelf / "summary.json")
        if (
            confirmed(shelf / "snapshot.mm")["sha256"] != g["output"]
            or confirmed(batch / "found.mm")["sha256"] != report["source"]
            or g["input"] != summary["library"]
            or report["kept"] != g["kept"]
            or checksum(batch / "ledger.jsonl.gz") != summary["ledger"]
        ):
            raise ValueError("unverified legacy generation")
        config = {k: summary[k] for k in ("cap", "rounds", "preference")}
        records = []
        for r in load(batch / "ledger.jsonl.gz"):
            trials = r.pop("trials")
            last = trials[-1]
            records.append(
                dict(
                    r,
                    config=config,
                    mode=last["mode"],
                    steps=last["steps"],
                    trials=[o["mode"] for o in trials],
                )
            )
        rounds.append(
            dict(
                seed=summary["seed"],
                generation=j,
                records=records,
                kept=g["kept"],
                pool=[{k: r[k] for k in ("q", "id", "seed", "index")} for r in records],
                parent=g["input"],
                output=g["output"],
                decisions={k: v["decision"] for k, v in report["reasons"].items()},
                quota=report["limit"],
                screening="lottery" if "lottery" in report else "short",
            )
        )
    body = (folder / f"shelf{len(rounds)}/snapshot.mm").read_bytes()
    return rounds, body


def current(folder, start):
    info = read_world(folder)
    spec = info["spec"]
    rounds = []
    count = start.count(b" $p ")
    for g in info["rounds"]:
        j = g["generation"]
        rows = list(load(folder / f"g{j}.jsonl.gz"))
        pool = list(load(folder / f"p{j}.jsonl.gz"))
        if (
            len(rows) != g["attempted"]
            or len(pool) != g["hypotheses"]
            or Counter(t["mode"] for t in rows) != g["outcomes"]
            or sum(c["proofs"] - count for c in g["proofs"]) != g["solved"]
        ):
            raise ValueError("missing public evidence")
        count += len(g["kept"])
        rounds.append(
            dict(
                seed=g["seed"],
                generation=j,
                records=rows,
                kept=g["kept"],
                pool=pool,
                parent=g["parent"],
                output=g["output"],
                decisions=g["decisions"],
                quota=spec["quota"],
                screening=spec["screening"],
            )
        )
    return rounds, start + gzip.decompress((folder / "suffix.mm.gz").read_bytes())


def history(folder, initial):
    start = initial.read_bytes()
    if (folder / "world.json").is_file():
        rounds, body = current(folder, start)
    else:
        rounds, body = legacy(folder)
    if confirmed(initial)["sha256"] != rounds[0]["parent"]:
        raise ValueError("unrecognized start")
    blocks, parents = parse(start, body)
    digest = sha256(start)
    known = set()
    order = []
    for i, g in enumerate(rounds, 1):
        if g["parent"] != digest.hexdigest() or g["generation"] != i:
            raise ValueError("incorrect generation")
        observed = {r["id"]: r["q"] for r in g["pool"]}
        if len(observed) != len(g["pool"]):
            raise ValueError("duplicate proposal")
        records = {r["id"]: r for r in g["records"]}
        if len(records) != len(g["records"]):
            raise ValueError("duplicate current proof")
        for k, r in records.items():
            calls = {n for n in r["steps"] if n.startswith("closed.")}
            if Claim.read(r["q"]).identity() != k or r["q"] != observed[k] or not calls <= known:
                raise ValueError("changed statement or look-ahead in proof")
        if (
            {label(r) for r in records.values() if r["mode"] == "structural"} != set(g["decisions"])
            or {n for n, d in g["decisions"].items() if d == "kept"} != set(g["kept"])
            or set(g["kept"]) & known
        ):
            raise ValueError("inconsistent screening decisions")
        for n in g["kept"]:
            row = records[n.removeprefix("closed.")]
            calls = Counter(t for t in row["steps"] if t in known)
            if Counter(parents[n]) != calls or label(row) != n:
                raise ValueError("reported dependencies disagree with verified file")
            digest.update(blocks[n])
            order.append(n)
        known.update(g["kept"])
        if digest.hexdigest() != g["output"]:
            raise ValueError("wrong chronological snapshot")
    if order != list(blocks):
        raise ValueError("unknown or missing addition")
    return rounds, blocks
