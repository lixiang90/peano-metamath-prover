"""Rebuild random forests, certify all machine statements in bounded batches."""

from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter, process_time

from evolution.ledger import EXE, checksum, key, read, stop, write
from evolution.narrow import verify as independent
from evolution.proof import Packet
from evolution.study import basis
from evolution.validation import checked

from .common import (
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    seal,
    witnesses,
)
from .generate import validate


def certify(packet, folder, label, official, keep=False):
    if not packet.n:
        raise ValueError("empty certificate")
    other = independent(b"".join(packet.parts).decode("utf8").split())
    if other["proofs"] != packet.n:
        raise ValueError("independent checker disagreement")
    status = checked(packet, folder, label, official, keep=keep)
    if official and status["axioms"] != other["axioms"]:
        raise ValueError("different axiom counts")
    return dict(
        **status,
        independent=other,
        rejected_once=(folder / (label + ".rejected.json")).exists(),
    )


def audit(job):
    a, n, plan = job
    wall = perf_counter()
    cpu = process_time()
    folder = a.out / n
    g = load_base(a.root, n)
    base = basis(a.root, n)
    info = validate(a.source, n)
    if info["base"] != g.info["sha"] or checksum(a.source / "complete.json") != plan["source"]:
        raise ValueError("incompatible data")
    if (
        checksum(a.source / "hidden" / n / "receipt.json")
        != read(a.source / "complete.json")["hidden"][n]
    ):
        raise ValueError("incompatible witnesses")
    items = witnesses(a.source, n)
    records = []
    for i in range(0, len(items), a.chunk):
        stop(a.out)
        packet = Packet(base, g)
        for item in items[i : i + a.chunk]:
            packet.append(item)
        records.append(certify(packet, folder, "corpus" + str(i), a.official))
    write(folder / "proofs.json", records)
    proofs = sum(x["proofs"] for x in records)
    if proofs != info["size"]:
        raise ValueError("incomplete check")
    note = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        proofs=proofs,
        rejected=sum(r["rejected_once"] for r in records),
        seconds=perf_counter() - wall,
        cpu=process_time() - cpu,
    )
    seal(folder, note, ["proofs.json"])
    return n, proofs, note["rejected"], round(note["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path)
    p.add_argument("--official", action="store_true")
    p.add_argument("--chunk", type=int, default=3072)
    a = p.parse_args()
    plan = dict(
        origins=origins(a),
        source=checksum(a.source / "complete.json"),
        checker=checksum(EXE) if a.official else None,
        chunk=a.chunk,
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(audit, jobs, [*bases(a), a.source, a.out, EXE], a.workers)
    finish(a.out, a.systems)
