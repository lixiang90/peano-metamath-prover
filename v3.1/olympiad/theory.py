"""Natural-number order and division derived from PA by explicit induction."""

from .book import (
    N,
    ZERO,
    ONE,
    eq,
    neg,
    either,
    lt,
    succ,
    add,
    mul,
    exists,
    div,
    replace,
)
from .ring import Normalize, base, numeral


class Theory:
    """Derived rules for use inside a natural deduction proof."""

    def __init__(self, b):
        self.b = b
        self.r = Normalize(b)

    def less(self, a, c):
        return self.b.law("less", a, c, self.b.fresh())

    def witness(self, goal, value, p):
        if goal.op != "exists":
            raise ValueError("existential expected")
        return self.b.exists_intro(*goal.args, value, p)

    def gap(self, left, right, value, *steps):
        b = self.b
        rule = self.less(left, right)
        p = self.r.bridge(right, add(left, succ(value)), *steps)
        return b.at(rule, 1, self.witness(rule.formula.args[1], value, p))

    def open_gap(self, p, fn):
        b = self.b
        e = b.at(self.less(*p.formula.args), 0, p)
        return b.eliminate(e, fn)

    def cover(self, a, zero, step):
        b = self.b
        p = b.law("cover", a, b.fresh())
        return b.split(p, zero, lambda h: b.eliminate(h, step))

    def compare(self, a, c, ge, lt):
        """ge gets a witness for c=a+k; lt gets a witness for a=c+S k."""
        b = self.b
        p = b.law("compare", a, c, b.fresh())
        return b.split(p, lambda h: b.eliminate(h, ge), lambda h: self.open_gap(h, lt))

    def trichotomy(self, a, c, equal, less, greater):
        b = self.b

        def ge(k, p):
            def same(h):
                e = b.sym(self.r.bridge(c, a, p, b.same("+", b.refl(a), h)))
                return equal(e)

            def positive(t, h):
                return less(self.gap(a, c, t, p, b.same("+", b.refl(a), h)))

            return self.cover(k, same, positive)

        def more(k, p):
            return greater(self.gap(c, a, k, p))

        return self.compare(a, c, ge, more)

    def change(self, proof, p, q):
        """Transport an equality or order fact along two oriented identities."""
        b = self.b
        u, v = p.formula.args
        x, y = q.formula.args
        if proof.formula.op not in ("=", "<") or proof.formula.args != (u, x):
            raise ValueError("transport mismatch")
        e = b.ax("eq-congr", dict(s0=u, s1=v, t0=x, t1=y, binpred=N(proof.formula.op)))
        return b.at(b.mp(b.and_intro(p, q), e), 0, proof)

    def derive(self, name, *terms, facts):
        return self.b.ap(self.b.law(name, *terms), *facts)

    def drop_zero(self, a, c, h):
        """a+c=0 implies a=0."""
        return self.b.mp(h, self.b.law("zeroSum", a, c))

    def divide(self, d, a):
        return self.b.ax("df-divides", dict(a=d, b=a, x0=self.b.fresh()))

    def pack(self, d, a, value, p):
        r = self.divide(d, a)
        return self.b.at(r, 1, self.witness(r.formula.args[1], value, p))

    def unpack(self, h, fn):
        p = self.b.at(self.divide(*h.formula.args), 0, h)
        return self.b.eliminate(p, fn)

    def simplify_product(self, h, const, op="*"):
        return self.b.same(op, h, self.b.refl(const))


