"""Derived strong induction and prime-divisor elimination in PA+.

All choices of witnesses are discharged before the public lemmas are
written. The argument uses the least positive multiplier m such that
p divides m*b, without any assumption of unique factorization or gcd.
"""

from .book import N, ZERO, ONE, lt, succ, allof, imp, eq, mul, add, div, neg, chain_imp
from .theory import Theory
from .descent import successor_gap


def prime(n):
    return N("prime", n)


def congruence(book):
    def prove(b, a, c, e, f):
        t = Theory(b)
        p, q = b.hyp(eq(a, e)), b.hyp(eq(c, f))

        def direction(p, q):
            x, y = p.formula.args
            s, r = q.formula.args
            h = b.hyp(div(x, s))

            def use(v, k):
                return t.pack(y, r, v, b.chain(b.sym(q), k, b.same("*", p, b.refl(v))))

            return b.deduct(h.formula, t.unpack(h, use))

        both = b.iff_intro(direction(p, q), direction(b.sym(p), b.sym(q)))
        return b.ded(both, p.formula, q.formula)

    book.add("cong_divides", "a b c d", prove)
    return book


def transitive(t, p, q):
    """Infer a<c from a<b and b<c by giving a gap."""
    a, x = p.formula.args
    y, c = q.formula.args
    if x != y:
        raise ValueError("incompatible bounds")
    b = t.b
    return t.open_gap(
        p,
        lambda j, f: t.open_gap(
            q,
            lambda k, g: t.gap(
                a, c, add(j, succ(k)), g, b.same("+", f, b.refl(succ(k)))
            ),
        ),
    )


def strong(t, n, pred, fn):
    """Prove pred(n) if fn(i, smaller) proves pred(i) for fresh i.

    The callback smaller(j,h) requires a proof h of j<i. Encoded using
    ordinary induction on an upper bound, with one generalized index.
    """
    b = t.b
    v = b.fresh()
    truth = b.refl(ZERO)

    def invariant(m):
        return imp(truth.formula, allof(v, imp(lt(v, m), pred(v))))

    def start():
        h = b.hyp(lt(v, ZERO))

        def impossible(k, p):
            bad = b.chain(p, b.sym(b.law("aS", v, k)))
            return b.explosion(bad, b.law("nonzero", add(v, k)), pred(v))

        case = b.deduct(h.formula, t.open_gap(h, impossible))
        return b.lift(b.gen(case, v), truth.formula)

    def step(m, ih):
        i = b.fresh()
        bound = b.hyp(lt(i, succ(m)))

        def smaller(j, h):
            if h.formula != lt(j, i):
                raise ValueError("no strict decrease")

            def raise_bound(w, p):
                def put(d, q):
                    return t.gap(j, m, add(w, d), q, b.same("+", p, b.refl(d)))

                return successor_gap(t, bound, put)

            ok = t.open_gap(h, raise_bound)
            return b.mp(ok, b.via(b.mp(truth, ih), j))

        result = fn(i, smaller)
        if result.formula != pred(i):
            raise ValueError("wrong induction property")
        general = b.gen(b.deduct(bound.formula, result), i)
        renamed = b.at(b.rename_forall(general.formula, v), 0, general)
        return b.lift(renamed, truth.formula)

    proof = b.induction(succ(n), invariant, start, step)
    at = b.via(b.mp(truth, proof), n)
    return b.mp(t.gap(n, succ(n), ZERO), at)


def divides_self(t, a):
    return t.pack(a, a, ONE, t.r.prove(a, mul(a, ONE)))


def change_value(t, fact, value, *steps):
    b = t.b
    p, u = fact.formula.args
    move = t.r.bridge(u, value, *steps)
    return b.ap(b.law("divChange", p, u, value), fact, move)


def prime_product(book):
    """For prime p, 0<a<p and p|ab, prove p|b."""

    def prove(b, p, a0, y):
        t = Theory(b)
        pr = b.hyp(prime(p))
        definition = b.ax("df-prime", dict(a=p, x0=b.fresh()))
        divisors = b.and_elim(b.at(definition, 0, pr), 1)

        def hit(n):
            return div(p, mul(n, y))

        def goal(a):
            return chain_imp(lt(ZERO, a), lt(a, p), hit(a), div(p, y))

        def outer(a, earlier):
            positive = b.hyp(lt(ZERO, a))
            below = b.hyp(lt(a, p))
            factor = b.hyp(hit(a))
            no = b.hyp(neg(div(p, y)))

            # With this counterexample, no smaller positive multiplier hits.
            def property_(n):
                return imp(hit(n), div(a, n))

            def inner(n, previous):
                h = b.hyp(hit(n))

                def ge(w, e):
                    # n=a+w. Subtract a*y to get p|(w*y) and invoke IH.
                    total = change_value(
                        t, h, add(mul(a, y), mul(w, y)), b.same("*", e, b.refl(y))
                    )
                    k = b.ap(b.law("divDiff", p, mul(a, y), mul(w, y)), factor, total)

                    def reduce(j, d):
                        dec = t.gap(w, n, j, e, b.same("+", d, b.refl(w)))
                        rest = b.mp(k, previous(w, dec))
                        both = b.ap(b.law("divSum", a, a, w), divides_self(t, a), rest)
                        return change_value(t, both, n, b.sym(e))

                    return t.open_gap(positive, reduce)

                def lt_case(w, e):
                    def zero(k):
                        return change_value(t, b.law("divZero", a), n, b.sym(k))

                    def pos(i, k):
                        smaller = t.gap(n, a, w, e)
                        under = transitive(t, smaller, below)
                        solved = b.ap(
                            earlier(n, smaller), t.gap(ZERO, n, i, k), under, h
                        )
                        return b.explosion(solved, no, div(a, n))

                    return t.cover(n, zero, pos)

                return b.deduct(h.formula, t.compare(a, n, ge, lt_case))

            closure = strong(t, p, property_, inner)
            divided = t.pack(p, mul(p, y), y, b.refl(mul(p, y)))
            choices = b.mp(b.mp(divided, closure), b.via(divisors, a))

            def unit(h):
                return change_value(t, factor, y, b.same("*", h, b.refl(y)))

            def whole(h):
                bad = t.change(below, h, b.refl(p))
                return b.explosion(bad, b.law("irreflexive", p), div(p, y))

            result = b.raa(div(p, y), b.split(choices, unit, whole), no)
            return b.ded(result, positive.formula, below.formula, factor.formula)

        return b.deduct(pr.formula, strong(t, a0, goal, outer))

    book.add("primeProduct", "a b c", prove)
    return book
