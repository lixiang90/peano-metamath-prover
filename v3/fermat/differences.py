"""Discover a tower of induction lemmas from a forward difference.

Supported goals P(n)=n+M*k and P(n)=M*k have P(0)=0. The finite-difference
planner is untrusted. It emits positive polynomials, not subtraction in PA.
Every coefficient, induction, existential elimination and rewrite is replayed.
"""

import argparse
from dataclasses import dataclass, asdict
from math import gcd
from pathlib import Path
import sys

from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq, neg, replace
from pa_prover_v21.strategy import Task, induction_plan
from v3.boundary.recheck import contract
from v3.depth.certificates import declarations
from v3.depth.divisibility import theorem
from v3.depth.panel import add, mul
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum
from v3.rewrites.generate import question, public
from v3.rewrites.library import attach, verify
from v3.rewrites.proof import TYPES, compiler
from .atoms import problems
from .binary import literal
from .compact import Compact, prove_pair
from .induction import ZERO, ONE, power, nat
from .polynomial import Normalizer, coefficients, difference, divisor, horner, trim

X, Y = map(N, ("x0", "x1"))


@dataclass(frozen=True)
class Goal:
    polynomial: tuple
    modulus: int
    carry: bool = False

    def body(self, term):
        product = mul(literal(self.modulus), Y)
        return N(
            "forall",
            X,
            N("exists", Y, eq(term, add(X, product) if self.carry else product)),
        )


@dataclass(frozen=True)
class Split:
    target: Goal
    factor: int
    remainder: int
    quotient: tuple
    shift: int
    auxiliary: Goal | None


