"""Prove completeness of x^2+y^2=C on the entire natural orthant."""

from math import isqrt

from .book import eq, sq, add, conj, succ, mul
from .bounds import rewrite
from .positive import contradiction
from .ring import numeral
from .modproof import many, alternative
from .theory import Theory


def pairs(c):
    if type(c) is not int or c < 0:
        raise ValueError("nonnegative integer expected")
    ordered = []
    for i in range(isqrt(c // 2) + 1):
        j = isqrt(c - i * i)
        if i * i + j * j == c:
            ordered.append((i, j))
    return ordered


def listing(x, y, items):
    return many("or", [conj(eq(x, numeral(i)), eq(y, numeral(j))) for i, j in items])


def dispatch(b, h, items, fn):
    if len(items) == 1:
        return fn(h, items[0])
    return b.split(
        h, lambda p: fn(p, items[0]), lambda p: dispatch(b, p, items[1:], fn)
    )


def no_square(book):
    def proof(b, v, n, k, i, j):
        t = Theory(b)
        h = b.hyp(eq(sq(v), n))
        lo = b.hyp(eq(n, add(sq(k), succ(i))))
        hi = b.hyp(eq(sq(succ(k)), add(n, succ(j))))

        def smaller(w, e):
            g = b.chain(h, lo, b.same("+", b.same("*", e, e), b.refl(succ(i))))
            return contradiction(t, [g], eq(numeral(0), numeral(1)), degree=0)

        def above(w, e):
            # (k+1)^2 + excess = v^2 = n < (k+1)^2.
            excess = add(sq(w), add(mul(succ(k), w), mul(succ(k), w)))
            lhs = add(sq(succ(k)), excess)
            g = t.r.bridge(lhs, n, b.same("*", b.sym(e), b.sym(e)), h)
            large = b.chain(b.sym(b.same("+", hi, b.refl(excess))), g)
            return contradiction(t, [large], eq(numeral(0), numeral(1)), degree=0)

        return b.ded(t.compare(v, k, smaller, above), h.formula, lo.formula, hi.formula)

    book.add("noSquare", "a b c d e", proof)
    return book


def classify_square(t, h, n, goal, callback):
    b = t.b
    x = h.formula.args[0].args[0]
    k = isqrt(n)
    if k * k == n:
        g = t.r.bridge(sq(x), sq(numeral(k)), h)
        return callback(k, b.mp(g, b.law("squareUnique", x, numeral(k))))
    low, high = map(numeral, (n - k * k - 1, (k + 1) ** 2 - n - 1))
    v, w = numeral(k), numeral(n)
    bad = b.ap(
        b.law("noSquare", x, w, v, low, high),
        h,
        t.r.prove(w, add(sq(v), succ(low))),
        t.r.prove(sq(succ(v)), add(w, succ(high))),
    )
    return b.explosion(bad, b.law("nonzero", numeral(0)), goal)


def classify(book, c):
    bound = isqrt(c // 2)
    ordered = pairs(c)
    if not ordered or bound > 128:
        raise ValueError("need a representable constant in budget")
    total = numeral(c)

    def make(i):
        def proof(b, x, y, w, z):
            t = Theory(b)
            den = eq(add(sq(x), sq(y)), total)
            h = b.hyp(den)
            px = b.hyp(eq(x, add(numeral(i), w)))
            py = b.hyp(eq(y, add(x, z)))
            goal = listing(x, y, ordered)
            if i > bound:
                lhs = rewrite(t, den.args[0], [py, px])
                result = contradiction(t, [b.chain(b.sym(lhs), h)], goal, degree=0)
            else:

                def head(e):
                    same = t.r.bridge(
                        x, numeral(i), px, b.same("+", b.refl(numeral(i)), e)
                    )
                    value = c - i * i
                    exact = t.r.cancel(
                        sq(y),
                        numeral(value),
                        sq(numeral(i)),
                        b.same(
                            "+", b.same("*", b.sym(same), b.sym(same)), b.refl(sq(y))
                        ),
                        h,
                    )

                    def take(j, proof):
                        return alternative(
                            b,
                            goal,
                            ordered.index((i, j)),
                            len(ordered),
                            b.and_intro(same, proof),
                        )

                    return classify_square(t, exact, value, goal, take)

                def tail(v, e):
                    step = t.r.bridge(
                        x,
                        add(numeral(i + 1), v),
                        px,
                        b.same("+", b.refl(numeral(i)), e),
                    )
                    return b.ap(b.law(f"norm{i + 1}", x, y, v, z), h, step, py)

                result = t.cover(w, head, tail)
            return b.ded(result, den, px.formula, py.formula)

        return proof

    no_square(book)
    for i in range(bound + 1, -1, -1):
        book.add(f"norm{i}", "a b c d", make(i))
    full = sorted(set(ordered) | {(j, i) for i, j in ordered})

    def proof(b, x, y):
        t = Theory(b)
        h = b.hyp(eq(add(sq(x), sq(y)), total))
        goal = listing(x, y, full)

        def side(f, lower, u, w, e, reverse):
            result = b.ap(
                b.law("norm0", lower, u, lower, w),
                f,
                t.r.prove(lower, add(numeral(0), lower)),
                e,
            )

            def use(item, pair):
                if reverse:
                    pair = pair[::-1]
                    item = b.and_intro(b.and_elim(item, 1), b.and_elim(item, 0))
                return alternative(b, goal, full.index(pair), len(full), item)

            return dispatch(b, result, ordered, use)

        def flip(v, e):
            f = t.r.bridge(add(sq(y), sq(x)), total, h)
            return side(f, y, x, succ(v), e, True)

        result = t.compare(x, y, lambda v, e: side(h, x, y, v, e, False), flip)
        return b.deduct(h.formula, result)

    book.add("classifyNorm", "a b", proof)
    return full
