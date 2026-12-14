"""A PA normalizer assembled from checked neural rearrangements.

A tuple lists coefficients in ascending degree. Zero is (). H(a) drops
zero summands but retains a leading coefficient one, e.g. H(0,1)=x*1.
Every normalization returns both the tuple and evidence for t = H(tuple).
"""

from functools import lru_cache
from math import comb, gcd

from pa_prover_v21.kernel import eq
from v3.depth.panel import add, mul
from .binary import Binary, literal
from .induction import ZERO, ONE


def trim(coefficients):
    out = list(coefficients)
    while out and not out[-1]:
        out.pop()
    return tuple(out)


def plus(left, right):
    n = max(len(left), len(right))
    return tuple(
        (left[i] if i < len(left) else 0) + (right[i] if i < len(right) else 0)
        for i in range(n)
    )


def product(left, right):
    if not left or not right:
        return ()
    out = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, c in enumerate(right):
            out[i + j] += a * c
    return tuple(out)


def difference(poly):
    """Positive part of the shift P(X+1) - P(X)."""
    return trim(
        sum(poly[k] * comb(k, i) for k in range(i + 1, len(poly)))
        for i in range(len(poly) - 1)
    )


def divisor(poly):
    """GCD of the forward-difference column. Only a hint until proved."""
    d = 0
    while poly:
        d = gcd(d, poly[0])
        poly = difference(poly)
    return d


def coefficients(t, x):
    if t == ZERO:
        return ()
    if t == x:
        return (0, 1)
    if t.op == "S":
        return plus(coefficients(t.args[0], x), (1,))
    if t.op not in ("+", "*"):
        raise ValueError("positive univariate expressions only")
    a, b = (coefficients(s, x) for s in t.args)
    return plus(a, b) if t.op == "+" else product(a, b)


def horner(x, a):
    if not a:
        return ZERO
    if len(a) == 1:
        return literal(a[0])
    t = mul(x, horner(x, a[1:]))
    return add(t, literal(a[0])) if a[0] else t


class Normalizer(Binary):
    def __init__(self, b, x, lemmas):
        super().__init__(b, x, lemmas)
        # Use per-proof caches. A process may prove many independent statements.
        self.merge_pair = lru_cache(None)(self.merge_pair)
        self.multiply_pair = lru_cache(None)(self.multiply_pair)
        self.normalize = lru_cache(None)(self.normalize)
        self.h = lru_cache(None)(self.h)

    def h(self, a):
        return horner(self.x, a)

    def zero(self, op, t, left):
        b = self.b
        plus_op = op == "+"
        proof = b.sym(b.arithmetic("pa_ax3" if plus_op else "pa_ax5", {"x": t}))
        if not left:
            return proof
        return b.trans(self.use("plus" if plus_op else "times", a=ZERO, b=t), proof)

    def merge_pair(self, p, q):
        """H(p)+H(q) = H(p+q)."""
        b, x = self.b, self.x
        if not p or not q:
            return self.zero("+", self.h(p or q), not p)
        if len(p) == len(q) == 1:
            return self.plus(p[0], q[0])
        if len(p) == 1:
            return b.trans(
                self.use("plus", a=self.h(p), b=self.h(q)), self.merge_pair(q, p)
            )
        s, t = self.h(p[1:]), self.h(q[1:])
        if len(q) == 1:
            if not p[0]:
                return b.refl(self.h(plus(p, q)))
            first = self.use(
                "assoc", a=mul(x, s), b=self.literal(p[0]), c=self.literal(q[0])
            )
            return b.trans(first, b.same("+", b.refl(mul(x, s)), self.plus(p[0], q[0])))
        tail = b.same("*", b.refl(x), self.merge_pair(p[1:], q[1:]))
        if p[0] and q[0]:
            first = self.use(
                "merge", a=x, b=s, c=self.literal(p[0]), d=t, e=self.literal(q[0])
            )
            return b.trans(first, b.same("+", tail, self.plus(p[0], q[0])))
        if p[0]:
            first = self.use("edge", a=x, b=s, c=self.literal(p[0]), d=t)
            return b.trans(first, b.same("+", tail, b.refl(self.literal(p[0]))))
        if q[0]:
            first = self.use("top", a=x, b=s, c=t, d=self.literal(q[0]))
            return b.trans(first, b.same("+", tail, b.refl(self.literal(q[0]))))
        return b.trans(b.sym(self.use("spread", a=x, b=s, c=t)), tail)

    def multiply_pair(self, p, q):
        """H(p)*H(q) = H(p*q). Recurse on one nested factor at a time."""
        b, x = self.b, self.x
        if not p or not q:
            return self.zero("*", self.h(p or q), not p)
        if len(p) == len(q) == 1:
            return self.times(p[0], q[0])
        if len(p) == 1:
            a, k, t = self.literal(p[0]), q[0], self.h(q[1:])
            tail = b.same("*", b.refl(x), self.multiply_pair(p, q[1:]))
            if k:
                first = self.use("scale", a=a, b=x, c=t, d=self.literal(k))
                return b.trans(first, b.same("+", tail, self.times(p[0], k)))
            return b.trans(self.use("swap", a=a, b=x, c=t), tail)
        s, d = self.h(p[1:]), self.h(q)
        tail = b.same("*", b.refl(x), self.multiply_pair(p[1:], q))
        if not p[0]:
            return b.trans(self.use("mul_assoc", a=x, b=s, c=d), tail)
        first = self.use("mul_step", a=x, b=s, c=self.literal(p[0]), d=d)
        h0 = (p[0],)
        step = b.same("+", tail, self.multiply_pair(h0, q))
        return b.chain(
            first, step, self.merge_pair((0, *product(p[1:], q)), product(h0, q))
        )

    def normalize(self, t):
        b = self.b
        if t == ZERO:
            return (), b.refl(t)
        if t == ONE:
            return (1,), b.refl(t)
        if t == self.x:
            return (0, 1), b.sym(self.unit(t))
        if t.op == "S":
            a, p = self.normalize(t.args[0])
            result = plus(a, (1,))
            proof = b.chain(
                b.successor(t.args[0]),
                b.same("+", p, b.refl(ONE)),
                self.merge_pair(a, (1,)),
            )
        elif t.op in ("+", "*"):
            (a, p), (d, q) = map(self.normalize, t.args)
            result = plus(a, d) if t.op == "+" else product(a, d)
            combine = self.merge_pair if t.op == "+" else self.multiply_pair
            proof = b.trans(b.same(t.op, p, q), combine(a, d))
        else:
            raise ValueError("unexpected free symbol")
        if proof.formula != eq(t, self.h(result)):
            raise ValueError("normalizer returned the wrong PA equality")
        return result, proof

    def prove_equal(self, s, t):
        a, p = self.normalize(s)
        d, q = self.normalize(t)
        if a != d:
            raise ValueError("unequal polynomials")
        return self.b.trans(p, self.b.sym(q))
