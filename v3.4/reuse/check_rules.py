"""Certify and summarize arbitrary collections of flat machine discoveries."""

from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter, process_time

from evolution.ledger import EXE, checksum, key, read, stop, write
from evolution.proof import Derivation, Packet
from evolution.study import basis
from evolution.terms import Clause

from .certify import certify
from .common import bases, cli, declare, finish, load_base, origins, parallel, pending, require, seal


def contents(src, n, kind, extra=None):
    folder = src / n
    if kind == "pressure":
        for row in read(folder / "proofs.json.gz"):
            yield Derivation.read(row)
    elif kind == "catalog":
        for entry in read(folder / "catalog.json.gz"):
            yield Derivation.read(entry["derivation"])
    elif kind == "library":
        for file in ("baseline.json.gz", "library.json.gz"):
            for entry in read(folder / file):
                yield Derivation.read(entry)
    elif kind == "reproof":
        qs = read(extra / n / "conjectures.json.gz")
        answers = read(folder / "answers.json.gz")
        for q, (answer, _) in zip(qs, answers, strict=True):
            if answer[0]:
                yield Derivation(Clause.read(q["q"]), tuple(answer[0]))
        yield from contents(src, n, "catalog")
    else:
        raise ValueError("wrong format")


def audit(job):
    a, n, plan = job
    tic, cpu = perf_counter(), process_time()
    folder = a.out / n
    g = load_base(a.root, n)
    base = basis(a.root, n)
    if (
        require(a.source, n)["base"] != g.info["sha"]
        or checksum(a.source / "complete.json") != plan["source"]
    ):
        raise ValueError("mixed source")
    if a.extra:
        require(a.extra, n)
        if checksum(a.extra / "complete.json") != read(a.source / "plan.json")["source"]:
            raise ValueError("different conjectures")
    proofs = list(contents(a.source, n, a.kind, a.extra))
    checks = []
    for k in range(0, len(proofs), a.chunk):
        stop(a.out)
        packet = Packet(base, g)
        for d in proofs[k : k + a.chunk]:
            packet.append(d)
        checks.append(certify(packet, folder, "records" + str(k), a.official))
    if sum(x["proofs"] for x in checks) != len(proofs):
        raise ValueError("not every claim was certified")
    write(folder / "proofs.json", checks)
    info = dict(
        system=n,
        plan=key(plan),
        base=g.info["sha"],
        proofs=len(proofs),
        rejected=sum(c["rejected_once"] for c in checks),
        seconds=perf_counter() - tic,
        cpu=process_time() - cpu,
    )
    seal(folder, info, ["proofs.json"])
    return n, len(proofs), info["rejected"], round(info["seconds"], 1)


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("source", type=Path)
    p.add_argument("--kind", choices=["catalog", "reproof", "library", "pressure"], default="library")
    p.add_argument("--extra", type=Path)
    p.add_argument("--official", action="store_true")
    p.add_argument("--chunk", type=int, default=1024)
    a = p.parse_args()
    if (a.kind == "reproof") != bool(a.extra):
        raise ValueError("reproof needs its question file")
    plan = dict(
        origins=origins(a),
        source=checksum(a.source / "complete.json"),
        kind=a.kind,
        extra=checksum(a.extra / "complete.json") if a.extra else None,
        checker=checksum(EXE) if a.official else None,
        chunk=a.chunk,
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(audit, jobs, [*bases(a), a.out, a.source, EXE, *([a.extra] if a.extra else [])], a.workers)
    finish(a.out, a.systems)
