"""Isolate scoped axioms from a local Metamath source.

The database passed to the experiment has no proof statement, proof body,
title, comment, named problem or orphaned hypothesis. The order and
interfaces of $a statements are checked after building the compact base.
"""

import argparse
import re
import subprocess
from collections import Counter
from contextlib import nullcontext
from pathlib import Path

from metamath_generator.token_mm import TokenDatabase

from .ledger import EXE, ROOT, atomic, checksum, guard, read, write

SOURCES = {
    "pa": ROOT / "formal/peano-pa-plus.mm",
    "pi": ROOT / "v3/lean/dependent-pi.mm",
    **{n: EXE.parent / (n + ".mm") for n in ("miu", "set", "iset", "nf", "hol", "ql")},
}


def strip(path, home, audit):
    path = path.resolve(strict=True)
    if not path.is_relative_to(home):
        raise ValueError("include outside source")
    name = path.relative_to(home).as_posix()
    if name in audit["inputs"]:
        return ""
    audit["inputs"][name] = checksum(path)
    # Remove comments, then all explicit proof statements, before parsing.
    raw = path.read_text(encoding="utf-8-sig")
    raw = re.sub(r"(?s)(?<!\S)\$\(\s.*?\$\)(?!\S)", " ", raw)
    if "$(" in raw or "$)" in raw:
        raise ValueError("unbalanced comment")
    raw, n = re.subn(r"(?s)(?<!\S)[A-Za-z0-9._-]+\s+\$p\s+.*?\$\.(?!\S)", " ", raw)
    audit["removed_proofs"] += n
    raw, n = re.subn(r"(?s)(?<!\S)[A-Za-z0-9._-]+\s+\$a\s+statement\s+.*?\$\.(?!\S)", " ", raw)
    audit["removed_metadata"] += n
    if "$p" in raw.split() or "$=" in raw.split():
        raise ValueError("proof survived removal")
    return re.sub(
        r"(?<!\S)\$\[\s+([^\s$]+)\s+\$\](?!\S)", lambda m: strip(path.parent / m[1], home, audit), raw
    )


def signature(a):
    return (
        a.label,
        a.kind,
        a.expression,
        tuple((h.kind, h.expression) for h in a.hypotheses),
        a.disjoints,
    )


def reduce_source(db, assertions):
    assertions = list(assertions)
    used = set()
    blocked = db.variables | db.constants | db.labels
    prefix = "v33h"
    while any(n.startswith(prefix) for n in blocked):
        prefix += "z"
    blocks = []
    for j, a in enumerate(assertions):
        if a.kind != "$a" or a.expression[0] == "statement":
            raise ValueError("axioms only")
        tokens = ["${"]
        fields = tuple(a.variable_types)
        if fields:
            tokens.extend(("$v", *fields, "$."))
        for i, h in enumerate(a.hypotheses):
            tokens.extend((prefix + f"{j}.{i}", h.kind, *h.expression, "$."))
            used.update(h.expression)
        for x, y in sorted(a.disjoints):
            tokens.extend(("$d", x, y, "$."))
        used.update(a.expression)
        tokens.extend((a.label, "$a", *a.expression, "$.", "$}"))
        blocks.append(" ".join(tokens))
    header = "$c " + " ".join(sorted(db.constants & used)) + " $."
    data = header + "\n" + "\n".join(blocks) + "\n"
    clean = TokenDatabase.from_text(data)
    if list(map(signature, assertions)) != list(map(signature, clean.assertions.values())):
        raise ValueError("changed axiom interface")
    return data


_checker_lock = None


def select_checker_lock(lock):
    global _checker_lock
    _checker_lock = lock


def verify(file, exe=EXE, timeout=120):
    file = Path(file).resolve(strict=True)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.mm", file.name):
        raise ValueError("unsafe filename")
    before = checksum(file)
    db = TokenDatabase.from_file(file)
    with _checker_lock if _checker_lock is not None else nullcontext():
        proc = subprocess.run(
            [str(Path(exe).resolve(strict=True))],
            input=(f"set scroll continuous\nread {file.name}\nverify proof *\nexit\n").encode("ascii"),
            cwd=file.parent,
            capture_output=True,
            timeout=timeout,
        )
    log = proc.stdout + proc.stderr
    receipt = file.with_suffix(".log")
    atomic(receipt, log)
    if (
        proc.returncode
        or b"All proofs in the database were verified" not in log
        or b"?Error" in log
        or b"?Sorry" in log
        or b"incomplete" in log.lower()
        or checksum(file) != before
    ):
        raise ValueError(f"official verification failed {file}: {log[-720:]!r}")
    status = dict(
        file=file.name,
        sha=before,
        proofs=db.verified_proofs,
        axioms=len(db.assertions) - db.verified_proofs,
        verifier=checksum(exe),
        log=checksum(receipt),
    )
    write(file.with_suffix(".verified.json"), status)
    return status


def export(source, out, turnstile="|-", exclude=(), official=False):
    source = Path(source)
    audit = dict(inputs={}, removed_proofs=0, removed_metadata=0)
    raw = strip(source, source.parent.resolve(), audit)
    db = TokenDatabase.from_text(raw)
    banned = set(exclude)
    keep = [
        a
        for a in db.assertions.values()
        if not banned.intersection(a.expression)
        and not any(banned.intersection(h.expression) for h in a.hypotheses)
    ]
    base = reduce_source(db, keep)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "axioms.mm"
    if path.exists() and path.read_bytes() != base.encode("utf8"):
        raise ValueError("base already exists with different rules")
    atomic(path, base.encode("utf8"))
    arity = Counter(len(r.essential) for r in keep if r.expression[0] == turnstile)
    if not arity:
        raise ValueError("no logical rules for this judgment")
    audit.update(
        excluded=sorted(banned),
        omitted=len(db.assertions) - len(keep),
        axioms=len(keep),
        logic=sum(arity.values()),
        premises=arity,
        judgment=turnstile,
        sha=checksum(path),
    )
    if official:
        audit["check"] = verify(path)
    write(out / "origin.json", audit)
    return audit


def base_db(folder):
    info = read(folder / "origin.json")
    source = folder / "axioms.mm"
    if checksum(source) != info["sha"]:
        raise ValueError("basis changed")
    db = TokenDatabase.from_file(source)
    if (
        db.verified_proofs
        or len(db.assertions) != info["axioms"]
        or any(r.kind != "$a" or r.expression[0] == "statement" for r in db.assertions.values())
    ):
        raise ValueError("unexpected input")
    return db, info


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument(
        "inputs", nargs="+", help="names of built-in local sources or paths to other .mm files"
    )
    p.add_argument("--judgment", default="|-")
    p.add_argument("--exclude", nargs="*", default=[])
    p.add_argument("--verify", action="store_true")
    a = p.parse_args()
    sources = [(n if n in SOURCES else Path(n).stem, SOURCES.get(n, Path(n))) for n in a.inputs]
    guard(a.output, EXE, *[s if s.parent != ROOT / "formal" else s.parent for n, s in sources])
    for n, s in sources:
        print(n, export(s, a.output / n, a.judgment, a.exclude, a.verify))
