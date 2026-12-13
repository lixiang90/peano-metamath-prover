"""Proof-producing reference search, independent of the random derivation.

Only the pool of arithmetic terms changes between unguided and hinted runs.
"""

from collections import defaultdict

from pa_prover_v21.kernel import N, eq
from v3.boundary.equations import instantiate, match
from v3.depth.divisibility import div
from v3.depth.search import Step, arithmetic, factor, firings, public_terms, regroup
from .metrics import expand
from .rules import DEFINITIONS, LAWS


def terms_for(target, catalog, algebra=True):
    terms = set(public_terms(target))
    for f in [target.conclusion, *(h.expr for h in target.hypotheses)]:
        terms.update(arithmetic(expand(f.args[0], catalog), target.variable_types))
    queue = list(terms)
    if algebra:
        for t in queue:
            for new in (factor(t), regroup(t)):
                if new is not None:
                    for part in new.walk():
                        if part not in terms:
                            terms.add(part)
                            queue.append(part)
    return terms


def law_edges(terms, catalog):
    for t in sorted(terms, key=str):
        if t.op not in {"+", "*"}:
            continue
        for name in LAWS:
            if name not in catalog:
                continue
            rule = catalog[name]
            formula = rule.conclusion.args[0]
            bindings = {}
            if match(formula.args[0], t, rule.variable_types, bindings):
                result = instantiate(formula, bindings)
                if result.args[1] in terms:
                    args = tuple(bindings[v] for v in sorted(bindings))
                    yield Step(result, name, args)


