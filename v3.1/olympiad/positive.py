"""Search for polynomial combinations whose coefficients give a contradiction.

From valid equalities, multiply both sides by the same monomial and add.
If the resulting equality normalizes to P=P+S(Q), rebuild Q as a natural
term and use the PA theorem noSelf. No numerical solver can introduce facts.
"""

from collections import defaultdict
from itertools import combinations_with_replacement

from .book import N, ZERO, ONE, add, mul, succ
from .ring import numeral


def polynomial(t):
    if t == ZERO:
        return {}
    if not t.args:
        return {(t.op,): 1}
    if t.op == "S":
        a = polynomial(t.args[0])
        a[()] = a.get((), 0) + 1
        return a
    if t.op not in {"+", "*"}:
        raise ValueError("not a polynomial")
    x, y = map(polynomial, t.args)
    if t.op == "+":
        for k, v in y.items():
            x[k] = x.get(k, 0) + v
        return x
    result = defaultdict(int)
    for k, v in x.items():
        for j, w in y.items():
            result[tuple(sorted(k + j))] += v * w
    return dict(result)


def delta(e):
    if e.op != "=":
        raise ValueError("equality expected")
    a, c = map(polynomial, e.args)
    return difference(c, a)


def difference(x, y):
    return {
        k: x.get(k, 0) - y.get(k, 0)
        for k in sorted(x.keys() | y.keys())
        if x.get(k, 0) != y.get(k, 0)
    }


def product_term(term):
    if not term:
        return ONE
    out = N(term[0])
    for v in term[1:]:
        out = mul(out, N(v))
    return out


def natural(values):
    exprs = []
    for word, n in sorted(values.items()):
        if type(n) is not int or n < 0:
            raise ValueError("negative polynomial coefficient")
        if not n:
            continue
        if not word:
            expr = numeral(n)
        elif n == 1:
            expr = product_term(word)
        else:
            expr = mul(numeral(n), product_term(word))
        exprs.append(expr)
    if not exprs:
        return ZERO
    out = exprs[0]
    for term in exprs[1:]:
        out = add(out, term)
    return out


def sign(p):
    return p.get((), 0) > 0 and min(p.values()) >= 0


def terms(polys, degree):
    variables = sorted({k for p in polys for word in p for k in word})
    for n in range(degree + 1):
        yield from combinations_with_replacement(variables, n)


def shifted(p, t):
    return {tuple(sorted(k + t)): n for k, n in p.items()}


def simple(polys, degree=1, scale=1):
    """A constant offset has to come from at least one unmultiplied row."""
    starts = []
    for i, row in enumerate(polys):
        c = row.get((), 0)
        if not c:
            continue
        w = 1 if c > 0 else -1
        p = {k: n * w for k, n in row.items()}
        if sign(p):
            return [(i, (), w)]
        starts.append((i, w, p))
    for term in terms(polys, degree):
        for j, body in enumerate(polys):
            q = shifted(body, term)
            for i, w, p in starts:
                if not term and i == j:
                    continue
                for magnitude in range(1, scale + 1):
                    for r in (magnitude, -magnitude):
                        if p.get((), 0) + r * q.get((), 0) > 0 and all(
                            p.get(k, 0) + r * q.get(k, 0) >= 0
                            for k in p.keys() | q.keys()
                        ):
                            return [(i, (), w), (j, term, r)]
    return None


def witness(t, eqs, weights):
    """Check one sparse list of (premise index, monomial, signed coefficient)."""
    b = t.b
    h = None
    for i, term, k in weights:
        if (
            type(i) is not int
            or not 0 <= i < len(eqs)
            or type(k) is not int
            or not 0 < abs(k) <= 100000
        ):
            raise ValueError("invalid linear combination")
        row = eqs[i] if k > 0 else b.sym(eqs[i])
        if row.formula.op != "=":
            raise ValueError("wrong premise")
        if term or abs(k) != 1:
            row = b.same("*", b.refl(natural({tuple(term): abs(k)})), row)
        h = row if h is None else b.same("+", h, row)
    if h is None:
        raise ValueError("empty combination")
    p = delta(h.formula)
    if not sign(p):
        raise ValueError("no positive offset")
    p[()] -= 1
    z = natural(p)
    a = h.formula.args[0]
    e = t.r.bridge(a, add(a, succ(z)), h)
    return e, b.law("noSelf", a, z)


def contradiction(t, eqs, target, *, degree=1, scale=1, weights=None, log=None):
    polys = [delta(e.formula) for e in eqs]
    if weights is None:
        weights = simple(polys, degree, scale)
    if not weights:
        raise ValueError(f"no positive certificate for {polys}")
    if log is not None:
        log.append(dict(rows=tuple(str(p.formula) for p in eqs), weights=weights))
    positive, negative = witness(t, eqs, weights)
    return t.b.explosion(positive, negative, target)
