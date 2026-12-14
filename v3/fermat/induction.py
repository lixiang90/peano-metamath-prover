"""An explicit induction scaffold for the fixed-prime statement n^p = n + p*k.

All imported equalities are generated $p statements, with their proofs placed
before this application in the very same file. There are no extra axioms.
"""

import argparse
from math import isqrt
from pathlib import Path
import sys

from metamath_generator.model import Hypothesis
from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq, neg, replace
from pa_prover_v21.strategy import Task, induction_plan
from v3.boundary.recheck import contract
from v3.boundary.witness import WitnessBuilder
from v3.depth.certificates import declarations
from v3.depth.divisibility import theorem
from v3.depth.panel import add, mul
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum
from v3.rewrites.library import attach, verify
from v3.rewrites.proof import TYPES, compiler, submit, goal
from v3.rewrites.terms import Question

ZERO = N("0")
ONE = N("S", ZERO)


def nat(k):
    t = ZERO
    for _ in range(k):
        t = N("S", t)
    return t


def power(t, p):
    if p < 1:
        raise ValueError("positive powers only")
    return t if p == 1 else mul(t, power(t, p - 1))


def repeated(t, p):
    return t if p == 1 else add(t, repeated(t, p - 1))


class Proof(WitnessBuilder):
    def formula_subst(self, formula, x, t, equality):
        if formula.op != "exists" or x not in set(formula.walk()):
            return super().formula_subst(formula, x, t, equality)
        # all_elim2 in peano.mm takes either quantifier. Its $d conditions
        # prohibit replacing a binder or introducing capture.
        y, body = formula.args
        if y == x or y in set(t.walk()):
            raise ValueError("capture in existential substitution")
        h = self.hyp(eq(x, t))
        sub = self.formula_subst(body, x, t, h)
        lifted = self.ax(
            "all_elim2",
            dict(x=x, y=y, t=t, quant=N("exists"), phi=body, chi=replace(body, x, t)),
            self.deduct(h.formula, sub),
        )
        return self.mp(equality, lifted)

    def import_path(self, cert, q, path):
        # submit checks the actual actions, types, endpoint and every parent.
        key = submit(cert, q, path)
        label = f"depth_rewrite_{q.key()}_{key}"
        raw = cert.fragments[key]
        expected = f"{label} $p |- {goal(q)} $= "
        if raw.count(expected) != 1 or any(
            s in raw for s in (" $e ", " $a ", " $[", "?")
        ):
            raise ValueError("not a complete, closed rewrite")
        variables = {
            k: t for k, t in TYPES.items() if k in {x.op for x in goal(q).walk()}
        }
        rule = theorem(label, [], goal(q), variables)
        rule.floating = tuple(
            Hypothesis(f"depth_f_{v}", N(t, N(v))) for v, t in sorted(variables.items())
        )
        if label in self.db.logical_assertions:
            raise ValueError("repeated label")
        self.db.logical_assertions[label] = rule
        return label

    def use(self, label, **kwargs):
        return self.ax(label, {"rw_" + k: t for k, t in kwargs.items()})

    def same(self, op, p, q):
        return self.congr(op, (p, q))

    def chain(self, *proofs):
        p, *rest = proofs
        for q in rest:
            p = self.trans(p, q)
        return p

    def successor(self, x):
        """S(x) = x + 1."""
        j = self.arithmetic("pa_ax3", {"x": x})
        return self.trans(
            self.congr("S", (j,)), self.arithmetic("pa_ax4", dict(x=x, y=ZERO))
        )

    def power_same(self, p, proof):
        if p == 1:
            return proof
        return self.same("*", proof, self.power_same(p - 1, proof))

    def one_power(self, p):
        out = self.refl(ONE)
        zero_times = self.sym(self.arithmetic("pa_ax5", dict(x=ONE)))
        one_times = self.chain(
            self.sym(self.arithmetic("pa_ax6", dict(x=ONE, y=ZERO))),
            self.same("+", zero_times, self.refl(ONE)),
            self.sym(self.successor(ZERO)),
        )
        for _ in range(p - 1):
            out = self.trans(self.same("*", self.refl(ONE), out), one_times)
        return out

    def zero_power(self, p):
        out = self.refl(ZERO)
        zero_times = self.sym(self.arithmetic("pa_ax5", dict(x=ZERO)))
        for _ in range(p - 1):
            out = self.trans(self.same("*", self.refl(ZERO), out), zero_times)
        return out

    def sum_ones(self, p):
        """Right-associated sum of p copies of 1 equals the p-th numeral."""
        out = self.refl(ONE)
        for k in range(1, p):
            lhs = self.same("+", self.refl(ONE), out)
            recursive = self.sym(self.arithmetic("pa_ax4", dict(x=ONE, y=nat(k - 1))))
            if k == 1:
                prev = self.sym(self.arithmetic("pa_ax3", dict(x=ONE)))
            out = self.chain(lhs, recursive, self.congr("S", (prev,)))
            prev = self.trans(recursive, self.congr("S", (prev,)))
        return out


