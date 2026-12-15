"""Inductive PA+ lemmas and a proof-producing polynomial normalizer."""

from functools import lru_cache
from .book import (
    N,
    Book,
    logic,
    connectives,
    eq,
    add,
    mul,
    succ,
    imp,
    ONE,
    ZERO,
)


def arithmetic(book):
    # Instantiate the variable-typed source axioms at arbitrary PA terms.
    for k, name in enumerate(("nonzero", "inject", "a0", "aS", "m0", "mS"), 1):

        def ax(b, a, *rest):
            return b.arithmetic(
                "pa_ax" + str(k), {"x": a} | ({"y": rest[0]} if rest else {})
            )

        book.add(name, "a" if k % 2 else "a b", ax)

    def induction(label, args, goal, base, step):
        def proof(b, *xs):
            *args, n = xs
            return b.induction(
                n,
                lambda t: goal(*args, t),
                lambda: base(b, *args),
                lambda x, h: step(b, *args, x, h),
            )

        book.add(label, args, proof)

    def at_s(b, p):
        return b.congr("S", (p,))

    induction(
        "za",
        "a",
        lambda a: eq(add(ZERO, a), a),
        lambda b: b.sym(b.law("a0", ZERO)),
        lambda b, x, h: b.chain(b.sym(b.law("aS", ZERO, x)), at_s(b, h)),
    )

    induction(
        "sa",
        "a b",
        lambda a, c: eq(add(succ(a), c), succ(add(a, c))),
        lambda b, a: b.chain(b.sym(b.law("a0", succ(a))), at_s(b, b.law("a0", a))),
        lambda b, a, x, h: b.chain(
            b.sym(b.law("aS", succ(a), x)), at_s(b, h), at_s(b, b.law("aS", a, x))
        ),
    )

    induction(
        "ac",
        "a b",
        lambda a, c: eq(add(a, c), add(c, a)),
        lambda b, a: b.chain(b.sym(b.law("a0", a)), b.sym(b.law("za", a))),
        lambda b, a, x, h: b.chain(
            b.sym(b.law("aS", a, x)), at_s(b, h), b.sym(b.law("sa", x, a))
        ),
    )

    def aa0(b, a, c):
        return b.chain(
            b.sym(b.law("a0", add(a, c))), b.same("+", b.refl(a), b.law("a0", c))
        )

    def aas(b, a, c, x, h):
        return b.chain(
            b.sym(b.law("aS", add(a, c), x)),
            at_s(b, h),
            b.law("aS", a, add(c, x)),
            b.same("+", b.refl(a), b.law("aS", c, x)),
        )

    induction(
        "aa",
        "a b c",
        lambda a, c, d: eq(add(add(a, c), d), add(a, add(c, d))),
        aa0,
        aas,
    )

    induction(
        "zm",
        "a",
        lambda a: eq(mul(ZERO, a), ZERO),
        lambda b: b.sym(b.law("m0", ZERO)),
        lambda b, x, h: b.chain(
            b.sym(b.law("mS", ZERO, x)), b.sym(b.law("a0", mul(ZERO, x))), h
        ),
    )

    def distribute0(b, a, c):
        return b.chain(
            b.same("*", b.refl(a), b.sym(b.law("a0", c))),
            b.law("a0", mul(a, c)),
            b.same("+", b.refl(mul(a, c)), b.law("m0", a)),
        )

    def distributen(b, a, c, x, h):
        return b.chain(
            b.same("*", b.refl(a), b.sym(b.law("aS", c, x))),
            b.sym(b.law("mS", a, add(c, x))),
            b.same("+", h, b.refl(a)),
            b.law("aa", mul(a, c), mul(a, x), a),
            b.same("+", b.refl(mul(a, c)), b.law("mS", a, x)),
        )

    induction(
        "dist",
        "a b c",
        lambda a, c, d: eq(mul(a, add(c, d)), add(mul(a, c), mul(a, d))),
        distribute0,
        distributen,
    )

    def sm0(b, a):
        return b.chain(
            b.sym(b.law("m0", succ(a))), b.law("m0", a), b.law("a0", mul(a, ZERO))
        )

    def smn(b, a, x, h):
        t = mul(a, x)
        mid = b.chain(
            b.law("aa", t, x, a),
            b.same("+", b.refl(t), b.law("ac", x, a)),
            b.sym(b.law("aa", t, a, x)),
        )
        return b.chain(
            b.sym(b.law("mS", succ(a), x)),
            b.same("+", h, b.refl(succ(a))),
            b.sym(b.law("aS", add(t, x), a)),
            at_s(b, mid),
            b.law("aS", add(t, a), x),
            b.same("+", b.law("mS", a, x), b.refl(succ(x))),
        )

    induction(
        "sm", "a b", lambda a, c: eq(mul(succ(a), c), add(mul(a, c), c)), sm0, smn
    )
    induction(
        "mc",
        "a b",
        lambda a, c: eq(mul(a, c), mul(c, a)),
        lambda b, a: b.chain(b.sym(b.law("m0", a)), b.sym(b.law("zm", a))),
        lambda b, a, x, h: b.chain(
            b.sym(b.law("mS", a, x)),
            b.same("+", h, b.refl(a)),
            b.sym(b.law("sm", x, a)),
        ),
    )

    def ma0(b, a, c):
        return b.chain(
            b.sym(b.law("m0", mul(a, c))),
            b.law("m0", a),
            b.same("*", b.refl(a), b.law("m0", c)),
        )

    def man(b, a, c, x, h):
        return b.chain(
            b.sym(b.law("mS", mul(a, c), x)),
            b.same("+", h, b.refl(mul(a, c))),
            b.sym(b.law("dist", a, mul(c, x), c)),
            b.same("*", b.refl(a), b.law("mS", c, x)),
        )

    induction(
        "ma",
        "a b c",
        lambda a, c, d: eq(mul(mul(a, c), d), mul(a, mul(c, d))),
        ma0,
        man,
    )

    def distrib_l(b, a, c, d):
        return b.chain(
            b.law("mc", add(a, c), d),
            b.law("dist", d, a, c),
            b.same("+", b.law("mc", d, a), b.law("mc", d, c)),
        )

    book.add("distL", "a b c", distrib_l)

    def one(b, a):
        return b.chain(
            b.sym(b.law("mS", a, ZERO)),
            b.same("+", b.sym(b.law("m0", a)), b.refl(a)),
            b.law("za", a),
        )

    book.add("m1", "a", one)
    book.add("om", "a", lambda b, a: b.chain(b.law("mc", ONE, a), b.law("m1", a)))
    book.add(
        "toS", "a", lambda b, a: b.chain(at_s(b, b.law("a0", a)), b.law("aS", a, ZERO))
    )

    def cancel0(b, a, c):
        e = eq(add(a, ZERO), add(c, ZERO))
        return b.deduct(e, b.chain(b.law("a0", a), b.hyp(e), b.sym(b.law("a0", c))))

    def canceln(b, a, c, x, h):
        e = eq(add(a, succ(x)), add(c, succ(x)))
        both = b.chain(b.law("aS", a, x), b.hyp(e), b.sym(b.law("aS", c, x)))
        return b.deduct(e, b.mp(b.mp(both, b.law("inject", add(a, x), add(c, x))), h))

    induction(
        "cancel",
        "a b c",
        lambda a, c, d: imp(eq(add(a, d), add(c, d)), eq(a, c)),
        cancel0,
        canceln,
    )
    return book


