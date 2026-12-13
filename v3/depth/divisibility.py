"""Build PA certificates for the divisibility rules used by the depth study."""

from metamath_generator.model import Hypothesis, Theorem
from pa_prover_v21.kernel import N, eq, neg
from v3.boundary.equations import Equations, Law
from v3.boundary.witness import WitnessBuilder


def div(a, b):
    return N("divides", a, b)


def theorem(name, premises, goal, types):
    return Theorem(name, [Hypothesis(f"h{i}", N("|-", p)) for i, p in enumerate(premises)],
                   N("|-", goal), variable_types=types)


def definition(b, divisor, value):
    return b.ax("df-divides", {"a": divisor, "b": value, "x0": b.fresh()})


def unpack(b, fact):
    bridge = definition(b, *fact.formula.args)
    existential = b.mp(fact, b.iff_dir(bridge, 0))
    variable, body = existential.formula.args
    return existential, variable, b.hyp(body)


def discharge(b, existential, witness, fact, conclusion):
    # From P(w) -> C and not C, derive forall w. not P(w), contradicting the premise.
    goal = conclusion.formula
    implication = b.deduct(fact.formula, conclusion)
    negative = b.mp(b.hyp(neg(goal)), b.contrapose(implication))
    universal = b.forall_intro(witness, negative)
    definition = b.ax("exists_def", {"x": witness, "phi": fact.formula})
    dual = b.mp(existential, b.iff_dir(definition, 0))
    return b.raa(goal, universal, dual)


def pack(b, goal, witness, proof):
    bridge = definition(b, *goal.args)
    var, body = bridge.formula.args[1].args
    exists = b.exists_intro(var, body, witness, proof)
    return b.mp(exists, b.iff_dir(bridge, 1))


def rule_target(kind):
    a, b, c, d = map(N, ("a", "b", "c", "d"))
    if kind == "sum":
        premises, goal = [div(a, b), div(a, c)], div(a, N("+", b, c))
    elif kind == "trans":
        premises, goal = [div(a, b), div(b, c)], div(a, c)
    elif kind == "scale":
        premises, goal = [div(a, b)], div(N("*", c, a), N("*", c, b))
    elif kind == "spread":
        premises = [div(d, N("*", a, N("+", b, c)))]
        goal = div(d, N("+", N("*", a, b), N("*", a, c)))
    elif kind == "regroup":
        premises = [div(d, N("+", N("+", a, b), c))]
        goal = div(d, N("+", a, N("+", b, c)))
    else:
        raise ValueError(kind)
    types = {v: "term" for v in "abcd" if N(v) in set(goal.walk()) or
             any(N(v) in set(p.walk()) for p in premises)}
    return theorem("depth_" + kind, premises, goal, types)


def arithmetic_engine(b, deadline):
    engine = Equations(b, deadline)
    x, y, z = map(N, "xyz")
    engine.catalog["mul_assoc"] = Law("mul_assoc", N("*", N("*", x, y), z), N("*", x, N("*", y, z)),
                                      ("x", "y", "z"), ("add_assoc", "distribute"))
    return engine


def quotient_step(engine, kind, args, parents):
    b = engine.b
    a, mid, end = args[:3]
    u, p = parents[0]
    if kind == "sum":
        v, q = parents[1]
        witness = N("+", u, v)
        dist = engine.law_instance("distribute", {"x": a, "y": u, "z": v})
        evidence = b.trans(b.congr("+", (p, q)), b.sym(dist))
    elif kind == "trans":
        v, q = parents[1]
        witness = N("*", u, v)
        assoc = engine.law_instance("mul_assoc", {"x": a, "y": u, "z": v})
        evidence = b.trans(q, b.trans(b.congr("*", (p, b.refl(v))), assoc))
    elif kind == "scale":
        witness = u
        assoc = engine.law_instance("mul_assoc", {"x": end, "y": a, "z": u})
        evidence = b.trans(b.congr("*", (b.refl(end), p)), b.sym(assoc))
    elif kind in {"spread", "regroup"}:
        witness = u
        law = "distribute" if kind == "spread" else "add_assoc"
        bridge = engine.law_instance(law, {"x": a, "y": mid, "z": end})
        evidence = b.trans(b.sym(bridge), p)
    else:
        raise ValueError(kind)
    return witness, evidence


def build_rule(database, kind, deadline):
    target = rule_target(kind)
    b = WitnessBuilder(database, target.variable_types)
    engine = arithmetic_engine(b, deadline)
    opened = [unpack(b, b.hyp(h.expr.args[0])) for h in target.hypotheses]
    witness, evidence = quotient_step(engine, kind, tuple(map(N, sorted(target.variable_types))),
                                      [(w, p) for _, w, p in opened])
    proof = pack(b, target.conclusion.args[0], witness, evidence)
    for premise in reversed(opened):
        proof = discharge(b, *premise, proof)
    return b, target, proof
