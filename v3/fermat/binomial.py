"""Positive PA certificates for the mixed part of a binomial.

Find m with (x+z)^n = x^n+z^n+m*k. A nested Horner interpretation
extends the verified univariate solver. Generalize the second variable only
after proving all differences of the first. Formal derivations use no
subtraction, division, modular predicate, or additional arithmetic axiom.
"""

import argparse
from dataclasses import dataclass
from functools import reduce
from itertools import combinations
from math import comb, gcd
from pathlib import Path
import sys

from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq, replace
from pa_prover_v21.strategy import Task, induction_plan
from v3.boundary.recheck import contract
from v3.depth.certificates import declarations
from v3.depth.divisibility import theorem
from v3.depth.panel import add, mul
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum
from v3.rewrites.library import attach, verify
from v3.rewrites.proof import TYPES, compiler

from .binary import literal
from .compact import Compact, prove_pair
from .compressed import export
from .differences import X, Y, derive, discharge, discover, import_algebra
from .induction import ZERO, power
from .polynomial import Normalizer, difference, divisor, horner, plus, product, trim

Z = N("x2")
HERE = Path(__file__).parent


def vector(a):
    if isinstance(a, int) and a >= 0:
        return (a,) if a else ()
    if isinstance(a, Coefficient):
        return a.terms
    raise ValueError("expected nonnegative coefficient")


def compact(v):
    v = trim(v)
    if len(v) <= 1:
        return v[0] if v else 0
    return Coefficient(v)


@dataclass(frozen=True)
class Coefficient:
    """Nonconstant coefficient in Z, with ordinary integers as constants."""

    terms: tuple

    def __post_init__(self):
        if len(self.terms) < 2 or not self.terms[-1] or min(self.terms) < 0:
            raise ValueError("noncanonical coefficient")

    def __add__(self, other):
        return compact(plus(self.terms, vector(other)))

    __radd__ = __add__

    def __mul__(self, other):
        return compact(product(self.terms, vector(other)))

    __rmul__ = __mul__


def nested(x, z, a):
    if not a:
        return ZERO
    c = horner(z, vector(a[0]))
    if len(a) == 1:
        return c
    v = mul(x, nested(x, z, a[1:]))
    return add(v, c) if a[0] else v


class Bivariate(Normalizer):
    def __init__(self, b, x, z, lemmas):
        if x == z:
            raise ValueError("need two distinct variables")
        self.z = z
        self.low = Normalizer(b, z, lemmas)
        super().__init__(b, x, lemmas)

    def literal(self, k):
        return self.low.h(vector(k))

    def h(self, a):
        return nested(self.x, self.z, a)

    def plus(self, u, v):
        return self.low.merge_pair(vector(u), vector(v))

    def times(self, u, v):
        return self.low.multiply_pair(vector(u), vector(v))

    def normalize(self, t):
        if t == self.z:
            return (compact((0, 1)),), self.b.sym(self.unit(t))
        return super().normalize(t)


def mixed(n):
    if type(n) is not int or n < 2:
        raise ValueError("mixed part needs degree at least two")
    return (0, *(compact((0,) * (n - i) + (comb(n, i),)) for i in range(1, n)))


def modulus(a):
    """GCD of mixed forward differences at the origin. Only a conjecture."""
    m = 0
    while a:
        m = gcd(m, divisor(vector(a[0])))
        a = difference(a)
    return m