def claim(p):
    if type(p) is not int or p < 2 or any(p % d == 0 for d in range(2, isqrt(p) + 1)):
        raise ValueError("expected a prime exponent")
    n, y = map(N, ("x0", "x1"))
    body = eq(power(n, p), add(n, mul(nat(p), y)))
    result = theorem(
        f"fermat_{p}",
        [],
        N("forall", n, N("exists", y, body)),
        {"x0": "var", "x1": "var"},
    )
    result.d_constraints = {("x0", "x1")}
    return result


def algebra(b, p, lemmas, x, source):
    """A proof of (S x)^p = (x^p+1) + p*H, and the computed term H."""
    if source == "pascal":
        from v3.fermat.horner import Pascal

        return Pascal(b, x, lemmas).prove(p)
    if source == "binary":
        from v3.fermat.binary import Binary

        return Binary(b, x, lemmas).prove(p)

    plus = b.successor(x)
    unit = b.one_power(p)
    d = b.sum_ones(p)
    power_id = b.use(lemmas[source], a=x, b=ONE)
    if source.startswith("diff"):
        a, tail = power_id.formula.args[1].args
        c, product = tail.args
        h, factor = product.args
        join = b.use(lemmas["associate"], a=a, b=c, c=h, d=factor)
        power_id = b.trans(power_id, join)
    h = power_id.formula.args[1].args[1].args[1]
    close = b.same(
        "+", b.same("+", b.refl(power(x, p)), unit), b.same("*", d, b.refl(h))
    )
    return b.chain(b.power_same(p, plus), power_id, close), h


def induction(p, target, b, lemmas, source):
    plan = induction_plan(b, Task(target.conclusion.args[0], ()), "x0")
    x = plan.x
    y, body = plan.base.args
    zero = b.arithmetic("pa_ax5", dict(x=nat(p)))
    start = b.chain(
        b.zero_power(p),
        b.arithmetic("pa_ax3", dict(x=ZERO)),
        b.same("+", b.refl(ZERO), zero),
    )
    base = b.exists_intro(y, body, ZERO, start)
    print("base", len(b._cache), flush=True)

    # If u witnessed x^p=x+p*u then u+H witnesses the next case.
    law, h = algebra(b, p, lemmas, x, source)
    u = b.fresh()
    old = plan.step_fact.formula.args[1]
    new = plan.step.args[1]
    equality = b.hyp(replace(old, y, u))
    prior = b.same("+", b.same("+", equality, b.refl(ONE)), b.refl(mul(nat(p), h)))
    rearrange = b.use(lemmas["collect"], a=x, b=ONE, c=u, d=nat(p), e=h)
    finish = b.same("+", b.sym(b.successor(x)), b.refl(mul(nat(p), add(u, h))))
    follow = b.chain(law, prior, rearrange, finish)
    if follow.formula != replace(new, y, add(u, h)):
        raise ValueError("wrong successor witness")
    implication = b.deduct(equality.formula, follow)
    print("arithmetic", len(b._cache), flush=True)
    # Move the implication through the two existentials via their definition.
    after = b.hyp(N("forall", y, neg(new)))
    negative = b.mp(b.forall_elim(after, add(u, h)), b.contrapose(implication))
    general = b.forall_intro(u, negative)
    renamed = b.mp(general, b.iff_dir(b.rename_forall(general.formula, y), 0))
    between = b.contrapose(b.deduct(after.formula, renamed))
    old_def = b.ax("exists_def", dict(x=y, phi=old))
    new_def = b.ax("exists_def", dict(x=y, phi=new))
    old_negative = b.mp(plan.step_fact, b.iff_dir(old_def, 0))
    step = b.mp(b.mp(old_negative, between), b.iff_dir(new_def, 1))
    if step.formula != plan.step:
        raise ValueError("wrong step")
    print("existentials", len(b._cache), flush=True)
    result = plan.finish(b, base, step)
    if result.assumptions or result.formula != target.conclusion.args[0]:
        raise ValueError("unfinished induction")
    return result, h


