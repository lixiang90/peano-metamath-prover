"""Integers as differences of naturals; no quotient type or extra axioms.

(x+,x-,y+,y-) denotes the integer point (x+ - x-, y+ - y-). Equality
uses cross addition, so different representatives never count as different
integer solutions.
"""

from math import comb
from itertools import product
from .book import ZERO, ONE, add, mul, eq, conj, succ
from .ring import numeral
from .theory import Theory
from .positive import delta, difference, polynomial, natural
from .bounds import weighted


def emit(slots, poly):
    """Signed polynomial in the natural coordinates, split by coefficient."""
    left = []
    right = []
    for word, c in sorted(poly.items()):
        if not c:
            continue
        z = numeral(abs(c)) if abs(c) != 1 or not word else ONE
        for k in word:
            factor = slots[k]
            z = factor if z == ONE else mul(z, factor)
        (left if c > 0 else right).append(z)

    def join(terms):
        if not terms:
            return ZERO
        a = terms[0]
        for b in terms[1:]:
            a = add(a, b)
        return a

    return join(left), join(right)


def expansion(poly):
    """Expand F(x+−x-,y+−y-) formally, preserving the sign."""
    q = {}
    for (i, j), n in poly.items():
        for a, b in product(range(i + 1), range(j + 1)):
            key = (0,) * (i - a) + (1,) * a + (2,) * (j - b) + (3,) * b
            q[key] = q.get(key, 0) + n * comb(i, a) * comb(j, b) * (-1) ** (a + b)
    return {w: v for w, v in q.items() if v}


def sides(poly, slots):
    return emit(slots, expansion(poly))


def value(poly, slots, n):
    p, q = sides(poly, slots)
    return eq(p, add(q, n))


def equal(x, y):
    return eq(add(x[0], y[1]), add(x[1], y[0]))


def same(x, y):
    return conj(equal(x[:2], y[:2]), equal(x[2:], y[2:]))


def action(slots, transform):
    a, b, c, d, e, f = transform

    def z(x, y, k):
        return sides({(1, 0): x, (0, 1): y, (0, 0): k}, slots)

    return (*z(a, b, c), *z(d, e, f))


def signed_rules(book):
    """Cancellation of positive products."""

    def cancel(b, k, x, y):
        t = Theory(b)
        c = succ(k)
        h = b.hyp(eq(mul(c, x), mul(c, y)))

        def less(p, g):
            s, r = g.formula.args

            def impossible(w, e):
                z = add(mul(k, w), add(w, k))
                a = mul(c, s)
                bad = t.r.bridge(a, add(a, succ(z)), p, b.same("*", b.refl(c), e))
                return b.explosion(bad, b.law("noSelf", a, z), eq(x, y))

            return t.open_gap(g, impossible)

        p = t.trichotomy(
            x, y, lambda e: e, lambda g: less(h, g), lambda g: less(b.sym(h), g)
        )
        return b.deduct(h.formula, p)

    book.add("cancelFactor", "a b c", cancel)
    return book


def linear_zero(t, facts, x, y):
    """Use two independent homogeneous linear relations to prove x=0."""
    b = t.b
    u, v = [delta(h.formula) for h in facts]
    w1 = v.get((y[0].op,), 0)
    w2 = -u.get((y[0].op,), 0)
    h = b.same("+", weighted(t, facts[0], {(): w1}), weighted(t, facts[1], {(): w2}))
    d = delta(h.formula).get((x[0].op,), 0)
    if not d:
        raise ValueError("singular matrix")
    if d < 0:
        d = -d
        h = b.sym(h)
    m = numeral(d - 1)
    lo, hi = (mul(succ(m), s) for s in (x[1], x[0]))
    extra = natural(difference(polynomial(h.formula.args[0]), polynomial(lo)))
    k = t.r.cancel(lo, hi, extra, h)
    return b.sym(b.mp(k, b.law("cancelFactor", m, x[1], x[0])))