def plan(goal):
    """Delta P - Delta carry = c*Q. If c<M, prove Q-Q(0) divisible by M/c."""
    p, m = goal.polynomial, goal.modulus
    if len(p) < 2 or p[0] or p != trim(p) or min(p) < 0 or m < 2:
        raise ValueError("expected a nonconstant positive polynomial vanishing at zero")
    diff = list(difference(p))
    diff[0] -= int(goal.carry)
    if min(diff) < 0 or not any(diff):
        raise ValueError("expected a positive induction increment")
    c = gcd(m, *diff)
    q = tuple(d // c for d in diff)
    r = m // c
    if q[0] % r:
        raise ValueError("proposed modulus fails at an integer")
    child = None
    offset = 0
    if r != 1:
        offset = q[0] // r
        q = (0, *q[1:])
        if len(q) < 2:
            raise ValueError("no lower-degree problem")
        child = Goal(q, r)
    return Split(goal, c, r, q, offset, child)


def discover(t, carry, modulus=None):
    p = coefficients(t, X)
    if len(p) < 2:
        raise ValueError("positive degree required")
    diff = list(p)
    diff[1] -= int(carry)
    guess = divisor(tuple(diff))
    goal = Goal(p, guess if modulus is None else modulus, carry)
    steps = []
    while goal:
        row = plan(goal)
        steps.append(row)
        goal = row.auxiliary
    return steps


def example(kind, n):
    if type(n) is not int or n < 2:
        raise ValueError("degree at least two required")
    if kind == "power":
        return power(X, n), True
    if kind == "product":
        out = X
        for k in range(1, n):
            out = mul(out, add(X, nat(k)))
        return out, False
    raise ValueError("unknown expression source")


def statement(name, goal, t):
    out = theorem(name, [], goal.body(t), {"x0": "var", "x1": "var"})
    out.d_constraints = {("x0", "x1")}
    return out


def discharge(b, existential, fresh, evidence):
    """Discharge B(u) in a proof of C using a checked proof of exists y B(y)."""
    y, body = existential.formula.args
    h = replace(body, y, fresh)
    if h not in evidence.assumptions or fresh in set(evidence.formula.walk()):
        raise ValueError("wrong witness or escaping variable")
    opposite = b.hyp(neg(evidence.formula))
    bad = b.mp(opposite, b.contrapose(b.deduct(h, evidence)))
    general = b.forall_intro(fresh, bad)
    renamed = b.mp(general, b.iff_dir(b.rename_forall(general.formula, y), 0))
    definition = b.ax("exists_def", dict(x=y, phi=body))
    negative = b.mp(existential, b.iff_dir(definition, 0))
    return b.raa(evidence.formula, renamed, negative)


def derive(b, lemmas, row, t, previous):
    claim = row.target.body(t)
    induction = induction_plan(b, Task(claim, ()), "x0")
    x = induction.x
    m = literal(row.target.modulus)
    calc = Normalizer(b, x, lemmas)
    y, base_body = induction.base.args
    base_expr = replace(base_body, y, ZERO)
    base = b.exists_intro(y, base_body, ZERO, calc.prove_equal(*base_expr.args))
    at = replace(t, X, x)
    succ = replace(t, X, N("S", x))
    front = add(at, ONE) if row.target.carry else at
    u = b.fresh()
    current = b.hyp(replace(induction.step_fact.formula.args[1], y, u))
    aux = None
    if row.auxiliary is not None:
        if previous is None:
            raise ValueError("missing auxiliary induction")
        aux = b.forall_elim(previous, x)
        v = b.fresh()
        assume = b.hyp(replace(aux.formula.args[1], y, v))
        c, r = literal(row.factor), literal(row.remainder)
        first = b.same("*", b.refl(c), assume)
        flatten = b.sym(calc.use("mul_assoc", a=c, b=r, c=v))
        times = b.same("*", calc.times(row.factor, row.remainder), b.refl(v))
        changed = b.chain(first, flatten, times)
        witness = v
        if row.shift:
            a = literal(row.shift)
            changed = b.trans(
                b.same("+", changed, b.refl(mul(m, a))),
                b.sym(calc.use("spread", a=m, b=v, c=a)),
            )
            witness = add(v, a)
        difference_term = changed.formula.args[0]
    else:
        if previous is not None:
            raise ValueError("unneeded induction")
        witness = horner(x, row.quotient)
        difference_term = mul(m, witness)
        changed = b.refl(difference_term)

    # All calculations here are equalities of positive PA terms.
    identity = calc.prove_equal(succ, add(front, difference_term))
    if row.target.carry:
        old = b.same("+", current, b.refl(ONE))
        combine = calc.use("collect", a=x, b=ONE, c=u, d=m, e=witness)
        combine = b.trans(
            combine, b.same("+", b.sym(b.successor(x)), b.refl(mul(m, add(u, witness))))
        )
    else:
        old = current
        combine = b.sym(calc.use("spread", a=m, b=u, c=witness))
    step_body = b.chain(identity, b.same("+", old, changed), combine)
    step = b.exists_intro(y, induction.step.args[1], add(u, witness), step_body)
    if aux:
        step = discharge(b, aux, v, step)
    step = discharge(b, induction.step_fact, u, step)
    result = induction.finish(b, base, step)
    if result.assumptions or result.formula != claim:
        raise ValueError("open induction proof")
    return result, str(identity.formula)


def import_algebra(b, cert, manifest):
    expected = problems()
    if set(manifest["lemmas"]) != set(expected):
        raise ValueError("unrecognized algebra basis")
    labels = {}
    for name, row in manifest["lemmas"].items():
        q = question(row["public"])
        if (
            row["public"] != public(expected[name])
            or len(row["path"]) > row["expanded"]
            or row["expanded"] > manifest["plan"]["budget"]
        ):
            raise ValueError("changed goal or action budget")
        label = b.import_path(cert, q, row["path"])
        if label != row["proof"]:
            raise ValueError("changed algebra proof")
        labels[name] = label
    return labels


def prove(root, folder, kind, n, manifest, exe, wsl, staged=False, compress=False):
    if (folder / "verified.json").exists():
        raise ValueError("refusing to replace an existing certificate")
    t, carry = example(kind, n)
    steps = discover(t, carry)
    target = statement(f"delta_{kind}_{n}", steps[0].target, t)
    print("discovered", kind, n, [s.target.modulus for s in steps], flush=True)
    db = parse(SOURCE)
    folder.mkdir(exist_ok=True, parents=True)
    pair = prove_pair(db, folder)
    b = Compact(db, target.variable_types, target.d_constraints)
    cert = compiler()
    lemmas = import_algebra(b, cert, manifest)
    staged = staged or compress or n >= 10
    if not staged:
        proof = None
        deductions = []
        for i in reversed(range(len(steps))):
            step = steps[i]
            expr = t if i == 0 else horner(X, step.target.polynomial)
            proof, formula = derive(b, lemmas, step, expr, proof)
            deductions.append(
                dict(
                    plan=asdict(step), conclusion=str(proof.formula), increment=formula
                )
            )
            print("derived", step.target.modulus, len(b._cache), flush=True)
        fragment = folder / "induction.mm"
        statements = b.export(proof, target, fragment)
        raw = fragment.read_bytes().replace(b"\r\n", b"\n")
        contract(raw, target)
    final = folder / "proofs.mm"
    with final.open("wb") as f:
        info = attach(root, f)
        if info["verifier"] != checksum(exe):
            raise ValueError("changed verifier")
        header = (
            "\n${\n" + declarations(TYPES) + "".join(cert.fragments.values()) + "$}\n"
        )
        f.write(header.encode("ascii"))
        f.write(pair)
        if staged:
            from v3.fermat.stages import export

            deductions, statements = export(
                db, lemmas, target, t, steps, folder, f, compress
            )
        else:
            f.write(raw.replace(b"v21_result", target.name.encode("ascii")))
    print("checking", statements, final.stat().st_size, flush=True)
    verification = verify(final, exe, wsl, timeout=1200 if staged else 840)
    if verification["source"] != info["source"]:
        raise ValueError("changed PA source")
    report = dict(
        problem=kind,
        degree=n,
        modulus=steps[0].target.modulus,
        assertion=str(target.conclusion),
        library=info["sha256"],
        lemmas=lemmas,
        plans=deductions,
        verified=verification,
        statements=statements,
        bytes=final.stat().st_size,
        label=target.name,
    )
    if compress:
        report["format"] = "compressed"
    save(folder / "verified.json", report)
    print("verified", target.name, report["modulus"], flush=True)
    return report


if __name__ == "__main__":
    sys.setrecursionlimit(8000)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("kind", choices=["power", "product"])
    p.add_argument("n", type=int)
    p.add_argument(
        "--manifest", type=Path, default=Path(__file__).with_name("atoms.json")
    )
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--staged", action="store_true")
    p.add_argument("--compressed", action="store_true")
    a = p.parse_args()
    prove(
        a.root,
        a.folder,
        a.kind,
        a.n,
        read(a.manifest),
        a.metamath,
        a.wsl,
        a.staged,
        a.compressed,
    )
