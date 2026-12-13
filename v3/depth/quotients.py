"""A scoped WITNESS pilot for the relay ladders with their existential premises opened."""

import argparse
from functools import lru_cache
from itertools import islice
from pathlib import Path
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.solver import BudgetExpired
from v3.boundary.polynomials import polynomial
from v3.boundary.recheck import contract
from v3.boundary.witness import WitnessBuilder, candidates
from v3.research.induction import SOURCE, write_json
from .divisibility import arithmetic_engine, pack, quotient_step, theorem
from .panel import panel, mul
from .search import ordered_proof, public_terms, solve


def expose(target):
    types = dict(target.variable_types)
    facts = []
    for i, h in enumerate(target.hypotheses):
        divisor, value = h.expr.args[0].args
        name = f"w{i}"
        if name in types:
            raise ValueError("fresh quotient name required")
        types[name] = "var"
        facts.append(eq(value, mul(divisor, N(name))))
    return facts, types


def blind_search(goal, facts, types, cap):
    """Use every visible term; eliminate the acyclic, named values in these relay premises."""
    definitions = {left: right for left, right in (f.args for f in facts)}
    if len(definitions) != len(facts) or any(t.args for t in definitions):
        raise ValueError("expected distinct named relay values")
    @lru_cache(None)
    def expand(t):
        if t in definitions:
            return expand(definitions[t])
        return N(t.op, *(expand(x) for x in t.args))
    divisor, value = goal.args
    binder = N("depth_witness")
    tree = eq(value, mul(divisor, binder))
    for fact in facts:
        tree = N("and", fact, tree)
    desired = polynomial(expand(value), types)
    tested, matches = 0, []
    for tested, (_, term) in enumerate(islice(candidates(tree, binder, types, 4), cap), 1):
        if polynomial(expand(mul(divisor, term)), types) == desired:
            matches.append((tested, term))
    return tested, matches


def attempt(db, target, root, verifier, directory, budget, supplied=None):
    facts, types = expose(target)
    b = WitnessBuilder(db, types)
    start = perf_counter()
    end = start + budget
    engine = arithmetic_engine(b, end)
    values = {}
    row = {"status": "proof_timeout"}
    try:
        for p in ordered_proof(root):
            engine.tick()
            if p.rule == "hyp":
                i, = p.args
                values[p] = N(f"w{i}"), b.hyp(facts[i])
            else:
                values[p] = quotient_step(engine, p.rule, p.args, [values[q] for q in p.parents])
        witness, evidence = values[root]
        divisor, value = target.conclusion.args[0].args
        if supplied is not None and witness != supplied:
            bridge = engine.prove(eq(witness, supplied), ("add_assoc", "distribute", "succ_add", "zero_add"))
            if bridge is None:
                return {"status": "candidate_unreconstructed", "candidate": str(supplied)}
            evidence = b.trans(evidence, b.congr("*", (b.refl(divisor), bridge)))
            witness = supplied
        expected = eq(value, mul(divisor, witness))
        if evidence.formula != expected:
            raise ValueError("constructed witness differs from proved instance")
        public = target.conclusion.args[0]
        proof = b.and_intro(evidence, pack(b, public, witness, evidence))
        joint = theorem("depth_witness", facts, N("and", expected, public), types)
        row.update(witness=str(witness), equality=str(expected), goal=str(public), premises=list(map(str, facts)),
                   build_s=round(perf_counter()-start, 4))
    except BudgetExpired:
        row["build_s"] = round(perf_counter()-start, 4)
        return row
    directory.mkdir(parents=True)
    path = directory / "fragment.mm"
    before = perf_counter()
    row["nodes"] = b.export(proof, joint, path)
    row["export_s"] = round(perf_counter()-before, 4)
    left = end - perf_counter()
    if left <= 0:
        row["status"] = "export_timeout"
    else:
        check = verify_bundle(path, SOURCE, verifier, left)
        row["verify_s"] = round(check["seconds"], 4)
        row["verification"] = check["status"]
        row["status"] = ("proved" if check["status"] == "passed" and perf_counter() <= end else
                         "verification_timeout" if check["status"] in {"timeout", "passed"} else "verification_error")
    row["elapsed_s"] = round(perf_counter()-start, 4)
    contract(path.read_bytes(), joint)
    row["sha256"] = sha256(path)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", required=True, type=Path)
    parser.add_argument("--seconds", type=float, default=60.)
    args = parser.parse_args()
    if not args.metamath.is_file() or args.seconds <= 0:
        parser.error("expected a verifier executable and a positive budget")
    args.out.mkdir(parents=True, exist_ok=False)
    db = parse(SOURCE)
    rows = {}
    for c in panel():
        if c.family != "relay" or c.variant != "plain":
            continue
        t = c.target
        root, _ = solve(t, set(public_terms(t)))
        facts, types = expose(t)
        started = perf_counter()
        tested, matches = blind_search(t.conclusion.args[0], facts, types, 4096)
        blind = {"tested": tested, "generation_s": round(perf_counter()-started, 4),
                 "matches": [], "status": "candidate_cap"}
        chain = attempt(db, t, root, args.metamath, args.out / t.name / "derived", args.seconds)
        for rank, supplied in matches:
            if str(supplied) == chain.get("witness"):
                outcome = {"status": chain["status"], "same_proof": True}
            else:
                outcome = attempt(db, t, root, args.metamath, args.out / t.name / f"blind_{rank}", args.seconds, supplied)
            blind["matches"].append({"rank": rank, "candidate": str(supplied), **outcome})
            blind["status"] = outcome["status"]
            if outcome["status"] == "proved":
                break
        rows[t.name] = {"derived": chain, "blind": blind}
        print(t.name, chain["status"], chain.get("elapsed_s"), blind["status"], blind["tested"], flush=True)
    write_json(args.out / "results.json", {"cases": rows, "budget_s": args.seconds, "candidate_cap": 4096,
                                          "verifier": sha256(args.metamath)})


if __name__ == "__main__":
    main()