def order(book):
    def less(b, a, c, z):
        # z stays bound. Only the two free arguments of pa_ax7 are instantiated.
        x, y = b.fresh(), b.fresh()
        p = b.ax("pa_ax7", dict(x=x, y=y, z=z))
        for v, t in [(x, a), (y, c)]:
            p = b.forall_elim(b.forall_intro(v, p), t)
        return p

    book.add("less", "a b x0", less, distinct={("a", "x0"), ("b", "x0")})

    def cover(b, n, t):
        def pred(x):
            return either(eq(x, ZERO), exists(t, eq(x, succ(t))))

        def step(x, h):
            claim = pred(succ(x))
            return b.or_intro(
                claim, 1, b.exists_intro(t, claim.args[1].args[1], x, b.refl(succ(x)))
            )

        return b.induction(
            n, pred, lambda: b.or_intro(pred(ZERO), 0, b.refl(ZERO)), step
        )

    book.add("cover", "a x0", cover, distinct={("a", "x0")})

    def zero_sum(b, a, c):
        t = Theory(b)
        h = b.hyp(eq(add(a, c), ZERO))

        def positive(u, p):
            mid = b.chain(b.sym(h), b.same("+", p, b.refl(c)), b.law("sa", u, c))
            return b.explosion(mid, b.law("nonzero", add(u, c)), eq(a, ZERO))

        return b.deduct(h.formula, t.cover(a, lambda p: p, positive))

    book.add("zeroSum", "a b", zero_sum)

    def no_self(b, a, c):
        t = Theory(b)
        e = eq(a, add(a, succ(c)))
        proof = t.r.cancel(ZERO, succ(c), a, b.hyp(e))
        return b.exclude(e, proof, b.law("nonzero", c))

    book.add("noSelf", "a b", no_self)

    def irreflexive(b, a):
        t = Theory(b)
        h = b.hyp(lt(a, a))

        def contradiction(k, p):
            return b.explosion(p, b.law("noSelf", a, k), neg(lt(a, a)))

        p = t.open_gap(h, contradiction)
        return b.exclude(h.formula, h, p)

    book.add("irreflexive", "a", irreflexive)

    def compare(b, a, c, v):
        t = Theory(b)

        def pred(x):
            return either(exists(v, eq(c, add(x, v))), lt(c, x))

        def base():
            h = pred(ZERO)
            p = t.witness(h.args[0], c, b.sym(b.law("za", c)))
            return b.or_intro(h, 0, p)

        def step(x, h):
            wanted = pred(succ(x))

            def advance(j):
                def with_witness(k, q):
                    def zero(p):
                        e = b.chain(q, b.same("+", b.refl(x), p), b.sym(b.law("a0", x)))
                        after = t.gap(c, succ(x), ZERO, b.congr("S", (b.sym(e),)))
                        return b.or_intro(wanted, 1, after)

                    def positive(u, p):
                        e = t.r.bridge(c, add(succ(x), u), q, b.same("+", b.refl(x), p))
                        return b.or_intro(wanted, 0, t.witness(wanted.args[0], u, e))

                    return t.cover(k, zero, positive)

                return b.eliminate(rename(b, j), with_witness)

            def beyond(j):
                def later(u, p):
                    return b.or_intro(
                        wanted, 1, t.gap(c, succ(x), succ(u), b.congr("S", (p,)))
                    )

                return t.open_gap(j, later)

            return b.split(h, advance, beyond)

        return b.induction(a, pred, base, step)

    book.add("compare", "a b x0", compare, distinct={("a", "x0"), ("b", "x0")})
    return book


def rename(b, p):
    """Alpha-rename a quantified assertion before opening it."""
    x, body = p.formula.args
    y = b.fresh()
    h = b.hyp(eq(x, y))
    t = b.deduct(h.formula, b.formula_subst(body, x, y, h))
    law = b.ax(
        "alpha_3",
        dict(x=x, y=y, phi=body, psi=replace(body, x, y), quant=N(p.formula.op)),
    )
    return b.at(b.mp(b.gen(t, x, y), law), 0, p)


