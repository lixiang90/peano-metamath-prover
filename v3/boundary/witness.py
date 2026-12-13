"""Test finite witness construction on PA existentials with independent Metamath certification."""

import argparse
import json
from itertools import product
from pathlib import Path
from time import perf_counter

from metamath_generator.model import Theorem
from metamath_generator.parser import parse
from pa_prover_v21.atp import UnsupportedFragment, sha256, verify_bundle
from pa_prover_v21.kernel import Builder, N, eq, neg, replace
from pa_prover_v21.library import source_digest
from pa_prover_v21.solver import BudgetExpired
from pa_prover_v21.strategy import Session
from v3.research.induction import SOURCE, write_json
from .equations import Equations, MIRRORS
from .polynomials import polynomial


class WitnessBuilder(Builder):
    def contrapose(self, implication):
        a, b = implication.formula.args
        positive = self.mp(self.dne(self.hyp(neg(neg(a)))), implication)
        return self.deduct(neg(b), self.raa(neg(a), positive, self.hyp(neg(b))))

    def formula_subst(self, formula, x, t, equality):
        if formula.op != "not":
            return super().formula_subst(formula, x, t, equality)
        inner = self.formula_subst(formula.args[0], x, t, equality)
        return self.iff_intro(self.contrapose(self.iff_dir(inner, 1)), self.contrapose(self.iff_dir(inner, 0)))

    def exists_intro(self, variable, body, witness, proof):
        if proof.formula != replace(body, variable, witness):
            raise ValueError("proof differs from the instantiated existential body")
        definition = self.ax("exists_def", {"x": variable, "phi": body})
        dual = definition.formula.args[1]
        universal = self.dne(self.hyp(neg(dual)))
        contradiction = self.forall_elim(universal, witness)
        return self.mp(self.raa(dual, proof, contradiction), self.iff_dir(definition, 1))


def cases():
    a, w = N("x0"), N("x1")
    yield Theorem("visible_square", [], N("|-", N("square", N("*", a, a))), variable_types={"x0": "var"})
    rhs = N("+", a, a)
    for k in range(1, 4):
        rhs = N("S", N("S", rhs))
        goal = N("exists", w, eq(N("+", w, w), rhs))
        yield Theorem(f"double_plus_{2*k}", [], N("|-", goal),
                      variable_types={"x0": "var", "x1": "var"}, d_constraints={("x0", "x1")})


def candidates(body, variable, types, depth):
    """All surface arithmetic subterms, then terms using up to depth extra S, +, * nodes.

    Keep the cheapest first representative of each exact natural polynomial.
    """
    seeds = {N("0")}
    for n in body.walk():
        if n.op in {"+", "*", "S", "0"} or types.get(n.op) == "var":
            if variable not in set(n.walk()):
                seeds.add(n)
    levels, seen = [], set()
    for cost in range(depth + 1):
        if cost == 0:
            terms = sorted(seeds, key=lambda n: (sum(1 for _ in n.walk()), str(n)))
        else:
            terms = [N("S", t) for t in levels[cost - 1]]
            for i in range(cost):
                for a, b in product(levels[i], levels[cost-i-1]):
                    terms.extend((N("+", a, b), N("*", a, b)))
        level = []
        for t in terms:
            key = tuple(sorted(polynomial(t, types).items()))
            if key not in seen:
                seen.add(key)
                level.append(t)
                yield cost, t
        levels.append(level)


def run(db, target, depth, verifier, out, budget):
    started = perf_counter()
    end = started + budget
    b = WitnessBuilder(db, target.variable_types, target.d_constraints)
    goal = target.conclusion.args[0]
    b.check_type(goal)
    try:
        Session(db, target)
    except UnsupportedFragment:
        stock = "unsupported_input"
    else:
        stock = "accepted_input"
    bridge = None
    if goal.op == "square":
        bridge = b.ax("df-square", {"a": goal.args[0], "x0": b.fresh()})
        goal = bridge.formula.args[1]
    var, body = goal.args
    stats = {"id": target.name, "goal": str(target.conclusion.args[0]), "depth": depth, "budget": budget,
             "v21": stock, "tried": 0, "certified": False}
    engine = Equations(b, end)
    for cost, term in candidates(body, var, b.types, depth):
        if perf_counter() >= end:
            stats["status"] = "timeout"
            break
        stats["tried"] += 1
        concrete = replace(body, var, term)
        if polynomial(concrete.args[0], b.types) != polynomial(concrete.args[1], b.types):
            continue
        try:
            proof = engine.prove(concrete, MIRRORS)
        except BudgetExpired:
            stats["status"] = "timeout"
            break
        if proof is None:
            continue
        proof = b.exists_intro(var, body, term, proof)
        if bridge is not None:
            proof = b.mp(proof, b.iff_dir(bridge, 1))
        stats.update(witness=str(term), cost=cost, used=engine.used_laws(proof))
        out.mkdir(parents=True)
        fragment = out / "fragment.mm"
        b.export(proof, target, fragment)
        left = end - perf_counter()
        if left > 0:
            check = verify_bundle(fragment, SOURCE, verifier, left)
            stats["verification"] = check["status"]
            stats["certified"] = check["status"] == "passed" and perf_counter() <= end
        stats["status"] = "proved" if stats["certified"] else "unverified_in_budget"
        stats["fragment_sha256"] = sha256(fragment)
        break
    else:
        stats["status"] = "grammar_exhausted"
    stats["elapsed"] = round(perf_counter() - started, 4)
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", required=True, type=Path)
    parser.add_argument("--seconds", type=float, default=30.)
    args = parser.parse_args()
    if not args.metamath.is_file() or args.seconds <= 0:
        parser.error("expected a verifier executable and a positive budget")
    args.out.mkdir(parents=True, exist_ok=False)
    db = parse(SOURCE)
    write_json(args.out / "manifest.json", {"source": source_digest(SOURCE),
               "verifier_sha256": sha256(args.metamath), "seconds": args.seconds, "depths": [0, 1, 2, 3],
               "cases": [{"id": t.name, "goal": str(t.conclusion.args[0])} for t in cases()]})
    with (args.out / "observations.jsonl").open("w", encoding="utf-8") as stream:
        for target in cases():
            for depth in range(4):
                result = run(db, target, depth, args.metamath, args.out / target.name / str(depth), args.seconds)
                stream.write(json.dumps(result) + "\n")
                stream.flush()
                print(target.name, depth, result["status"], result.get("witness"), flush=True)


if __name__ == "__main__":
    main()
