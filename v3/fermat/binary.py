"""Log-size coefficients, proved with the same learned Pascal equalities.

2q is written (1+1)*q and 2q+1 is written (1+1)*q+1.  The base case
is one.  The public exponent and modulus keep their original PA syntax.
"""

from functools import lru_cache

from v3.depth.panel import add, mul
from .horner import Pascal
from .induction import ONE

TWO = add(ONE, ONE)


@lru_cache(maxsize=2048)
def literal(n):
    if n < 1:
        raise ValueError("positive coefficients only")
    if n == 1:
        return ONE
    double = mul(TWO, literal(n // 2))
    return add(double, ONE) if n % 2 else double


class Binary(Pascal):
    literal = staticmethod(literal)

    @lru_cache(maxsize=4096)
    def plus(self, n, m):
        b = self.b
        if m == 1:
            if n == 1:
                return b.sym(self.unit(TWO))
            if n % 2 == 0:
                return b.refl(literal(n + 1))
            a = literal(n - 1)
            return b.chain(
                self.use("assoc", a=a, b=ONE, c=ONE),
                b.same("+", b.refl(a), b.sym(self.unit(TWO))),
                b.sym(self.use("spread", a=TWO, b=literal(n // 2), c=ONE)),
                b.same("*", b.refl(TWO), self.plus(n // 2, 1)),
            )
        if n == 1 or (m % 2 and not n % 2):
            return b.trans(
                self.use("plus", a=literal(n), b=literal(m)), self.plus(m, n)
            )
        if n % 2:
            a, c = literal(n - 1), literal(m)
            return b.chain(
                self.use("assoc", a=a, b=ONE, c=c),
                b.same("+", b.refl(a), self.use("plus", a=ONE, b=c)),
                b.sym(self.use("assoc", a=a, b=c, c=ONE)),
                b.same("+", self.plus(n - 1, m), b.refl(ONE)),
                self.plus(n - 1 + m, 1),
            )
        return b.trans(
            b.sym(self.use("spread", a=TWO, b=literal(n // 2), c=literal(m // 2))),
            b.same("*", b.refl(TWO), self.plus(n // 2, m // 2)),
        )

    @lru_cache(maxsize=1024)
    def times(self, n, m):
        b = self.b
        if m == 1:
            return self.unit(literal(n))
        if m % 2:
            return b.chain(
                self.use("spread", a=literal(n), b=literal(m - 1), c=ONE),
                b.same("+", self.times(n, m - 1), self.unit(literal(n))),
                self.plus(n * (m - 1), n),
            )
        return b.trans(
            self.use("swap", a=literal(n), b=TWO, c=literal(m // 2)),
            b.same("*", b.refl(TWO), self.times(n, m // 2)),
        )

    def numeral(self, p):
        b = self.b
        path = b.refl(ONE)
        for n in range(1, p):
            path = b.trans(b.same("+", b.refl(ONE), path), self.plus(1, n))
        return b.trans(b.sym(path), b.sum_ones(p))
