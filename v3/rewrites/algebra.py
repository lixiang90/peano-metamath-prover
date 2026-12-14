"""Nonnegative multivariate polynomials as an independent symbolic comparator.

Semantic recognition here is never counted as a PA proof. The bounded solvers
still have to emit the same local actions as all other methods.
"""

from collections import Counter
from functools import lru_cache
from math import isqrt

from .terms import ends, parts


@lru_cache(maxsize=131072)
def expanded(t):
    if len(t) == 1:
        return (t,)
    x, y = parts(t)
    a, b = expanded(x), expanded(y)
    if t[0] == "+":
        if len(a) + len(b) > 512:
            raise OverflowError("polynomial too large")
        return tuple(sorted(a + b))
    if len(a) * len(b) > 512:
        raise OverflowError("polynomial too large")
    return tuple(sorted("".join(sorted(i + j)) for i in a for j in b))


def product(a, b):
    result = Counter()
    for x, i in a.items():
        for y, j in b.items():
            result["".join(sorted(x + y))] += i * j
    return result


def lead(poly):
    m = max(poly, key=lambda t: (len(t), t))
    return m, poly[m]


def quotient(m, d):
    rest = Counter(m)
    rest.subtract(d)
    if any(x < 0 for x in rest.values()):
        raise ValueError("failed monomial division")
    return "".join(sorted(rest.elements()))


def subtract(rem, sub):
    rem.subtract(sub)
    if any(n < 0 for n in rem.values()):
        raise ValueError("negative coefficient")
    return +rem


def divide(poly, divisor):
    remain = poly.copy()
    d, c = lead(divisor)
    result = Counter()
    while remain:
        m, k = lead(remain)
        if k % c:
            raise ValueError("fractional coefficient")
        term = quotient(m, d)
        result[term] += k // c
        remain = subtract(remain, product(divisor, {term: k // c}))
    return result


def square_root(poly):
    """Take the leading term, then recover each lower term from twice the cross term."""
    m, k = lead(poly)
    t = m[::2]
    c = isqrt(k)
    if m[1::2] != t or c * c != k:
        raise ValueError("leading monomial is not a square")
    result = Counter({t: c})
    remain = subtract(poly.copy(), {m: k})
    while remain:
        n, v = lead(remain)
        if v % (2 * c):
            raise ValueError("fractional square-root coefficient")
        term = quotient(n, t)
        extra = Counter({term: v // (2 * c)})
        cross = product(result, extra)
        remain = subtract(remain, cross + cross + product(extra, extra))
        result.update(extra)
    return result


def witness(q):
    poly = Counter(expanded(q.start))
    if q.kind == "equal":
        if poly != Counter(expanded(q.target)):
            raise ValueError("different polynomials")
        return ()
    if q.kind == "even":
        if any(v % 2 for v in poly.values()):
            raise ValueError("odd coefficient")
        coeffs = Counter({m: v // 2 for m, v in poly.items()})
    elif q.kind == "square":
        coeffs = square_root(poly)
    else:
        coeffs = divide(poly, Counter(expanded(q.target)))
    if "" in coeffs or not coeffs:
        raise ValueError("constant witnesses are outside this language")
    return tuple(sorted(coeffs.elements()))


def combine(op, items):
    seq = list(items)
    if not seq:
        raise ValueError("empty expression")
    return "".join(op + item for item in seq[:-1]) + seq[-1]


def canonical(poly):
    return combine("+", (combine("*", m) for m in poly))


def factor(poly):
    """Greedily take repeated variable factors, without introducing a unit constant."""
    if len(poly) == 1:
        return combine("*", poly[0])
    occ = Counter(c for m in poly if len(m) > 1 for c in sorted(set(m)))
    if not occ or max(occ.values()) < 2:
        return canonical(poly)
    c = max(occ, key=occ.get)
    a = [m.replace(c, "", 1) for m in poly if c in m and len(m) > 1]
    b = [m for m in poly if c not in m or len(m) == 1]
    inner = "*" + c + factor(a)
    return "+" + inner + factor(b) if b else inner


def target(q):
    """A public-data-only form for the witness, possibly larger than the search limit."""
    poly = witness(q)
    if q.kind == "equal":
        return q.target
    options = [
        q.start[i:k]
        for i, k in enumerate(ends(q.start))
        if expanded(q.start[i:k]) == poly
    ]
    w = min(options, key=len) if options else factor(poly)
    if expanded(w) != poly:
        raise ValueError("witness rendering changed the polynomial")
    return (
        "*" + q.target + w
        if q.kind == "divides"
        else ("*" if q.kind == "square" else "+") + w + w
    )