def build(root, p, manifest, out, exe, wsl, compact=False):
    if (out / "verified.json").exists():
        raise ValueError("refusing to replace a verified proof")
    if p != manifest["p"] and manifest["source"] not in {"pascal", "binary"}:
        raise ValueError("the direct identity is specific to its exponent")
    target = claim(p)
    db = parse(SOURCE)
    out.mkdir(parents=True, exist_ok=True)
    prefix = b""
    if compact:
        from .compact import Compact, prove_pair

        prefix = prove_pair(db, out)
        b = Compact(db, target.variable_types, target.d_constraints)
    else:
        b = Proof(db, target.variable_types, target.d_constraints)
    cert = compiler()
    lemmas = {}
    for name, entry in manifest["lemmas"].items():
        q = Question("equal", entry["start"], entry["target"])
        lemmas[name] = b.import_path(cert, q, entry["path"])
        if entry.get("proof", lemmas[name]) != lemmas[name]:
            raise ValueError("rewrite certificate mismatch")
    proof, h = induction(p, target, b, lemmas, manifest["source"])
    print("deduced", len(b._cache), "evidence nodes", flush=True)
    fragment = out / "induction.mm"
    n = b.export(proof, target, fragment)
    raw = fragment.read_bytes().replace(b"\r\n", b"\n")
    contract(raw, target)
    final = out / "proofs.mm"
    with final.open("wb") as f:
        info = attach(root, f)
        if info["verifier"] != checksum(exe):
            raise ValueError("different verifier")
        preamble = (
            "\n${\n" + declarations(TYPES) + "".join(cert.fragments.values()) + "$}\n"
        )
        f.write(preamble.encode("ascii"))
        f.write(prefix)
        f.write(raw.replace(b"v21_result", target.name.encode("ascii")))
    print("checking", n, final.stat().st_size, flush=True)
    verification = verify(final, exe, wsl)
    report = dict(
        exponent=p,
        source=manifest["source"],
        compact=compact,
        claim=str(target.conclusion),
        constraints=sorted(target.d_constraints),
        witness_increment=str(h),
        steps=n,
        lemmas=lemmas,
        library=info["sha256"],
        verification=verification,
        bytes=final.stat().st_size,
    )
    save(out / "verified.json", report)
    print("verified", p, n, report["bytes"], verification["sha256"])
    return report


if __name__ == "__main__":
    sys.setrecursionlimit(8000)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("paths", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    parser.add_argument("--wsl", action="store_true")
    parser.add_argument("--prime", type=int)
    parser.add_argument(
        "--compact",
        action="store_true",
        help="factor out the proof of conjunction introduction",
    )
    parser.add_argument(
        "--binary",
        action="store_true",
        help="use compact coefficients with the Pascal lemmas",
    )
    a = parser.parse_args()
    meta = read(a.paths)
    if a.binary:
        if meta["source"] != "pascal":
            parser.error("a Pascal manifest is required with --binary")
        meta["source"] = "binary"
    build(
        a.root,
        a.prime if a.prime is not None else meta["p"],
        meta,
        a.out,
        a.metamath,
        a.wsl,
        a.compact,
    )
