"""Compile a finite congruence obstruction into PA.

The search proposes one modulus. Every residue split is backed by a PA
induction, and each leaf proves that differently spaced multiples cannot
coincide. The compiler reconstructs the coverage rather than trusting
a list of failed assignments.
"""

from .book import N, ZERO, ONE, eq, exists, succ, add, mul
from .theory import Theory, rename
from .ring import numeral
from .residues import certificate, evaluate_poly


FALSE = eq(ZERO, ONE)


def multiple(m, u, r):
    return add(mul(m, u), r)


def modular(book):
    def different(b, x, y, r, j, k):
        """m = s+S(k), s = r+S(j). Thus 0 <= r < s < m."""
        t = Theory(b)
        s = add(r, succ(j))
        m = add(s, succ(k))
        lhs = multiple(m, x, r)
        rhs = multiple(m, y, s)
        h = b.hyp(eq(lhs, rhs))

        def le(w, p):
            # y=x+w would give lhs = lhs + (m*w + S j)
            right = b.same("+", b.same("*", b.refl(m), p), b.refl(s))
            v = add(mul(m, w), j)
            e = t.r.bridge(lhs, add(lhs, succ(v)), h, right)
            return b.explosion(e, b.law("noSelf", lhs, v), FALSE)

        def gt(w, p):
            # x=y+S w would give rhs = rhs + (m*w + k + r + 1)
            left = b.same("+", b.same("*", b.refl(m), p), b.refl(r))
            v = add(mul(m, w), add(k, r))
            e = t.r.bridge(rhs, add(rhs, succ(v)), b.sym(h), left)
            return b.explosion(e, b.law("noSelf", rhs, v), FALSE)

        return b.deduct(h.formula, t.compare(x, y, le, gt))

    book.add("different", "a b c d e", different)
    return book


def many(op, items):
    result = items[-1]
    for expr in reversed(items[:-1]):
        result = N(op, expr, result)
    return result


def alternative(b, goal, index, count, p):
    if count == 1:
        if goal != p.formula or index:
            raise ValueError("wrong final alternative")
        return p
    if index == 0:
        return b.or_intro(goal, 0, p)
    q = alternative(b, goal.args[1], index - 1, count - 1, p)
    return b.or_intro(goal, 1, q)


def partition(book, m):
    """Every natural number is m*x+i for some natural x and i<m."""
    if not 2 <= m <= 64:
        raise ValueError("invalid radix")
    name = f"residue{m}"
    if name in book.entries:
        return name
    M = numeral(m)

    def prove(b, a, v):
        t = Theory(b)

        def cases(z):
            return [exists(v, eq(z, multiple(M, v, numeral(i)))) for i in range(m)]

        def predicate(z):
            return many("or", cases(z))

        def close(z, i, u, *steps):
            target = cases(z)[i]
            p = t.r.bridge(z, multiple(M, u, numeral(i)), *steps)
            return alternative(b, predicate(z), i, m, t.witness(target, u, p))

        def base():
            return close(ZERO, 0, ZERO)

        def step(x, h):
            def follow(h, i):
                if i == m - 1:
                    return visit(h, i)
                return b.split(h, lambda p: visit(p, i), lambda q: follow(q, i + 1))

            def visit(p, i):
                def got(u, e):
                    return close(
                        succ(x),
                        (i + 1) % m,
                        u if i < m - 1 else succ(u),
                        b.congr("S", (e,)),
                    )

                return b.eliminate(rename(b, p), got)

            return follow(h, 0)

        return b.induction(a, predicate, base, step)

    book.add(name, "a x0", prove, distinct={("a", "x0")})
    return name


def factor(m):
    if type(m) is not int or not 2 <= m <= 64:
        raise ValueError("expected a small modulus")
    for k in range(2, m + 1):
        if m % k == 0:
            return k