def base(verbose=False):
    return arithmetic(connectives(logic(Book(verbose))))


TWO = succ(ONE)


def double(t):
    return mul(TWO, t)


@lru_cache(16384)
def numeral(n):
    """Compact representation. A small public literal can also be unary."""
    if not isinstance(n, int) or n < 0:
        raise ValueError("natural number expected")
    if n < 3:
        return (ZERO, ONE, TWO)[n]
    if n % 2:
        return succ(numeral(n - 1))
    return double(numeral(n // 2))


@lru_cache(32768)
def as_number(t):
    if t == ZERO:
        return 0
    if t.op == "S":
        k = as_number(t.args[0])
        if k is not None:
            return k + 1
    if t.op == "*" and t.args[0] == TWO:
        k = as_number(t.args[1])
        if k is not None:
            return k * 2
    return None


class Normalize:
    """All coefficient arithmetic and polynomial identities produce PA proofs."""

    def __init__(self, b):
        self.b = b
        for f in (
            "inc",
            "sum",
            "product",
            "reduce",
            "plus",
            "times",
            "join",
            "arrange",
            "word",
            "monomial",
            "poly",
        ):
            setattr(self, f, lru_cache(maxsize=None)(getattr(self, f)))

    def inc(self, n):
        """S n = n+1."""
        b = self.b
        if n <= 1 or n % 2 == 0:
            return b.refl(succ(numeral(n)))
        if n == 3:
            first = b.sym(b.law("m1", TWO))
        else:
            first = b.refl(numeral(n - 1))
        half = numeral(n // 2)
        # SS(2*a) = 2*a + 2 = 2*(S a)
        val = double(half)
        return b.chain(
            b.congr("S", (b.congr("S", (first,)),)),
            b.congr("S", (b.law("toS", val),)),
            b.law("aS", val, ONE),
            b.law("mS", TWO, half),
            b.same("*", b.refl(TWO), self.inc(n // 2)),
        )

    def sum(self, m, n):
        b = self.b
        a, c = numeral(m), numeral(n)
        if m == 0:
            return b.law("za", c)
        if n == 0:
            return b.sym(b.law("a0", a))
        if n & 1:
            return b.chain(
                b.sym(b.law("aS", a, numeral(n - 1))),
                b.congr("S", (self.sum(m, n - 1),)),
                self.inc(m + n - 1),
            )
        if m & 1:
            return b.chain(b.law("ac", a, c), self.sum(n, m))

        def unfold(k):
            return b.sym(b.law("m1", TWO)) if k == 2 else b.refl(numeral(k))

        return b.chain(
            b.same("+", unfold(m), unfold(n)),
            b.sym(b.law("dist", TWO, numeral(m // 2), numeral(n // 2))),
            b.same("*", b.refl(TWO), self.sum(m // 2, n // 2)),
        )

    def product(self, m, n):
        b = self.b
        a, c = numeral(m), numeral(n)
        if m == 0:
            return b.law("zm", c)
        if n == 0:
            return b.sym(b.law("m0", a))
        if m == 1:
            return b.law("om", c)
        if n == 1:
            return b.law("m1", a)
        if m == 2:
            return b.refl(mul(a, c))
        if m & 1:
            return b.chain(
                b.law("sm", numeral(m - 1), c),
                b.same("+", self.product(m - 1, n), b.refl(c)),
                self.sum((m - 1) * n, n),
            )
        return b.chain(
            b.law("ma", TWO, numeral(m // 2), c),
            b.same("*", b.refl(TWO), self.product(m // 2, n)),
        )

    def word(self, xs):
        if not xs:
            return ONE
        if len(xs) == 1:
            return N(xs[0])
        return mul(N(xs[0]), self.word(xs[1:]))

    def monomial(self, entry):
        word, k = entry
        return mul(numeral(k), self.word(word))

    def poly(self, entries):
        if not entries:
            return ZERO
        head = self.monomial(entries[0])
        return head if len(entries) == 1 else add(head, self.poly(entries[1:]))

    def swap_inner(self, op, x, y, z):
        b = self.b
        assoc, comm = ("aa", "ac") if op == "+" else ("ma", "mc")
        return b.chain(
            b.sym(b.law(assoc, x, y, z)),
            b.same(op, b.law(comm, x, y), b.refl(z)),
            b.law(assoc, y, x, z),
        )

    def join(self, x, y):
        """Concatenate two sorted products into a sorted product."""
        b = self.b
        a, c = self.word(x), self.word(y)
        if not x:
            return b.law("om", c)
        if not y:
            return b.law("m1", a)
        if x[0] > y[0]:
            return b.chain(b.law("mc", a, c), self.join(y, x))
        if len(x) == 1:
            return b.refl(mul(a, c))
        return b.chain(
            b.law("ma", *a.args, c), b.same("*", b.refl(a.args[0]), self.join(x[1:], y))
        )

    def arrange(self, x, y):
        """(a*u)*(b*v) = (a*b)*(u*v) for two monomials."""
        b = self.b
        a, u = self.monomial(x).args
        c, v = self.monomial(y).args
        return b.chain(
            b.law("ma", a, u, mul(c, v)),
            b.same("*", b.refl(a), self.swap_inner("*", u, c, v)),
            b.sym(b.law("ma", a, c, mul(u, v))),
            b.same("*", self.product(x[1], y[1]), self.join(x[0], y[0])),
        )

    def plus(self, x, y):
        """Return sorted positive-coefficient polynomial and equality proof."""
        b = self.b
        a, c = self.poly(x), self.poly(y)
        if not x:
            return y, b.law("za", c)
        if not y:
            return x, b.sym(b.law("a0", a))
        if x[0][0] > y[0][0]:
            z, p = self.plus(y, x)
            return z, b.chain(b.law("ac", a, c), p)
        if x[0][0] < y[0][0]:
            if len(x) == 1:
                return x + y, b.refl(add(a, c))
            z, p = self.plus(x[1:], y)
            return x[:1] + z, b.chain(
                b.law("aa", *a.args, c), b.same("+", b.refl(a.args[0]), p)
            )
        word = x[0][0]
        m, n = x[0][1], y[0][1]
        key = (word, m + n)
        left, right = self.monomial(x[0]), self.monomial(y[0])
        sum_head = b.chain(
            b.sym(b.law("distL", numeral(m), numeral(n), self.word(word))),
            b.same("*", self.sum(m, n), b.refl(self.word(word))),
        )
        if len(x) == len(y) == 1:
            return (key,), sum_head
        if len(x) == 1:
            return (key,) + y[1:], b.chain(
                b.sym(b.law("aa", a, *c.args)), b.same("+", sum_head, b.refl(c.args[1]))
            )
        if len(y) == 1:
            z, p = self.plus(y, x)
            return z, b.chain(b.law("ac", a, c), p)
        t, u = a.args[1], c.args[1]
        z, p = self.plus(x[1:], y[1:])
        return (key,) + z, b.chain(
            b.law("aa", left, t, c),
            b.same("+", b.refl(left), self.swap_inner("+", t, right, u)),
            b.sym(b.law("aa", left, right, add(t, u))),
            b.same("+", sum_head, p),
        )

    def times(self, x, y):
        b = self.b
        a, c = self.poly(x), self.poly(y)
        if not x:
            return (), b.law("zm", c)
        if not y:
            return (), b.sym(b.law("m0", a))
        if len(x) == len(y) == 1:
            (u, m), (v, n) = x[0], y[0]
            return ((tuple(sorted(u + v)), m * n),), self.arrange(x[0], y[0])
        if len(x) > 1:
            step = b.law("distL", *a.args, c)
            t, p = self.times(x[:1], y)
            u, q = self.times(x[1:], y)
        else:
            step = b.law("dist", a, *c.args)
            t, p = self.times(x, y[:1])
            u, q = self.times(x, y[1:])
        z, r = self.plus(t, u)
        return z, b.chain(step, b.same("+", p, q), r)

    def reduce(self, t):
        b = self.b
        n = as_number(t)
        if n is not None and t == numeral(n):
            if not n:
                return (), b.refl(ZERO)
            return (((), n),), b.sym(b.law("m1", t))
        if not t.args:
            return (((t.op,), 1),), b.sym(b.law("om", t))
        if t.op == "S":
            x, p = self.reduce(add(t.args[0], ONE))
            return x, b.chain(b.law("toS", t.args[0]), p)
        if t.op not in {"+", "*"}:
            raise ValueError("unsupported polynomial term")
        x, p = self.reduce(t.args[0])
        y, q = self.reduce(t.args[1])
        z, r = (self.plus if t.op == "+" else self.times)(x, y)
        return z, b.chain(b.same(t.op, p, q), r)

    def prove(self, left, right):
        if left == right:
            return self.b.refl(left)
        x, p = self.reduce(left)
        y, q = self.reduce(right)
        if x != y:
            raise ValueError(f"not a polynomial identity: {x} != {y}")
        return self.b.chain(p, self.b.sym(q))

    def bridge(self, left, right, *steps):
        """Reconnect a sequence of oriented equalities through proved ring identities."""
        b = self.b
        chain = []
        for p in steps:
            x, y = p.formula.args
            if x != left:
                chain.append(self.prove(left, x))
            chain.append(p)
            left = y
        if left != right or not chain:
            chain.append(self.prove(left, right))
        return b.chain(*chain)

    def cancel(self, left, right, extra, *steps):
        p = self.bridge(add(left, extra), add(right, extra), *steps)
        return self.b.mp(p, self.b.law("cancel", left, right, extra))
