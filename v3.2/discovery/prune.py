"""Project a research knowledge DAG to exact transitive dependencies.

Works on independently scoped $p blocks produced by the emitter. Copies
original bytes only. The pruned file has no new axiom or rewritten assertion.
"""

import argparse
from pathlib import Path
import re

from metamath_generator.token_mm import TokenDatabase
from .core import check_target, Claim
from .records import checksum, guard, write, read, load
from .official import confirmed


def parse(base, full):
    if not full.startswith(base):
        raise ValueError("wrong base")
    body = full[len(base) :]
    expr = re.compile(rb"(?ms)^\$\{\n.*?^\$\}\n")
    blocks = {}
    depends = {}
    for s in expr.findall(body):
        names = re.findall(rb"(?m)^(\S+) \$p \|- ", s)
        if len(names) != 1 or b" $a " in s:
            raise ValueError("not an emitted proof")
        n = names[0].decode("ascii")
        proof = s.split(b" $= ", 1)[1].split(b" $.", 1)[0].decode("ascii").split()
        depends[n] = [t for t in proof if t in blocks]
        blocks[n] = s
    if b"".join(blocks.values()) != body:
        raise ValueError("duplicate or unexpected text")
    return blocks, depends


def closure(nodes, parents):
    seen = set()

    def visit(n):
        if n in seen:
            return
        seen.add(n)
        for dep in parents[n]:
            visit(dep)

    for n in nodes:
        visit(n)
    return seen


def prune(a):
    guard(a.base, a.full, a.out, *a.layers)
    prefix = confirmed(a.base)
    full = confirmed(a.full)
    original = a.base.read_bytes()
    blocks, parents = parse(original, a.full.read_bytes())
    nodes = {}
    for f in a.layers:
        file = f / "attempts.jsonl.gz"
        meta = read(f / "summary.json")
        if (
            confirmed(f / "widened.mm")["sha256"] != meta["certificate"]["sha256"]
            or checksum(file) != meta["sha"]
        ):
            raise ValueError("altered layer")
        for info in load(file):
            if info["steps"]:
                nodes[info["label"]] = info
    used = closure(nodes, parents)
    dependencies = used - set(nodes)
    if closure(dependencies, parents) != dependencies:
        raise ValueError("helpers depend on results")
    a.out.mkdir(parents=True, exist_ok=False)
    reports = {}
    for kind, selected in [("helper", dependencies), ("working", used)]:
        path = a.out / (kind + ".mm")
        path.write_bytes(original + b"".join(s for k, s in blocks.items() if k in selected))
        db = TokenDatabase.from_file(path)
        if db.verified_proofs != prefix["proofs"] + len(selected):
            raise ValueError("changed number of judgments")
        for n in selected & set(nodes):
            check_target(db.assertions[n], Claim.read(nodes[n]["q"]))
        reports[kind] = dict(
            proofs=len(selected),
            size=path.stat().st_size,
            sha=checksum(path),
            labels=[n for n in blocks if n in selected],
        )
    write(
        a.out / "summary.json",
        dict(
            prefix=prefix["sha256"],
            all=full["sha256"],
            kept=reports,
            dependencies={lab: deps for lab, deps in parents.items() if lab in used},
            promotions=nodes,
        ),
    )
    print({k: (r["proofs"], r["size"]) for k, r in reports.items()}, "all", len(blocks), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("base", "full", "out"):
        p.add_argument(key, type=Path)
    p.add_argument("layers", nargs="+", type=Path)
    prune(p.parse_args())