class Closure:
    """Saturate finite terms by the same verified schemata plus equality reflexivity."""

    def __init__(self, catalog, terms):
        self.catalog = catalog
        self.terms = terms
        self.sums = defaultdict(list)
        self.scales = defaultdict(dict)
        self.rewrites = defaultdict(list)
        self.context = defaultdict(list)
        self.binary = {}
        for t in sorted(terms, key=str):
            if t.op not in {"+", "*"}:
                continue
            a, b = t.args
            self.context[a].append(t)
            if a != b:
                self.context[b].append(t)
            self.binary[t.op, a, b] = t
            if t.op == "*":
                self.scales[b][a] = t
            else:
                self.sums[a].append(t)
                if a != b:
                    self.sums[b].append(t)
                factored, grouped = factor(t), regroup(t)
                if factored in terms:
                    self.rewrites[factored].append((t, "spread", (*a.args, b.args[1])))
                if grouped in terms:
                    self.rewrites[grouped].append((t, "regroup", (a, *b.args)))

    def consequences(self, frontier, known):
        yield from firings(frontier, known, self.sums, self.scales, self.rewrites)
        outgoing, incoming = defaultdict(list), defaultdict(list)
        denominators, values = defaultdict(list), defaultdict(list)
        for p in known.values():
            g = p.goal
            if g.op == "=":
                outgoing[g.args[0]].append(p)
                incoming[g.args[1]].append(p)
            elif g.op == "divides":
                denominators[g.args[0]].append(p)
                values[g.args[1]].append(p)
        for p in frontier:
            g = p.goal
            if g.op in DEFINITIONS:
                body = expand(g, self.catalog)
                if all(t in self.terms for t in body.args):
                    yield Step(body, "open_" + g.op, g.args, (p,))
            elif g.op in {"even", "square"}:
                a, = g.args
                if g.op == "even":
                    for k, product in self.scales[a].items():
                        yield Step(N("even", product), "even_scale", (a, k), (p,))
                for q in outgoing[a]:
                    b = q.goal.args[1]
                    yield Step(N(g.op, b), "replace_" + g.op, (a, b), (p, q))
            elif g.op == "divides":
                a, b = g.args
                for q in outgoing[a]:
                    c = q.goal.args[1]
                    yield Step(div(c, b), "replace_divisor", (a, c, b), (p, q))
                for q in outgoing[b]:
                    c = q.goal.args[1]
                    yield Step(div(a, c), "replace_value", (a, b, c), (p, q))
            elif g.op == "=":
                a, b = g.args
                if b.op == "*":
                    x, y = b.args
                    yield Step(div(x, a), "multiple", (x, a, y), (p,))
                if b.op in {"*", "+"} and b.args[0] == b.args[1]:
                    pred, rule = ("even", "double") if b.op == "+" else ("square", "square")
                    yield Step(N(pred, a), rule, (b.args[0], a), (p,))
                if a == b:
                    continue
                yield Step(eq(b, a), "flip", (a, b), (p,))
                for q in outgoing[b]:
                    c = q.goal.args[1]
                    yield Step(eq(a, c), "chain", (a, b, c), (p, q))
                for q in incoming[a]:
                    c = q.goal.args[0]
                    yield Step(eq(c, b), "chain", (c, a, b), (q, p))
                for q in denominators[a]:
                    c = q.goal.args[1]
                    yield Step(div(b, c), "replace_divisor", (a, b, c), (q, p))
                for q in values[a]:
                    c = q.goal.args[0]
                    yield Step(div(c, b), "replace_value", (c, a, b), (q, p))
                for pred in ("even", "square"):
                    q = known.get(N(pred, a))
                    if q:
                        yield Step(N(pred, b), "replace_" + pred, (a, b), (q, p))
                for left in self.context[a]:
                    x, y = left.args
                    kind = "add_eq" if left.op == "+" else "mul_eq"
                    if x == a:
                        for q in outgoing[y]:
                            z = q.goal.args[1]
                            right = self.binary.get((left.op, b, z))
                            if right is not None:
                                yield Step(eq(left, right), kind, (a, b, y, z), (p, q))
                    if y == a:
                        for q in outgoing[x]:
                            z = q.goal.args[1]
                            right = self.binary.get((left.op, z, b))
                            if right is not None:
                                yield Step(eq(left, right), kind, (x, z, a, b), (q, p))

    def solve(self, target, *, observed=None):
        goal = target.conclusion.args[0]
        body = expand(goal, self.catalog)
        known = {h.expr.args[0]: Step(h.expr.args[0], "hyp", (i,)) for i, h in enumerate(target.hypotheses)}
        for t in sorted(self.terms, key=str):
            known.setdefault(eq(t, t), Step(eq(t, t), "refl", (t,)))
        for p in law_edges(self.terms, self.catalog):
            known.setdefault(p.goal, p)
        frontier = list(known.values())
        while frontier and body not in known and goal not in known:
            layer = {}
            for p in self.consequences(frontier, known):
                if p.goal not in known:
                    layer.setdefault(p.goal, p)
            frontier = list(layer.values())
            known.update(layer)
        if observed is not None:
            observed.update(known)
        if goal in known:
            return known[goal]
        if body in known:
            rule = self.catalog["fold_" + goal.op]
            subst = {}
            if not match(rule.conclusion.args[0], goal, rule.variable_types, subst):
                raise ValueError("inconsistent definition")
            args = tuple(subst[k] for k in sorted(subst))
            return Step(goal, "fold_" + goal.op, args, (known[body],))
        return None


def diagonal_terms(terms, facts):
    """If a public product/sum has equal operands, try the equal-factor form for a square/double."""
    additions = set()
    for t in terms:
        if t.op in {"+", "*"}:
            a, b = t.args
            if a != b and eq(a, b) in facts:
                additions.update((N(t.op, a, a), N(t.op, b, b)))
    return additions - terms


def neighborhood(terms, facts, catalog):
    """One parallel rewrite on a visible term. Both directions and all known equal operands."""
    expanded = set(terms)
    equivalent = defaultdict(list)
    for g in facts:
        if g.op == "=":
            equivalent[g.args[0]].append(g.args[1])
    for t in terms:
        if t.op not in {"+", "*"}:
            continue
        a, b = t.args
        for x in equivalent[a]:
            for y in equivalent[b]:
                expanded.add(N(t.op, x, y))
        for name in LAWS:
            rule = catalog[name]
            sides = rule.conclusion.args[0].args
            for i in (0, 1):
                bindings = {}
                if match(sides[i], t, rule.variable_types, bindings):
                    expanded.update(instantiate(sides[1-i], bindings).walk())
    return expanded