def split_residues(t, m, value, fn, *, early=None):
    """Prove the same conclusion on every class. The recursion is little-endian.

    fn(r,u,p) receives p : value = m*u+r. early may discharge a class
    using a smaller modulus, but must return a proof of the same goal.
    """
    b = t.b

    def visit(res, basis, u, p):
        if basis == m:
            return fn(res, u, p)
        if early is not None and basis > 1:
            short = early(basis, res, u, p)
            if short is not None:
                return short
        prime = factor(m // basis)
        term = b.law(f"residue{prime}", u, b.fresh())

        def case(j, q):
            def next_branch(v, e):
                r = res + basis * j
                known = b.same(
                    "+", b.same("*", b.refl(numeral(basis)), e), b.refl(numeral(res))
                )
                proof = t.r.bridge(
                    value, multiple(numeral(basis * prime), v, numeral(r)), p, known
                )
                return visit(r, basis * prime, v, proof)

            return b.eliminate(q, next_branch)

        def tree(q, j):
            if j == prime - 1:
                return case(j, q)
            return b.split(q, lambda h: case(j, h), lambda h: tree(h, j + 1))

        return tree(term, 0)

    return visit(0, 1, value, t.r.prove(value, multiple(ONE, value, ZERO)))


def evaluate(poly, x):
    """An ordinary PA term, with the highest zero powers omitted."""
    terms = []
    p = ONE
    for i, c in enumerate(poly):
        c = int(c)
        if c:
            terms.append(numeral(c) if not i else (p if c == 1 else mul(numeral(c), p)))
        p = x if not i else mul(x, p)
    return many("+", list(reversed(terms))) if terms else ZERO


def quotient(poly, m, r):
    """Decompose P(m*t+r) = m*Q(t)+P(r)%m with nonnegative coefficients."""
    a = [0] * len(poly)
    from math import comb

    for k, c in enumerate(poly):
        for i in range(k + 1):
            a[i] += int(c) * comb(k, i) * m**i * r ** (k - i)
    assert all(c % m == 0 for c in a[1:])
    return [c // m for c in a], a[0] % m


def disagree(t, m, u, r, v, s, p):
    b = t.b
    if r > s:
        return disagree(t, m, v, s, u, r, b.sym(p))
    if not 0 <= r < s < m:
        raise ValueError("no residue obstruction")
    ref = b.law("different", u, v, numeral(r), numeral(s - r - 1), numeral(m - s - 1))
    lhs, rhs = ref.formula.args[0].args
    return b.mp(t.r.bridge(lhs, rhs, p), ref)


def prove_obstruction(book, system, m, name="joint_obstruction"):
    """Forbid any solution, without adding a bound on the variables."""
    if certificate(system, m) is None:
        raise ValueError("not a valid modular obstruction")
    n = m
    while n > 1:
        d = factor(n)
        partition(book, d)
        n //= d
    rows = system.tolist() if hasattr(system, "tolist") else system
    args = "abcdefghijklm"[: len(rows) + 1]
    if len(args) != len(rows) + 1:
        raise ValueError("too many rows")
    counts = {"central": 0, "leaves": 0, "used": {}}

    def prove(b, x, *ys):
        t = Theory(b)
        facts = [
            b.hyp(eq(evaluate(f, x), evaluate(g, y))) for y, (f, g) in zip(ys, rows)
        ]

        def fail(modulus, r, u, p):
            for i, (f, g) in enumerate(rows):
                q, fr = quotient(f, modulus, r)
                if any(evaluate_poly(g, s, modulus) == fr for s in range(modulus)):
                    continue
                counts["central"] += 1
                key = str(modulus)
                counts["used"][key] = counts["used"].get(key, 0) + 1
                left = b.term_subst(evaluate(f, x), x, p.formula.args[1], p)
                U = evaluate(q, u)
                e = t.r.bridge(
                    multiple(numeral(modulus), U, numeral(fr)),
                    facts[i].formula.args[1],
                    b.sym(left),
                    facts[i],
                )

                def reject(s, v, h):
                    quotient_g, gr = quotient(g, modulus, s)
                    V = evaluate(quotient_g, v)
                    right = b.term_subst(
                        evaluate(g, ys[i]), ys[i], h.formula.args[1], h
                    )
                    both = t.r.bridge(
                        e.formula.args[0],
                        multiple(numeral(modulus), V, numeral(gr)),
                        e,
                        right,
                    )
                    counts["leaves"] += 1
                    return disagree(t, modulus, U, fr, V, gr, both)

                return split_residues(t, modulus, ys[i], reject)
            if modulus == m:
                raise ValueError("uncovered residue")
            return None

        p = split_residues(t, m, x, lambda r, u, h: fail(m, r, u, h), early=fail)
        return b.ded(p, *(h.formula for h in facts))

    book.add(name, list(args), prove)
    return counts
