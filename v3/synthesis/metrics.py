"""Name-invariant public problems, ordered proof DAGs and coarser operation profiles."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import log

from v3.boundary.equations import instantiate
from v3.boundary.polynomials import polynomial
from v3.depth.search import ordered_proof
from .rules import DEFINITIONS


def digest(key):
    return sha256(repr(key).encode()).hexdigest()[:32]


def expand(g, catalog):
    if g.op not in DEFINITIONS:
        return g
    rule = catalog["open_" + g.op]
    bindings = dict(zip((v.op for v in rule.hypotheses[0].expr.args[0].args), g.args))
    return instantiate(rule.conclusion.args[0], bindings)


def problem_key(target, catalog):
    """Conservative color-refinement key. Tied variables can merge distinct sequents.

    Work on colored monomials, so equality direction, +/* bracketing, commutativity
    and the three definitional spellings cannot split the same algebraic problem.
    """
    formulas = []
    incident = defaultdict(list)
    for i, f in enumerate([target.conclusion, *(h.expr for h in target.hypotheses)]):
        g = expand(f.args[0], catalog)
        for v in {n.op for n in g.walk() if n.op in target.variable_types}:
            incident[v].append(i)
        formulas.append((g.op, tuple(tuple(polynomial(t, target.variable_types).items()) for t in g.args)))

    def signature(i, marker=None):
        op, args = formulas[i]
        terms = tuple(tuple(sorted((tuple(sorted(-1 if v == marker else colors[v] for v in m)), c)
                                   for m, c in poly)) for poly in args)
        return i == 0, op, tuple(sorted(terms)) if op == "=" else terms

    colors = dict.fromkeys(incident, 0)
    for _ in range(len(colors)):
        roles = {v: (colors[v], tuple(sorted(signature(i, v) for i in edges))) for v, edges in incident.items()}
        palette = {r: j for j, r in enumerate(sorted(set(roles.values())))}
        updated = {v: palette[r] for v, r in roles.items()}
        if colors == updated:
            break
        colors = updated
    return digest((len(colors), tuple(sorted(signature(i) for i in range(len(formulas))))))


def core_rule(name):
    if name.startswith(("fold_", "open_")) or name == "flip":
        return None
    if name.startswith("replace_"):
        return "transport"
    return {"add_eq": "congruence", "mul_eq": "congruence", "chain": "transitivity",
            "trans": "transitivity", "even_scale": "scale"}.get(name, name)


def profile(root):
    """No node IDs from the source, variable names or public premise order enter the proof key."""
    order = ordered_proof(root)
    indices = {p: i for i, p in enumerate(order)}
    dag = tuple((p.rule, tuple(indices[q] for q in p.parents)) for p in order)
    depths = {}
    for p in order:
        depths[p] = 0 if p.rule == "hyp" else 1 + max((depths[q] for q in p.parents), default=0)
    rules = [p.rule for p in order if p.rule != "hyp"]
    core = [core_rule(r) for r in rules if core_rule(r)]
    # Intentionally erase all rule order and cap multiplicities at two.
    family = tuple(sorted((r, min(2, c)) for r, c in Counter(core).items()))
    return {"dag": digest(dag), "family": digest(family), "core": len(core),
            "depth": depths[root], "uses": len(rules), "goal": root.goal.op,
            "first_core": core[0] if core else "definition",
            "shared": sum(len(p.parents) for p in order) >= len(order),
            "kinds": len({p.goal.op for p in order})}


def distribution(values):
    hist = Counter(values)
    n = sum(hist.values())
    if n == 0:
        return {"unique": 0, "top_share": None, "effective": 0}
    freq = [c/n for c in hist.values()]
    return {"unique": len(hist), "top_share": round(max(freq), 5),
            "effective": round(1/sum(p*p for p in freq), 2),
            "entropy_bits": round(-sum(p*log(p, 2) for p in freq), 3)}


def describe(rows):
    if not rows:
        return {"cases": 0}
    report = {key: distribution(r[key] for r in rows)
              for key in ("problem", "dag", "family", "first_core", "goal", "depth")}
    report.update(cases=len(rows), shared=sum(r["shared"] for r in rows),
                  depth_range=[min(r["depth"] for r in rows), max(r["depth"] for r in rows)],
                  multi_predicate=sum(r["kinds"] >= 3 for r in rows),
                  goals=dict(Counter(r["goal"] for r in rows)),
                  first_operations=dict(Counter(r["first_core"] for r in rows)))
    return report
