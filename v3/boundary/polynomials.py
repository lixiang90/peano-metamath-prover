"""Independent symbolic classification. A matching normal form is never a Metamath certificate."""

from collections import Counter

from pa_prover_v21.atp import DEFINITIONS
from pa_prover_v21.kernel import N
from .equations import instantiate


def polynomial(term, types):
    if term == N("0"):
        return Counter()
    if not term.args and types.get(term.op) in {"term", "var"}:
        return Counter({(term.op,): 1})
    if term.op == "S":
        return polynomial(term.args[0], types) + Counter({(): 1})
    if term.op not in {"+", "*"}:
        raise ValueError(f"outside the polynomial language: {term}")
    a, b = (polynomial(t, types) for t in term.args)
    if term.op == "+":
        return a + b
    result = Counter()
    for m, i in a.items():
        for n, j in b.items():
            result[tuple(sorted(m + n))] += i * j
    return result


def identity(goal, database, types):
    if goal.op == "forall":
        return identity(goal.args[1], database, types)
    if goal.op == "and":
        return all(identity(g, database, types) for g in goal.args)
    if "df-" + goal.op in DEFINITIONS:
        pattern, body = database.logical_assertions["df-" + goal.op].conclusion.args[0].args
        return identity(instantiate(body, dict(zip((v.op for v in pattern.args), goal.args))), database, types)
    if goal.op != "=":
        raise ValueError(f"outside the equality fragment: {goal}")
    return polynomial(goal.args[0], types) == polynomial(goal.args[1], types)
