"""Equal wall-time comparisons on longer, proof-generated problems, with external timeouts."""

import argparse
import json
import multiprocessing
from pathlib import Path
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.library import source_digest
from v3.research.induction import SOURCE, write_json
from .audit import expression
from .certificates import Certificates, declarations, proof_trace
from .divisibility import div
from .panel import add, generate, mul
from .search import Step, arithmetic, ordered_proof, proof_stats, public_terms, solve, vocabulary


def generating_proof(target, recipe):
    facts = {h.expr.args[0]: Step(h.expr.args[0], "hyp", (i,)) for i, h in enumerate(target.hypotheses)}
    d, a, b = recipe[0][:3]
    p = facts[div(d, add(a, b))]
    for d, a, b, factors, z, end in recipe:
        for k in factors:
            p = Step(div(mul(k, d), mul(k, add(a, b))), "scale", (d, add(a, b), k), (p,))
            d = mul(k, d)
            p = Step(div(d, add(mul(k, a), mul(k, b))), "spread", (k, a, b, d), (p,))
            a, b = mul(k, a), mul(k, b)
        p = Step(div(d, add(add(a, b), z)), "sum", (d, add(a, b), z), (p, facts[div(d, z)]))
        value = add(a, add(b, z))
        p = Step(div(d, value), "regroup", (a, b, z, d), (p,))
        p = Step(div(d, end), "trans", (d, value, end), (p, facts[div(value, end)]))
    if p.goal != target.conclusion.args[0]:
        raise ValueError("recipe did not prove the public target")
    return p


def hints_for(target, proof):
    terms, hints = set(public_terms(target)), []
    for p in ordered_proof(proof):
        new = set(arithmetic(p.goal, target.variable_types)) - terms
        if new:
            if p.rule == "hyp" or p.goal == target.conclusion.args[0]:
                raise ValueError("invalid hidden construction")
            hints.append(str(p.goal))
            terms |= new
    return hints


def worker(target, arm, hints, pipe):
    pipe.send("ready")
    pipe.recv()
    start = perf_counter()
    work = {}
    if arm != "guided":
        policy = {"exhaustive": "algebra", "feedback": "feedback"}[arm]
        terms, proposed = vocabulary(target, policy, 4096, work, closure_depth=512)
        if len(proposed) == 4096:
            raise ValueError("exhaustive term grammar was truncated")
        count = len(proposed)
    else:
        terms = set(public_terms(target))
        for text in hints:
            formula = expression(text, target.variable_types)
            terms.update(arithmetic(formula, target.variable_types))
        count = len(hints)
    proof, stats = solve(target, terms, max_depth=512)
    pipe.send({"status": stats["status"], "elapsed_s": round(perf_counter()-start, 4),
               "terms": len(terms), "proposals": count, "firings": stats["firings"], **work})
    pipe.send(proof_trace(proof) if proof else None)
    pipe.close()


def timed(target, arm, hints, seconds):
    ctx = multiprocessing.get_context("spawn")
    parent, child = ctx.Pipe()
    process = ctx.Process(target=worker, args=(target, arm, hints, child))
    process.start()
    child.close()
    try:
        if not parent.poll(30) or parent.recv() != "ready":
            raise RuntimeError("worker did not initialize")
        start = perf_counter()
        parent.send("go")
        if not parent.poll(seconds):
            return {"status": "wall_timeout", "elapsed_s": round(perf_counter()-start, 4)}, None
        outcome = parent.recv()
        if perf_counter()-start > seconds:
            return {"status": "wall_timeout", "elapsed_s": round(perf_counter()-start, 4)}, None
        return outcome, parent.recv()
    finally:
        parent.close()
        if process.is_alive():
            process.terminate()
        process.join(5)


def restore(trace, target):
    steps = []
    for r in trace:
        args = (int(r["args"][0]),) if r["rule"] == "hyp" else tuple(expression(s, target.variable_types) for s in r["args"])
        if any(i < 0 or i >= len(steps) for i in r["parents"]):
            raise ValueError("future proof dependency")
        steps.append(Step(expression(r["goal"], target.variable_types), r["rule"], args,
                          tuple(steps[i] for i in r["parents"])))
    return steps[-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    lib = json.loads((args.library/"library.json").read_text(encoding="utf-8"))
    rules = args.library/"rules.mm"
    if (lib["source"] != source_digest(SOURCE) or lib["verifier"] != sha256(args.metamath)
            or lib["sha256"] != sha256(rules) or lib["verification"] != "passed"):
        raise ValueError("rule library provenance changed")
    problems = []
    for n in (8, 16, 24, 32, 40, 48):
        recipe = []
        target = generate("composed", n, "mixed", 1103, recipe=recipe).target
        ref = generating_proof(target, recipe)
        problems.append((n, target, ref, hints_for(target, ref)))
    types = {v: typ for _, t, _, _ in problems for v, typ in t.variable_types.items()}
    cert = Certificates(parse(SOURCE), types)
    results = {t.name: {"stages": n, "premises": len(t.hypotheses), "reference": cert.submit(t, ref),
                        "reference_depth": proof_stats(ref)["depth"], "hint_count": len(hints), "attempts": []}
               for n, t, ref, hints in problems}
    for repeat in range(2):
        for i, (n, t, ref, hints) in enumerate(problems if repeat == 0 else reversed(problems)):
            for budget in ((1, 4) if (i+repeat)%2 == 0 else (4, 1)):
                arms = [("exhaustive", None), ("feedback", None), ("guided", hints)]
                offset = (i+budget)%len(arms)
                arms = arms[offset:] + arms[:offset]
                if repeat:
                    arms.reverse()
                for arm, proposed in arms:
                    row, trace = timed(t, arm, proposed, budget)
                    if row["status"] == "found":
                        row["proof"] = cert.submit(t, restore(trace, t))
                    results[t.name]["attempts"].append(dict(repeat=repeat, budget=budget, arm=arm, **row))
            print("repeat", repeat+1, "stages", n, flush=True)
    hashes = {}
    for label, order in (("verify", list(cert.fragments)), ("replay", list(reversed(cert.fragments)))):
        directory = args.out/label
        directory.mkdir()
        path = directory/"batch.mm"
        with path.open("wb") as f:
            f.write(rules.read_bytes())
            f.write(("${\n"+declarations(types)).encode())
            for key in order:
                f.write(cert.fragments[key].encode())
            f.write(b"$}\n")
        if verify_bundle(path, SOURCE, args.metamath, 180)["status"] != "passed":
            raise ValueError(f"{label} failed")
        hashes[label] = sha256(path)
    write_json(args.out/"results.json", {"seed": 1103, "source": lib["source"], "verifier": lib["verifier"],
               "library": lib["sha256"], "verification": hashes, "distinct_fragments": len(cert.fragments), "cases": results})


if __name__ == "__main__":
    main()
