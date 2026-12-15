"""Polynomial order certificates after eliminating known variables by substitution."""

from .book import ONE, ZERO, add, mul, succ
from .positive import natural, polynomial, difference, sign
from .lifts import split
from .ideal import prod, add_scaled


def expand(p, replacements):
    result = {}
    for m, n in p.items():
        row = prod(replacements.get(x, {(x,): 1}) for x in m)
        add_scaled(result, n, row)
    return result


def assignments(equalities):
    subs = {}
    for h in reversed(equalities):
        a, c = h.formula.args
        if a.op in subs or a.args or a == ZERO or a in set(c.walk()):
            raise ValueError("need one assignment per distinct variable")
        subs[a.op] = expand(polynomial(c), subs)
    return subs


def rewrite(t, x, changes):
    b = t.b
    path = []
    y = x
    for f in changes:
        u, v = f.formula.args
        if u in set(y.walk()):
            e = b.term_subst(y, u, v, f)
            path.append(e)
            y = e.formula.args[1]
    return b.chain(*path) if path else b.refl(x)


def equivalent(t, left, right, changes):
    return t.r.bridge(
        left, right, rewrite(t, left, changes), t.b.sym(rewrite(t, right, changes))
    )


def gap(t, left, right, changes=()):
    b = t.b
    p = rewrite(t, left, changes)
    q = rewrite(t, right, changes)
    delta = difference(polynomial(q.formula.args[1]), polynomial(p.formula.args[1]))
    if not sign(delta):
        raise ValueError("no positive gap by expansion")
    delta[()] -= 1
    w = natural(delta)
    return t.gap(left, right, w, q, b.same("+", b.sym(p), b.refl(succ(w))))


def weighted(t, h, weights):
    """L=R and a signed W give E1=E2, with E2−E1=W*(R−L)."""
    b = t.b
    pos, negative = split(weights)
    if not pos and not negative:
        return b.refl(ZERO)
    parts = []
    for term, f in [(pos, h), (negative, b.sym(h))]:
        if term:
            parts.append(b.same("*", b.refl(natural(term)), f))
    return b.same("+", *parts) if len(parts) == 2 else parts[0]


def ideal_multiple(t, h, p, goal, weights, changes=(), representative=None):
    """Reconstruct goal = U*(rhs(h)−lhs(h)) + W*p, hence p | goal."""
    b = t.b
    u, w = weights
    first = weighted(t, h, u)
    left, right = first.formula.args
    pos, negative = map(natural, split(w))
    upper = mul(p, pos)
    lower = mul(p, negative)
    step = b.same("+", b.refl(upper), first)
    final = add(lower, goal)
    if representative is None:
        alignment = equivalent(t, add(upper, right), add(final, left), changes)
        equality = t.r.cancel(upper, final, left, step, alignment)
    else:
        top, rest = representative.formula.args
        if rest.op != "+" or rest.args[1] != goal:
            raise ValueError("inconsistent product representative")
        suffix = rest.args[0]
        alignment = b.same("+", b.refl(add(lower, left)), representative)
        equality = t.r.cancel(
            upper,
            final,
            add(left, suffix),
            b.same("+", step, b.refl(suffix)),
            alignment,
        )
    low = t.pack(p, lower, negative, b.refl(lower))
    both = t.pack(p, final, pos, b.sym(equality))
    return b.ap(b.law("divDiff", p, lower, goal), low, both)


def transform(p, names, terms):
    return expand(p, {k: polynomial(v) for k, v in zip(names, terms, strict=True)})


def product_difference(t, facts, values):
    """Lift A_i=B_i+x_i to A=B+prod(x_i) with A-B=prod(A_i-B_i)."""
    b = t.b
    a, c = ONE, ZERO
    product = ONE
    h = t.r.prove(ONE, add(ZERO, ONE))
    for f, x in reversed(list(zip(facts, values, strict=True))):
        u, r = f.formula.args
        if r.op != "+" or r.args[1] != x:
            raise ValueError("factor witness expected")
        v = r.args[0]
        top = add(mul(u, a), mul(v, c))
        bottom = add(mul(u, c), mul(v, a))
        next_product = mul(x, product)
        p = b.same("+", b.same("*", f, h), b.refl(mul(v, c)))
        q = b.same("+", b.same("*", f, b.refl(c)), b.same("*", b.refl(v), h))
        h = t.r.bridge(
            top,
            add(bottom, next_product),
            p,
            b.sym(b.same("+", q, b.refl(next_product))),
        )
        a, c, product = top, bottom, next_product
    return h
