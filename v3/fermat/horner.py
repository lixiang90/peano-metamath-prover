"""Compose learned local equalities into exact positive Horner polynomials.

Coefficients are literal sums of ones. The polynomial recursion is a plan,
not a proof rule. Every returned value includes PA evidence.
"""

from functools import lru_cache
from math import comb

from pa_prover_v21.kernel import eq
from v3.depth.panel import add, mul
from .induction import ONE, ZERO, nat, power, repeated


def row(p):
    return tuple(comb(p, i) for i in range(p + 1))


def increment(p):
    inside = row(p)[1:-1]
    if not inside or any(k % p for k in inside):
        raise ValueError("interior coefficients must be multiples of the exponent")
    return tuple(k // p for k in inside)


def literal(n):
    if n < 1:
        raise ValueError("positive coefficients only")
    return repeated(ONE, n)


def horner(x, coefficients, literal=literal):
    """Lowest coefficient first. The leading coefficient one stays explicit."""
    if len(coefficients) == 1:
        return literal(coefficients[0])
    return add(mul(x, horner(x, coefficients[1:], literal)), literal(coefficients[0]))


class Pascal:
    literal = staticmethod(literal)

    def horner(self, coefficients):
        return horner(self.x, coefficients, self.literal)

    def numeral(self, p):
        return self.b.sum_ones(p)

    def __init__(self, b, x, lemmas):
        self.b = b
        self.x = x
        self.lemmas = lemmas

    def use(self, name, **kwargs):
        return self.b.use(self.lemmas[name], **kwargs)

    @lru_cache(maxsize=128)
    def unit(self, x):
        """x*1 = x."""
        b = self.b
        return b.chain(
            b.sym(b.arithmetic("pa_ax6", dict(x=x, y=ZERO))),
            b.same("+", b.sym(b.arithmetic("pa_ax5", dict(x=x))), b.refl(x)),
            self.use("plus", a=ZERO, b=x),
            b.sym(b.arithmetic("pa_ax3", dict(x=x))),
        )

    @lru_cache(maxsize=128)
    def plus(self, n, m):
        b = self.b
        if n == 1:
            return b.refl(self.literal(m + 1))
        return b.trans(
            self.use("assoc", a=ONE, b=self.literal(n - 1), c=self.literal(m)),
            b.same("+", b.refl(ONE), self.plus(n - 1, m)),
        )

    @lru_cache(maxsize=128)
    def times(self, n, m):
        b = self.b
        if m == 1:
            return self.unit(self.literal(n))
        return b.chain(
            self.use("spread", a=self.literal(n), b=ONE, c=self.literal(m - 1)),
            b.same("+", self.unit(self.literal(n)), self.times(n, m - 1)),
            self.plus(n, n * (m - 1)),
        )

    def merge(self, a, d):
        """H(a)+H(d) when deg(a)=deg(d)+1."""
        b, x = self.b, self.x
        if len(a) != len(d) + 1:
            raise ValueError("wrong coefficient lists")
        left = self.horner(a[1:])
        plus = self.plus(a[0], d[0])
        if len(d) == 1:
            proof = self.use(
                "assoc", a=mul(x, left), b=self.literal(a[0]), c=self.literal(d[0])
            )
            return b.trans(proof, b.same("+", b.refl(mul(x, left)), plus))
        proof = self.use(
            "merge",
            a=x,
            b=left,
            c=self.literal(a[0]),
            d=self.horner(d[1:]),
            e=self.literal(d[0]),
        )
        return b.trans(
            proof, b.same("+", b.same("*", b.refl(x), self.merge(a[1:], d[1:])), plus)
        )

    def binomial(self, p):
        b, x = self.b, self.x
        if p == 1:
            return b.same("+", b.sym(self.unit(x)), b.refl(ONE))
        a = row(p - 1)
        tail = self.horner(a[1:])
        t = self.horner(a)
        one_t = b.trans(self.use("times", a=ONE, b=tail), self.unit(tail))
        previous = b.same("*", b.refl(add(x, ONE)), self.binomial(p - 1))
        shift = self.use("grow", a=x, b=tail, c=ONE, d=ONE)
        combined = b.trans(b.same("+", b.refl(t), one_t), self.merge(a, a[1:]))
        result = b.chain(
            previous,
            shift,
            b.same("+", b.same("*", b.refl(x), combined), self.unit(ONE)),
        )
        if result.formula != eq(power(add(x, ONE), p), self.horner(row(p))):
            raise ValueError("wrong Pascal row")
        return result

    def scale(self, p, coefs):
        """p * H(q) -> H(p*q) with a PA proof of each coefficient."""
        b, x = self.b, self.x
        c = self.times(p, coefs[0])
        if len(coefs) == 1:
            return c
        distribute = self.use(
            "scale",
            a=self.literal(p),
            b=x,
            c=self.horner(coefs[1:]),
            d=self.literal(coefs[0]),
        )
        return b.trans(
            distribute, b.same("+", b.same("*", b.refl(x), self.scale(p, coefs[1:])), c)
        )

    def leading(self, coefs):
        """x^m + H(c), where c has m positive coefficients."""
        b, x = self.b, self.x
        if len(coefs) == 1:
            return b.same("+", b.sym(self.unit(x)), b.refl(self.literal(coefs[0])))
        split = self.use(
            "top",
            a=x,
            b=power(x, len(coefs) - 1),
            c=self.horner(coefs[1:]),
            d=self.literal(coefs[0]),
        )
        return b.trans(
            split,
            b.same(
                "+",
                b.same("*", b.refl(x), self.leading(coefs[1:])),
                b.refl(self.literal(coefs[0])),
            ),
        )

    def prove(self, p):
        b, x = self.b, self.x
        coefficients = increment(p)
        poly = self.horner(coefficients)
        h = mul(x, poly)
        full = self.binomial(p)
        swapped = self.use("swap", a=self.literal(p), b=x, c=poly)
        reordered = b.chain(
            b.same("*", b.sym(self.numeral(p)), b.refl(h)),
            swapped,
            b.same("*", b.refl(x), self.scale(p, coefficients)),
        )
        inner = row(p)[1:-1]
        split = self.use("edge", a=x, b=power(x, p - 1), c=ONE, d=self.horner(inner))
        right = b.chain(
            b.same("+", b.refl(add(power(x, p), ONE)), reordered),
            split,
            b.same("+", b.same("*", b.refl(x), self.leading(inner)), b.refl(ONE)),
        )
        answer = b.chain(b.power_same(p, b.successor(x)), full, b.sym(right))
        if answer.formula.args[1] != add(add(power(x, p), ONE), mul(nat(p), h)):
            raise ValueError("wrong induction increment")
        return answer, h