def divide(a, c):
    if c < 1 or any(k % c for p in a for k in vector(p)):
        raise ValueError("nonintegral coefficient")
    return tuple(compact(tuple(k // c for k in vector(p))) for p in a)


def split(a, m):
    if m < 2 or not a or a[0] or any(p and vector(p)[0] for p in a):
        raise ValueError("positive mixed terms only")
    d = difference(a)
    border = vector(d[0])
    residual = (0, *d[1:]) if len(d) > 1 else ()
    c = gcd(m, *(k for v in residual for k in vector(v)))
    if divisor(border) % m:
        raise ValueError("invalid modulus on the boundary")
    return border, c, divide(residual, c)


def border_proof(b, lemmas, coeffs, m, trace, table=None):
    """Supply the one-variable boundary A(z) in the difference in x."""
    if not coeffs or coeffs[0]:
        raise ValueError("boundary not anchored at zero")
    if not any(k % m for k in coeffs):
        v = horner(Z, tuple(k // m for k in coeffs))
        return b.refl(mul(literal(m), v)), v, None
    rows = discover(horner(X, coeffs), False, m)
    if table is None:
        previous = None
        for row in reversed(rows):
            previous, _ = derive(
                b, lemmas, row, horner(X, row.target.polynomial), previous
            )
    else:
        name = table[coeffs, m]
        previous = b.ax(name, dict(x0=X, x1=Y))
        trace["proved_as"] = name
    trace["boundary_moduli"] = [s.target.modulus for s in rows]
    aux = b.forall_elim(previous, Z)
    u = b.fresh()
    return b.hyp(replace(aux.formula.args[1], Y, u)), u, (aux, u)


def multiple(b, lemmas, a, m, history, table=None):
    border, c, residual = split(a, m)
    r = m // c
    info = dict(
        degree=len(a) - 1,
        modulus=m,
        coefficients=list(map(vector, a)),
        border=border,
        factor=c,
        remainder=r,
        boundary_moduli=[],
    )
    history.append(info)
    t = nested(X, Z, a)
    M = literal(m)
    goal = N("forall", X, N("exists", Y, eq(t, mul(M, Y))))
    induction = induction_plan(b, Task(goal, ()), "x0")
    x = induction.x
    calc = Bivariate(b, x, Z, lemmas)
    _, body = induction.base.args
    base = b.exists_intro(Y, body, ZERO, calc.prove_equal(*replace(body, Y, ZERO).args))
    u = b.fresh()
    current = b.hyp(replace(induction.step_fact.formula.args[1], Y, u))
    pending = [(induction.step_fact, u)]

    first, v, guard = border_proof(b, lemmas, border, m, info, table)
    if guard:
        pending.append(guard)
    changes = [(first, v)]
    if residual:
        if r == 1:
            w = nested(x, Z, residual)
            changes.append((b.refl(mul(M, w)), w))
        else:
            sub = multiple(b, lemmas, residual, r, history, table)
            aux = b.forall_elim(sub, x)
            w = b.fresh()
            pending.append((aux, w))
            assume = b.hyp(replace(aux.formula.args[1], Y, w))
            C, R = literal(c), literal(r)
            known = b.chain(
                b.same("*", b.refl(C), assume),
                b.sym(calc.use("mul_assoc", a=C, b=R, c=w)),
                b.same("*", calc.low.times(c, r), b.refl(w)),
            )
            changes.append((known, w))

    def merge(left, right):
        p, u = left
        q, v = right
        contraction = b.sym(calc.use("spread", a=M, b=u, c=v))
        return b.trans(b.same("+", p, q), contraction), add(u, v)

    total, witness = reduce(merge, changes, (current, u))
    succ = replace(t, X, N("S", x))
    increment = calc.prove_equal(succ, total.formula.args[0])
    step = b.exists_intro(Y, induction.step.args[1], witness, b.trans(increment, total))
    for existential, fresh in reversed(pending):
        step = discharge(b, existential, fresh, step)
    result = induction.finish(b, base, step)
    if result.formula != goal or result.assumptions:
        raise ValueError("incomplete mixed induction")
    print("mixed degree", len(a) - 1, "modulo", m, "nodes", len(b._cache), flush=True)
    return result


def target(n, m):
    left = power(add(X, Z), n)
    right = add(add(power(X, n), power(Z, n)), mul(literal(m), Y))
    goal = N("forall", X, N("forall", Z, N("exists", Y, eq(left, right))))
    t = theorem(
        "delta_binomial_" + str(n), [], goal, {"x0": "var", "x1": "var", "x2": "var"}
    )
    t.d_constraints = set(combinations(sorted(t.variable_types), 2))
    return t


def derive_target(b, lemmas, n, m, history, table=None):
    mix = mixed(n)
    general = multiple(b, lemmas, mix, m, history, table)
    a = b.fresh()
    aux = b.forall_elim(general, a)
    w = b.fresh()
    assume = b.hyp(replace(aux.formula.args[1], Y, w))
    pure = add(power(a, n), power(Z, n))
    addend = b.same("+", b.refl(pure), assume)
    calc = Bivariate(b, a, Z, lemmas)
    formula = calc.prove_equal(power(add(a, Z), n), addend.formula.args[0])
    identity = b.trans(formula, addend)
    body = replace(identity.formula, w, Y)
    exists = b.exists_intro(Y, body, w, identity)
    done = discharge(b, aux, w, exists)
    result = b.forall_elim(b.forall_intro(a, done), X)
    return b.forall_intro(X, b.forall_intro(Z, result))


def prove(root, folder, n, exe, wsl, output):
    if (folder / "verified.json").exists():
        raise FileExistsError(folder)
    folder.mkdir(exist_ok=True, parents=True)
    m = modulus(mixed(n))
    t = target(n, m)
    print("target", n, m, flush=True)
    db = parse(SOURCE)
    pair = prove_pair(db, folder)
    b = Compact(db, t.variable_types, t.d_constraints)
    cert = compiler()
    manifest = read(HERE / "atoms.json")
    lemmas = import_algebra(b, cert, manifest)
    history = []
    table = None
    chunks = []
    metadata = []
    if n >= 10:
        from .boundaries import build

        table, chunks, metadata = build(folder, db, lemmas, mixed(n), m, split)
    proof = derive_target(b, lemmas, n, m, history, table)
    path = folder / "induction.mm"
    nodes = export(b, proof, t, path)
    raw = path.read_bytes()
    contract(raw, t)
    mm = folder / "proofs.mm"
    with mm.open("wb") as f:
        info = attach(root, f)
        if info["verifier"] != checksum(exe):
            raise ValueError("different verifier")
        header = (
            "\n${\n" + declarations(TYPES) + "".join(cert.fragments.values()) + "$}\n"
        )
        f.write(header.encode("ascii"))
        f.write(pair)
        f.writelines(chunks)
        f.write(raw.replace(b"v21_result", t.name.encode("ascii")))
    print("checking", nodes, len(raw), flush=True)
    result = verify(mm, exe, wsl, timeout=900)
    if result["source"] != info["source"]:
        raise ValueError("wrong source")
    report = dict(
        degree=n,
        modulus=m,
        label=t.name,
        assertion=str(t.conclusion),
        proof_nodes=nodes,
        body_bytes=len(raw),
        contexts=history,
        verification=result,
        library=info["sha256"],
        lemmas=lemmas,
    )
    if metadata:
        report["boundaries"] = metadata
        report["body_bytes"] += sum(map(len, chunks))
        report["proof_nodes"] += sum(r["statements"] for r in metadata)
    save(folder / "verified.json", report)
    if output:
        save(output, report)
    print("verified", t.name, m, flush=True)


if __name__ == "__main__":
    sys.setrecursionlimit(8000)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("n", type=int)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    prove(a.root, a.folder, a.n, a.metamath, a.wsl, a.out)