def divisibility(book):
    def unit(b, a, c):
        t = Theory(b)
        f = eq(mul(a, c), ONE)
        h = b.hyp(f)

        def zero(p):
            k = t.r.bridge(ZERO, ONE, b.sym(b.same("*", p, b.refl(c))), h)
            return b.explosion(k, b.law("nonzero", ZERO), eq(a, ONE))

        def positive(x, p):
            def other_zero(q):
                k = t.r.bridge(ZERO, ONE, b.sym(b.same("*", b.refl(a), q)), h)
                return b.explosion(k, b.law("nonzero", ZERO), eq(a, ONE))

            def other_pos(y, q):
                offset = mul(a, y)
                mid = t.r.bridge(
                    succ(add(x, offset)),
                    ONE,
                    b.same("+", b.sym(p), b.refl(offset)),
                    b.same("*", b.refl(a), b.sym(q)),
                    h,
                )
                both = b.mp(mid, b.law("inject", add(x, offset), ZERO))
                return b.chain(p, b.congr("S", (t.drop_zero(x, offset, both),)))

            return t.cover(c, other_zero, other_pos)

        return b.deduct(f, t.cover(a, zero, positive))

    book.add("unit", "a b", unit)

    def div_unit(b, d):
        t = Theory(b)
        a = div(d, ONE)

        def evidence(u, h):
            return b.mp(b.sym(h), b.law("unit", d, u))

        return b.deduct(a, t.unpack(b.hyp(a), evidence))

    book.add("divUnit", "a", div_unit)
    book.add("divZero", "a", lambda b, d: Theory(b).pack(d, ZERO, ZERO, b.law("m0", d)))

    def multiple(b, d, a, c):
        t = Theory(b)

        def finish(u, h):
            p = t.r.bridge(mul(c, a), mul(d, mul(c, u)), b.same("*", b.refl(c), h))
            return t.pack(d, mul(c, a), mul(c, u), p)

        f = div(d, a)
        return b.deduct(f, t.unpack(b.hyp(f), finish))

    book.add("multiple", "a b c", multiple)

    def div_sum(b, d, a, c):
        t = Theory(b)

        def finish(u, h, v, k):
            p = b.chain(b.same("+", h, k), b.sym(b.law("dist", d, u, v)))
            return t.pack(d, add(a, c), add(u, v), p)

        f, g = div(d, a), div(d, c)
        q = t.unpack(
            b.hyp(f), lambda u, h: t.unpack(b.hyp(g), lambda v, k: finish(u, h, v, k))
        )
        return b.ded(q, f, g)

    book.add("divSum", "a b c", div_sum)

    def div_change(b, d, a, c):
        t = Theory(b)
        f, g = div(d, a), eq(a, c)

        def finish(u, h):
            return t.pack(d, c, u, b.chain(b.sym(b.hyp(g)), h))

        return b.ded(t.unpack(b.hyp(f), finish), f, g)

    book.add("divChange", "a b c", div_change)

    def div_diff(b, d, a, c):
        t = Theory(b)
        f, g = div(d, a), div(d, add(a, c))

        def finish(u, h, v, k):
            # a=d*u and a+c=d*v. Compare arbitrary natural quotients.
            def forward(w, p):
                q = t.r.cancel(
                    c,
                    mul(d, w),
                    a,
                    k,
                    b.same("*", b.refl(d), p),
                    b.same("+", b.sym(h), b.refl(mul(d, w))),
                )
                return t.pack(d, c, w, q)

            def backward(w, p):
                rem = mul(d, succ(w))
                du = b.chain(h, b.same("*", b.refl(d), p), b.law("dist", d, v, succ(w)))
                # a=d*v+rem. Then c+rem+d*v=d*v so c=0.
                q = t.r.cancel(
                    add(c, rem), ZERO, mul(d, v), b.same("+", b.sym(du), b.refl(c)), k
                )
                return t.pack(
                    d, c, ZERO, b.chain(t.drop_zero(c, rem, q), b.law("m0", d))
                )

            return t.compare(u, v, forward, backward)

        q = t.unpack(
            b.hyp(f), lambda u, h: t.unpack(b.hyp(g), lambda v, k: finish(u, h, v, k))
        )
        return b.ded(q, f, g)

    book.add("divDiff", "a b c", div_diff)
    return book


def library(verbose=False):
    return divisibility(order(base(verbose)))


def combine(t, premises, weights, goal):
    """Construct d|goal from a checked integer combination of d|fi facts."""
    b = t.b
    if (
        not premises
        or len(weights) != len(premises)
        or any(p.formula.op != "divides" for p in premises)
    ):
        raise ValueError("expected divisibility hypotheses")
    d = premises[0].formula.args[0]
    if any(p.formula.args[0] != d for p in premises):
        raise ValueError("unequal divisors")
    if not all(type(x) is int and abs(x) <= 100000 for x in weights):
        raise ValueError("bad coefficients")

    def side(sign):
        result = None
        for p, k in zip(premises, weights):
            if sign * k <= 0:
                continue
            a = p.formula.args[1]
            if abs(k) > 1:
                p = b.mp(p, b.law("multiple", d, a, numeral(abs(k))))
            if result is None:
                result = p
            else:
                result = b.ap(
                    b.law("divSum", d, result.formula.args[1], p.formula.args[1]),
                    result,
                    p,
                )
        return result if result else b.law("divZero", d)

    pos, minus = side(1), side(-1)
    u, v = pos.formula.args[1], minus.formula.args[1]
    e = t.r.prove(u, add(v, goal))
    both = b.ap(b.law("divChange", d, u, add(v, goal)), pos, e)
    return b.ap(b.law("divDiff", d, v, goal), minus, both)
