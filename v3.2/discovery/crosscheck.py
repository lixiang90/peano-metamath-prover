"""Replay both arms of a paired discovery run, recompute the original analysis."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

from .cascade import summarize
from .core import Arena, Claim, Game, emit
from .mutate import Proposal
from .official import confirmed
from .produce import one
from .records import check_time, checksum, guard, load, read, write


def check(a):
    guard(a.base, a.folder, a.before, a.after, a.out, *a.exclude)
    m = read(a.folder / "analysis.json")
    ledger = a.folder / "ledger.jsonl.gz"
    distinct = a.folder / "distinct.jsonl.gz"
    if checksum(ledger) != m["ledger"] or checksum(distinct) != m["distinct"]:
        raise ValueError("ledger modified")
    old = set()
    for d in a.exclude:
        for r in load(d if d.is_file() else d / "selected.jsonl.gz"):
            old.add(r["id"])
    if m["history"] != len(old):
        raise ValueError("history mismatch")
    seen = {}
    totals = Counter()
    for row in load(ledger):
        totals[row["seed"]] += 1
        seen.setdefault(row["id"], (row["seed"], row["index"]))
    if (
        len(seen) != m["unique"]
        or sum(totals.values()) != m["raw"]
        or sum(x["attempts"] for x in m["hist"].values()) != m["attempts"]
        or any(totals[int(k)] != v.get("targets", 0) for k, v in m["hist"].items())
    ):
        raise ValueError("incorrect counting")
    rows = list(load(distinct))
    if len(rows) != len(seen) or [r["id"] for r in rows] != list(seen):
        raise ValueError("missing or duplicated judgments")
    checked = {}
    older = set()
    for side, source, expect in zip(
        ("before", "after"), (a.before, a.after), m["libraries"][1:], strict=True
    ):
        lib = Arena(a.base, source)
        if lib.base != expect:
            raise ValueError("library changed")
        if side == "before":
            older = set(lib.labels)
        else:
            delta = set(lib.labels) - older
            if delta != set(m["prefix"]):
                raise ValueError("intervention mismatch")
        folder = a.folder / side
        signed = confirmed(folder / "found.mm")
        cert = read(folder / "summary.json")["certificate"]
        digest = sha256(lib.text.encode("utf8"))
        metrics = Counter()
        for i, row in enumerate(rows):
            if not i % 40:
                check_time()
            q = Claim.read(row["q"])
            k = row["id"]
            if q.facts or q.identity() != k or (row["seed"], row["index"]) != seen[k]:
                raise ValueError("not the first occurrence of a closed claim")
            outcome = row[side]
            path = outcome["steps"]
            mode = outcome["mode"]
            metrics[mode] += 1
            if bool(path) != (mode in ("chart", "direct", "structural")):
                raise ValueError("unsupported outcome")
            if bool(one(Game(lib, q))) != (mode == "direct"):
                raise ValueError("direct solution classification changed")
            if not path:
                continue
            if mode == "structural":
                claim = Claim.read(row["raw"])
                tested = Proposal(**row["source"])
                # The source is stored as JSON, so rebuild tuples using the canonical data.
                from .core import freeze

                rebuilt = Proposal(**{k: freeze(v) for k, v in row["source"].items()})
                if rebuilt.expand(lib)[0] != claim or claim.facts != lib_claim(lib, tested, claim):
                    raise ValueError("wrong parent")
                join = [tested.source, *(s for p in outcome["inside"] for s in p)]
                composed = [s for atom in row["expose"] for s in (join if atom == "@0" else [atom])]
                if composed != path:
                    raise ValueError("broken provenance")
                assert len(claim.facts) == len(outcome["inside"])
                for g, seq in zip(claim.facts, outcome["inside"], strict=True):
                    atom = Claim(g, (), claim.types, claim.distinct)
                    if not Game(lib, atom).complete(seq):
                        raise ValueError("unproven intermediate statement")
            label = "closed." + k
            if label in lib.raw.assertions:
                label = "replicate." + k
            digest.update(emit(lib, q, path, label).encode("utf8"))
            metrics["solved"] += 1
        if not (
            signed["sha256"] == cert["sha256"] == digest.hexdigest()
            and metrics["solved"] == cert["proofs"] == signed["proofs"] - lib.raw.verified_proofs
        ):
            raise ValueError("byte reconstruction failed")
        checked[side] = dict(stats=metrics, certificate=cert)
        print(side, metrics, flush=True)
    fresh = summarize(rows, old, delta)
    if fresh != m["groups"]:
        raise ValueError("incorrect treatment effect")
    write(a.out, dict(checked=checked, ledger=m["ledger"], data=m["distinct"], groups=fresh))


def lib_claim(lib, tested, claim):
    from .core import rename, freeze

    q = lib.rules_as_claims[tested.source]
    sub = {tested.slot: freeze(tested.value)}
    if rename(q.goal, sub) != claim.goal:
        raise ValueError("parent substitution mismatch")
    return rename(q.facts, sub)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "before", "after", "folder", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--exclude", nargs="*", type=Path, default=[])
    check(p.parse_args())
