"""Factor out the repeated Hilbert derivation of conjunction introduction."""

from functools import lru_cache

from metamath_generator.model import Hypothesis
from pa_prover_v21.kernel import Builder, N, imp
from v3.boundary.recheck import contract
from v3.depth.divisibility import theorem
from .induction import Proof


def prove_pair(db, folder):
    a, b = N("ferphi"), N("ferpsi")
    rule = theorem(
        "fermat_pair", [], imp(a, imp(b, N("and", a, b))), {a.op: "wff", b.op: "wff"}
    )
    base = Builder(db, rule.variable_types)
    proof = base.deduct(a, base.deduct(b, base.and_intro(base.hyp(a), base.hyp(b))))
    file = folder / "pair.mm"
    base.export(proof, rule, file)
    raw = file.read_bytes().replace(b"\r\n", b"\n")
    contract(raw, rule)
    rule.floating = tuple(
        Hypothesis(f"pair_f{i}", N("wff", x)) for i, x in enumerate((a, b))
    )
    if rule.name in db.logical_assertions:
        raise ValueError("repeated logical helper")
    db.logical_assertions[rule.name] = rule
    return raw.replace(b"v21_result", rule.name.encode()).replace(b"v21_", b"pair_")


class Compact(Proof):
    def and_intro(self, p, q):
        helper = self.ax("fermat_pair", dict(ferphi=p.formula, ferpsi=q.formula))
        return self.mp(q, self.mp(p, helper))

    def arithmetic(self, rule, subst):
        return self._instance(rule, tuple(sorted(subst.items())))

    @lru_cache(maxsize=256)
    def _instance(self, rule, subst):
        return super().arithmetic(rule, dict(subst))
