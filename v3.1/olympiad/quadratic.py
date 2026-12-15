"""Modular exclusion for two positive squares via certified inverses.

If the congruence C + D*t^2 = 0 (mod m) has no solution, any solution
of m | C*x^2 + D*y^2 must have m | x, provided every nonzero residue
is invertible. Both finite claims are proved for each actual modulus.
"""

from .book import N, ZERO, eq, exists, either, div, add, mul, sq, lt, succ
from .theory import Theory
from .modproof import (
    partition,
    split_residues,
    multiple,
    quotient,
    evaluate,
    disagree,
)
from .ring import numeral
from .euclid import change_value


def unit_or_zero(book, m):
    name = f"inverse{m}"
    if name in book.entries:
        return name
    partition(book, m)
    M = numeral(m)

    def proof(b, x, j, k):
        t = Theory(b)
        target = either(div(M, x), exists(j, exists(k, eq(mul(j, x), succ(mul(M, k))))))

        def case(r, u, p):
            if not r:
                d = t.pack(M, x, u, t.r.bridge(x, mul(M, u), p))
                return b.or_intro(target, 0, d)
            v = pow(r, -1, m)
            w = (v * r - 1) // m
            j0 = numeral(v)
            k0 = add(mul(j0, u), numeral(w))
            y = t.r.bridge(mul(j0, x), succ(mul(M, k0)), b.same("*", b.refl(j0), p))
            inner = exists(k, eq(mul(j0, x), succ(mul(M, k))))
            pair = t.witness(target.args[1], j0, t.witness(inner, k0, y))
            return b.or_intro(target, 1, pair)

        return split_residues(t, m, x, case)

    book.add(name, "a x0 x1", proof, distinct={("a", "x0"), ("a", "x1"), ("x0", "x1")})
    return name


def forbid(book, m, c, d):
    name = f"noResidue{m}_{c}_{d}"
    if name in book.entries:
        return name
    if any((c + d * r * r) % m == 0 for r in range(m)):
        raise ValueError("a square root exists")
    partition(book, m)
    M, C, D = map(numeral, (m, c, d))

    def proof(b, x):
        t = Theory(b)
        expr = add(C, mul(D, sq(x)))
        h = b.hyp(div(M, expr))

        def use(k, fact):
            def case(r, u, p):
                coeffs, rem = quotient([c, 0, d], m, r)
                z = evaluate(coeffs, u)
                repl = b.term_subst(expr, x, p.formula.args[1], p)
                both = t.r.bridge(
                    multiple(M, k, ZERO),
                    multiple(M, z, numeral(rem)),
                    b.sym(fact),
                    repl,
                )
                return disagree(t, m, k, 0, z, rem, both)

            return split_residues(t, m, x, case)

        return b.deduct(h.formula, t.unpack(h, use))

    book.add(name, "a", proof)
    return name


def force_divisor(book, m, c, d):
    name = f"vanish{m}_{c}_{d}"
    if name in book.entries:
        return name
    inverse = unit_or_zero(book, m)
    no = forbid(book, m, c, d)
    M, C, D = map(numeral, (m, c, d))

    def proof(b, x, y):
        t = Theory(b)
        value = add(mul(C, sq(x)), mul(D, sq(y)))
        h = b.hyp(div(M, value))

        def reject(j, k, e):
            rest = mul(j, y)
            extra = mul(C, add(mul(M, sq(k)), add(k, k)))
            correction = mul(M, extra)
            goal = add(C, mul(D, sq(rest)))
            f = b.mp(h, b.law("multiple", M, value, sq(j)))
            lifted = b.same(
                "+", b.same("*", b.refl(C), b.same("*", e, e)), b.refl(mul(D, sq(rest)))
            )
            total = change_value(t, f, add(correction, goal), lifted)
            trivial = t.pack(M, correction, extra, b.refl(correction))
            residual = b.ap(b.law("divDiff", M, correction, goal), trivial, total)
            bad = b.mp(residual, b.law(no, rest))
            return b.explosion(bad, b.law("nonzero", ZERO), div(M, x))

        cases = b.law(inverse, x, b.fresh(), b.fresh())
        answer = b.split(
            cases,
            lambda direct: direct,
            lambda p: b.eliminate(
                p, lambda j, q: b.eliminate(q, lambda k, e: reject(j, k, e))
            ),
        )
        return b.deduct(h.formula, answer)

    book.add(name, "a b", proof)
    return name


def le(x, y):
    return N("le", x, y)


def nonstrict(t, x, y, z, e):
    """Use y=x+z to prove x<=y using the PA+ definition."""
    b = t.b
    df = b.ax("df-le", dict(a=x, b=y))
    target = df.formula.args[1]

    def zero(f):
        q = t.r.bridge(y, x, e, b.same("+", b.refl(x), f))
        return b.or_intro(target, 1, b.sym(q))

    def pos(j, f):
        q = t.gap(x, y, j, e, b.same("+", b.refl(x), f))
        return b.or_intro(target, 0, q)

    return b.at(df, 1, t.cover(z, zero, pos))


def lower_square(book):
    def proof(b, m, x):
        t = Theory(b)
        pos = b.hyp(lt(ZERO, x))
        h = b.hyp(div(m, x))
        goal = le(sq(m), sq(x))

        def use(k, e):
            def zero(p):
                z = t.r.bridge(x, ZERO, e, b.same("*", b.refl(m), p))
                bad = t.change(pos, b.refl(ZERO), z)
                return b.explosion(bad, b.law("irreflexive", ZERO), goal)

            def positive(j, p):
                v = mul(m, j)
                q = t.r.bridge(x, add(m, v), e, b.same("*", b.refl(m), p))
                rest = add(mul(v, v), add(mul(m, v), mul(m, v)))
                f = t.r.bridge(sq(x), add(sq(m), rest), b.same("*", q, q))
                return nonstrict(t, sq(m), sq(x), rest, f)

            return t.cover(k, zero, positive)

        return b.ded(t.unpack(h, use), pos.formula, h.formula)

    book.add("squareLower", "a b", proof)
    return book


def join_coprime(t, left, right, m, n):
    """Given m|x and n|x, use a computed Bezout identity to get mn|x."""
    b = t.b
    x = left.formula.args[1]
    M, N = map(numeral, (m, n))
    if left.formula != div(M, x) or right.formula != div(N, x):
        raise ValueError("divisors do not match")
    a = pow(n, -1, m)
    c = (a * n - 1) // m
    A, C = map(numeral, (a, c))
    p = numeral(m * n)
    low = mul(mul(C, M), x)

    def use(u, e, v, f):
        hi = t.r.bridge(
            add(low, x), mul(p, mul(A, u)), b.same("*", b.refl(mul(A, N)), e)
        )
        lo = t.r.bridge(low, mul(p, mul(C, v)), b.same("*", b.refl(mul(C, M)), f))
        first = t.pack(p, low, mul(C, v), lo)
        both = t.pack(p, add(low, x), mul(A, u), hi)
        return b.ap(b.law("divDiff", p, low, x), first, both)

    return t.unpack(left, lambda u, e: t.unpack(right, lambda v, f: use(u, e, v, f)))
