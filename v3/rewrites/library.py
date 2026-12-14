"""Produce and verify PA+ prerequisites for variable-length, premise-free rewrites."""

import argparse
import os
from pathlib import Path
from shutil import copyfileobj
import subprocess
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.library import source_digest
from pa_prover_v21.strategy import Task, induction_plan
from v3.boundary.equations import Equations, Law
from v3.boundary.recheck import contract
from v3.boundary.witness import WitnessBuilder
from v3.depth.divisibility import theorem
from v3.depth.panel import add, mul
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum
from v3.synthesis.rules import derive, schemas

BASE = (
    "chain",
    "flip",
    "add_eq",
    "mul_eq",
    "multiple",
    "square",
    "double",
    "add_assoc",
    "add_comm",
    "mul_assoc",
    "distribute",
)
LAWS = (*BASE, "mul_comm")


def rules(db):
    old = schemas(db)
    a, b = map(N, "ab")
    target = theorem(
        "rewrite_mul_comm", [], eq(mul(a, b), mul(b, a)), {"a": "term", "b": "term"}
    )
    return {k: old[k] for k in BASE} | {
        "mul_comm": target,
        "refl": db.logical_assertions["eq-refl"],
    }


def multiplication(db, target):
    """Derive S(x)*y=x*y+y and x*y=y*x by two explicit inductions plus prerequisites."""
    b = WitnessBuilder(db, target.variable_types)
    engine = Equations(b, perf_counter() + 300)
    x, y = map(N, "xy")
    engine.catalog["add_comm"] = Law(
        "add_comm", add(x, y), add(y, x), ("x", "y"), ("zero_add", "succ_add")
    )
    engine.catalog["left"] = Law(
        "left", mul(N("S", x), y), add(mul(x, y), y), ("x", "y")
    )
    a, n = b.fresh(), b.fresh()
    goal = eq(mul(N("S", a), n), add(mul(a, n), n))
    plan = induction_plan(b, Task(goal, ()), n.op)
    base = engine.close(plan.base, ())
    normalize = engine.normalizer((), plan.step_fact)
    left, right = map(normalize, plan.step.args)
    k = plan.x
    p = mul(a, k)

    def assoc(i, j):
        return engine.law_instance("add_assoc", {"x": p, "y": i, "z": j})

    swap = engine.law_instance("add_comm", {"x": k, "y": a})
    mid = b.trans(assoc(k, a), b.congr("+", (b.refl(p), swap)))
    mid = b.trans(mid, b.sym(assoc(a, k)))
    step = engine.bridge(left, b.congr("S", (mid,)), right)
    proof = plan.finish(b, base, step)
    if proof.assumptions or proof.formula != goal:
        raise ValueError("invalid successor lemma")
    engine.proved["left"] = {"x": a, "y": n}, proof
    engine.catalog["mul_comm"] = Law(
        "mul_comm", mul(x, y), mul(y, x), ("x", "y"), ("zero_mul", "left")
    )
    result = engine.law_instance("mul_comm", {"x": N("a"), "y": N("b")})
    if result is None or result.assumptions:
        raise ValueError("multiplication is not proved")
    return b, result


def posix(path, wsl):
    path = path.resolve()
    if wsl:
        return f"/mnt/{path.drive[0].lower()}/" + "/".join(path.parts[1:])
    return path.as_posix()


def verify(path, exe, wsl=False, timeout=480):
    """Check the whole file including the original definitions and every prerequisite."""
    path, exe = map(Path, (path, exe))
    if wsl and os.name != "nt":
        raise ValueError("use --wsl only for Windows paths")
    command = (["wsl.exe", "-d", "Ubuntu", "--exec"] if wsl else []) + [posix(exe, wsl)]
    digest = checksum(path)
    cmd = f'set scroll continuous\nread "{posix(path, wsl)}"\nverify proof *\nexit\n'.encode()
    run = subprocess.run(
        command,
        cwd=SOURCE.resolve().parent,
        capture_output=True,
        input=cmd,
        timeout=timeout,
    )
    log = run.stdout + run.stderr
    output = path.with_suffix(".log")
    output.write_bytes(log)
    if (
        run.returncode
        or b"?Error" in log
        or b"All proofs in the database were verified" not in log
        or digest != checksum(path)
    ):
        raise ValueError(f"verification failed, see {output}")
    return {
        "sha256": digest,
        "log": checksum(output),
        "verifier": checksum(exe),
        "source": source_digest(SOURCE),
        "verification": "passed",
    }


def build(out, cache=None):
    out.mkdir(parents=True, exist_ok=True)
    db = parse(SOURCE)
    catalog = rules(db)
    parts = {}
    with (out / "library.mm").open("wb") as dest:
        dest.write(f"$[ {SOURCE.name} $]\n".encode())
        for name in LAWS:
            target = catalog[name]
            path = out / f"{name}.mm"
            if cache and name in BASE and (cache / path.name).is_file():
                path = cache / path.name
            elif not path.exists():
                engine, proof = (
                    multiplication(db, target)
                    if name == "mul_comm"
                    else derive(db, name, target)
                )
                engine.export(proof, target, path)
            raw = path.read_bytes().replace(b"\r\n", b"\n")
            contract(raw, target)
            parts[name] = checksum(path)
            # Every law is its own closed Hilbert proof with fresh internal labels.
            raw = raw.replace(b"v21_result", target.name.encode())
            dest.write(
                raw.replace(b"v21_", f"rew_{name}_".encode()).replace(
                    b"zzv", f"rwv_{name}_".encode()
                )
            )
            print(name, len(raw), flush=True)
    return parts


def attach(root, out):
    prefix = root / "library.mm"
    info = read(root / "library.json")
    if (
        info["verification"] != "passed"
        or info["source"] != source_digest(SOURCE)
        or info["sha256"] != checksum(prefix)
        or info["log"] != checksum(root / "library.log")
        or set(info["laws"]) != set(LAWS)
    ):
        raise ValueError("changed PA+ library")
    with prefix.open("rb") as src:
        copyfileobj(src, out)
    return info


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--cache", type=Path, help="previous v3.synthesis.rule exports")
    p.add_argument("--metamath", required=True, type=Path)
    p.add_argument("--wsl", action="store_true")
    a = p.parse_args()
    parts = build(a.out, a.cache)
    info = verify(a.out / "library.mm", a.metamath, a.wsl)
    save(a.out / "library.json", {**info, "laws": parts})
    print(info)
