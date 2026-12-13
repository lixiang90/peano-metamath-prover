"""Cheap rejection of vacuity and a small positive integer model for every accepted premise set."""

from math import isqrt

from v3.boundary.polynomials import polynomial
from .metrics import expand


def positive_model(target, catalog, budget=320):
    """A finite search is only a filter. Return a concrete nonzero assignment or unknown."""
    types = target.variable_types
    env = {}
    constraints = []
    for h in target.hypotheses:
        g = expand(h.expr.args[0], catalog)
        scope = {t.op for t in g.walk() if t.op in types}
        constraints.append((scope, g))

    def value(t):
        if not t.args:
            return env[t.op]
        a, b = map(value, t.args)
        return a+b if t.op == "+" else a*b

    def valid(g):
        a = value(g.args[0])
        if g.op == "even":
            return a % 2 == 0
        if g.op == "square":
            return isqrt(a)**2 == a
        b = value(g.args[1])
        if g.op == "divides":
            return b % a == 0
        if g.op == "=":
            return a == b
        raise ValueError(g.op)

    def search(remaining):
        nonlocal budget
        if not remaining:
            return True
        if budget <= 0:
            return False
        # Prefer constrained variables and leave an isolated equality LHS for last.
        weights = dict.fromkeys(remaining, 0)
        for scope, g in constraints:
            open_vars = scope & remaining
            for v in open_vars:
                weights[v] += (128 if len(open_vars) == 1 else 16//len(open_vars))
                if len(open_vars) > 1 and g.op == "=" and g.args[0].op == v:
                    weights[v] -= 5
        chosen = max(sorted(remaining), key=weights.get)
        others = remaining - {chosen}
        ready = [g for scope, g in constraints if chosen in scope and not scope & others]
        domain = (2, 3, 1, 4, 6, 8, 5, 9, 12, 16, 24, 36)
        for g in ready:
            if g.op == "=":
                left, right = g.args
                if right.op == chosen:
                    left, right = right, left
                if left.op == chosen and not any(v.op == chosen for v in right.walk()):
                    domain = (value(right),)
                    break
        for val in domain:
            if budget <= 0:
                break
            budget -= 1
            env[chosen] = val
            if all(valid(g) for g in ready) and search(others):
                return True
        env.pop(chosen, None)
        return False

    if not search(set(types)):
        return None
    if not valid(expand(target.conclusion.args[0], catalog)):
        raise ValueError("reference conclusion failed on a model of its premises")
    return dict(sorted(env.items()))


def elementary_shortcut(target, catalog):
    """Flag literal/definitional restatements and simple polynomial identities."""
    def key(g):
        g = expand(g, catalog)
        args = tuple(tuple(sorted(polynomial(t, target.variable_types).items())) for t in g.args)
        return g.op, tuple(sorted(args)) if g.op == "=" else args
    op, args = key(target.conclusion.args[0])
    if op in ("=", "divides") and args[0] == args[1]:
        return True
    if op == "even" and all(c % 2 == 0 for _, c in args[0]):
        return True
    if op == "divides" and len(args[0]) == 1:
        from collections import Counter
        (monomial, coefficient), = args[0]
        if all(c % coefficient == 0 and not (Counter(monomial) - Counter(m)) for m, c in args[1]):
            return True
    return any(key(h.expr.args[0]) == (op, args) for h in target.hypotheses)
