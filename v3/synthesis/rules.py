"""Small, independently certified PA+ rules for random proof composition and replay."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.library import source_digest
from v3.boundary.recheck import contract
from v3.boundary.equations import Law
from v3.boundary.witness import WitnessBuilder
from v3.depth.divisibility import arithmetic_engine, discharge, div, pack, rule_target, theorem, unpack
from v3.depth.library import RULES
from v3.depth.panel import add, mul
from v3.research.induction import SOURCE, write_json


DEFINITIONS = ("natdiff", "inteq", "arithterm")
LAWS = ("add_assoc", "add_comm", "mul_assoc", "distribute")


def schemas(db):
    catalog = {name: rule_target(name) for name in RULES}
    a, b, c, d = map(N, "abcd")

    def register(name, premises, goal):
        variables = {t.op for f in [*premises, goal] for t in f.walk() if not t.args}
        types = dict.fromkeys(sorted(variables), "term")
        catalog[name] = theorem("synth_" + name, premises, goal, types)

    register("flip", [eq(a, b)], eq(b, a))
    register("chain", [eq(a, b), eq(b, c)], eq(a, c))
    register("add_eq", [eq(a, b), eq(c, d)], eq(add(a, c), add(b, d)))
    register("mul_eq", [eq(a, b), eq(c, d)], eq(mul(a, c), mul(b, d)))
    register("replace_value", [div(a, b), eq(b, c)], div(a, c))
    register("replace_divisor", [div(a, c), eq(a, b)], div(b, c))
    register("multiple", [eq(b, mul(a, c))], div(a, b))
    register("double", [eq(b, add(a, a))], N("even", b))
    register("square", [eq(b, mul(a, a))], N("square", b))
    register("even_scale", [N("even", a)], N("even", mul(b, a)))
    for pred in ("even", "square"):
        register("replace_" + pred, [N(pred, a), eq(a, b)], N(pred, b))
    for pred in DEFINITIONS:
        head, expression = db.logical_assertions["df-" + pred].conclusion.args[0].args
        register("fold_" + pred, [expression], head)
        register("open_" + pred, [head], expression)
    register("add_assoc", [], eq(add(add(a, b), c), add(a, add(b, c))))
    register("add_comm", [], eq(add(a, b), add(b, a)))
    register("mul_assoc", [], eq(mul(mul(a, b), c), mul(a, mul(b, c))))
    register("distribute", [], eq(mul(a, add(b, c)), add(mul(a, b), mul(a, c))))
    return catalog


def derive(db, name, target):
    b = WitnessBuilder(db, target.variable_types)
    facts = [b.hyp(h.expr.args[0]) for h in target.hypotheses]
    goal = target.conclusion.args[0]
    if name in LAWS:
        engine = arithmetic_engine(b, perf_counter() + 120)
        x, y = N("x"), N("y")
        engine.catalog["add_comm"] = Law("add_comm", add(x, y), add(y, x), ("x", "y"), ("zero_add", "succ_add"))
        args = dict(zip("xyz", (N(v) for v in target.variable_types)))
        return b, engine.law_instance(name, args)
    p = facts[0]
    if name == "chain":
        return b, b.trans(*facts)
    if name == "flip":
        return b, b.sym(p)
    if name in {"add_eq", "mul_eq"}:
        return b, b.congr(goal.args[0].op, facts)
    if name.startswith(("fold_", "open_")):
        direction, pred = name.split("_")
        bridge = b.ax("df-" + pred, {v: N(v) for v in target.variable_types})
        return b, b.mp(p, b.iff_dir(bridge, int(direction == "fold")))
    if name == "multiple":
        return b, pack(b, goal, N("c"), p)
    if name in {"replace_value", "replace_divisor"}:
        premise, var, hypothesis = unpack(b, p)
        change = facts[1]
        if name == "replace_value":
            equality = b.trans(b.sym(change), hypothesis)
        else:
            equality = b.trans(hypothesis, b.congr("*", (change, b.refl(var))))
        proof = pack(b, goal, var, equality)
        return b, discharge(b, premise, var, hypothesis, proof)

    def definition(g):
        return b.ax("df-" + g.op, {"a": g.args[0], "x0": b.fresh()})

    def introduce(witness, evidence):
        bridge = definition(goal)
        x, body = bridge.formula.args[1].args
        exists = b.exists_intro(x, body, witness, evidence)
        return b.mp(exists, b.iff_dir(bridge, 1))

    if name in {"double", "square"}:
        return b, introduce(N("a"), p)
    premise = b.mp(p, b.iff_dir(definition(p.formula), 0))
    var, formula = premise.formula.args
    hypothesis = b.hyp(formula)
    if name == "even_scale":
        factor = N("b")
        engine = arithmetic_engine(b, perf_counter() + 90)
        dist = engine.law_instance("distribute", {"x": factor, "y": var, "z": var})
        scaled = b.trans(b.congr("*", (b.refl(factor), hypothesis)), dist)
        proof = introduce(mul(factor, var), scaled)
    elif name in {"replace_even", "replace_square"}:
        proof = introduce(var, b.trans(b.sym(facts[1]), hypothesis))
    else:
        raise ValueError(name)
    return b, discharge(b, premise, var, hypothesis, proof)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="verified output of v3.depth.library")
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    args = parser.parse_args()
    base = json.loads((args.base/"library.json").read_text(encoding="utf-8"))
    source = source_digest(SOURCE)
    if (base["source"] != source or base["verification"] != "passed"
            or sha256(args.base/"rules.mm") != base["sha256"] or not args.metamath.is_file()):
        parser.error("check the base library, formal source and verifier")
    args.out.mkdir(parents=True, exist_ok=False)
    db = parse(SOURCE)
    catalog = schemas(db)
    library = args.out/"rules.mm"
    with library.open("wb") as stream:
        stream.write((args.base/"rules.mm").read_bytes())
        for name, target in catalog.items():
            if name in RULES:
                continue
            builder, proof = derive(db, name, target)
            path = args.out/f"{name}.mm"
            builder.export(proof, target, path)
            raw = path.read_bytes().replace(b"\r\n", b"\n")
            contract(raw, target)
            raw = raw.replace(b"v21_result", target.name.encode())
            stream.write(raw.replace(b"v21_", f"sy_{name}_".encode()).replace(b"zzv", f"sx_{name}_".encode()))
    check = verify_bundle(library, SOURCE, args.metamath, 180)
    if check["status"] != "passed":
        raise ValueError("rule verification failed")
    write_json(args.out/"library.json", {"source": source, "base": base["sha256"], "rules": list(catalog),
               "sha256": sha256(library), "verifier": sha256(args.metamath), "verification": "passed"})
    print(len(catalog), "verified rules")


if __name__ == "__main__":
    main()
