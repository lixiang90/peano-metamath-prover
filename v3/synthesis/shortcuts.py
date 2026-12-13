"""Detect cheap algebraic solutions missed by the proof search, without certifying them."""

from collections import Counter
from math import isqrt

from .metrics import expand


class TooLarge(Exception):
    pass


def product(a, b):
    if len(a)*len(b) > 4096:
        raise TooLarge
    result = Counter()
    for m, i in a.items():
        for n, j in b.items():
            if len(m)+len(n) > 128:
                raise TooLarge
            result[tuple(sorted(m+n))] += i*j
    return result


def multiple_of(poly, divisor):
    """Long division, only allowing quotients with natural coefficients."""
    if not divisor:
        return not poly
    lead = max(divisor, key=lambda m: (len(m), m))
    remainder = poly.copy()
    for _ in range(256):
        if not remainder:
            return True
        high = max(remainder, key=lambda m: (len(m), m))
        coefficient, residue = divmod(remainder[high], divisor[lead])
        if residue or Counter(lead) - Counter(high):
            return False
        monomial = tuple(sorted((Counter(high) - Counter(lead)).elements()))
        remainder.subtract(product(divisor, {monomial: coefficient}))
        if any(c < 0 for c in remainder.values()):
            return False
        remainder = +remainder
    return not remainder


def shortcut(target, catalog):
    """One sufficient symbolic test. A miss here never establishes hardness."""
    equations = [expand(h.expr.args[0], catalog) for h in target.hypotheses]
    goal = expand(target.conclusion.args[0], catalog)
    # Eliminate simple equations x=t with an acyclic substitution graph.
    substitutions = {}
    def occurs(v, term, seen):
        for t in term.walk():
            if t.op == v:
                return True
            if t.op in substitutions and t.op not in seen:
                seen.add(t.op)
                if occurs(v, substitutions[t.op], seen):
                    return True
        return False

    for eq in equations:
        if eq.op != "=":
            continue
        a, b = eq.args
        for left, right in ((a, b), (b, a)):
            if (left.op in target.variable_types and left.op not in substitutions
                    and not occurs(left.op, right, set())):
                substitutions[left.op] = right
                break

    cache = {}
    def normalize(t):
        if t not in cache:
            if t.op in substitutions:
                value = normalize(substitutions[t.op])
            elif t.op in target.variable_types:
                value = Counter({(t.op,): 1})
            else:
                a, b = map(normalize, t.args)
                if t.op not in ("+", "*"):
                    raise ValueError(t.op)
                value = a+b if t.op == "+" else product(a, b)
            if len(value) > 256:
                raise TooLarge
            cache[t] = value
        return cache[t]

    try:
        args = tuple(map(normalize, goal.args))
        known = [tuple(map(normalize, h.args)) for h in equations if h.op == goal.op]
        if args in known or (goal.op == "=" and args[::-1] in known):
            return "restatement"
        if goal.op == "=" and args[0] == args[1]:
            return "identity"
        if goal.op == "even":
            if all(c % 2 == 0 for c in args[0].values()):
                return "double"
            if any(multiple_of(args[0], a) for a, in known):
                return "even_multiple"
        if goal.op == "divides":
            d, n = args
            if multiple_of(n, d):
                return "multiple"
            if any(d == a and multiple_of(n, b) for a, b in known):
                return "scaled_multiple"
        if goal.op == "square":
            value, = args
            if len(value) == 1:
                (m, c), = value.items()
                if isqrt(c)**2 == c and all(n % 2 == 0 for n in Counter(m).values()):
                    return "square_monomial"
            if any(product(p, p) == value for p in cache.values() if len(p)**2 <= 4096):
                return "square_subterm"
    except TooLarge:
        return "unknown"
    return "miss"
