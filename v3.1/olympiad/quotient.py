"""Classify positive pairs subject to a quadratic quotient and remainder."""

import argparse
from itertools import combinations, product
from math import isqrt
from pathlib import Path
from time import perf_counter

from .book import ZERO, N, add, allof, conj, eq, exists, iff, lt, mul, replace, sq
from .bounds import equivalent, gap
from .maximum import absolute, square
from .modproof import alternative
from .nonnegative import nonnegative, prove
from .norm import classify, dispatch, listing
from .positive import contradiction
from .ring import TWO, numeral
from .theory import Theory, library


def relations(k, a, b, q, r):
    s = add(a, b)
    return (
        eq(add(sq(a), sq(b)), add(mul(q, s), r)),
        lt(r, s),
        eq(add(sq(q), r), numeral(k)),
    )


def fixed(book, k, log):
    """Try fixing q at the largest possible value supported by q² <= k.

    Failure of either attempted contradiction aborts this strategy.
    """
    root = isqrt(k)
    rest = k - root * root
    Q, R = map(numeral, (root, rest))

    def proof(b, a, v, q, r):
        t = Theory(b)
        h, u, f = map(b.hyp, relations(k, a, v, q, r))

        def reject(g):
            return t.open_gap(
                u,
                lambda z, w: t.open_gap(
                    g, lambda j, e: prove(t, [h, f, w, e], eq(q, Q), log=log)
                ),
            )

        hq = t.trichotomy(q, Q, lambda h: h, reject, reject)
        hr = t.r.cancel(
            r, R, sq(Q), b.same("+", b.sym(b.same("*", hq, hq)), b.refl(r)), f
        )
        return b.ded(b.and_intro(hq, hr), h.formula, u.formula, f.formula)

    book.add("fixed", "a b c d", proof)
    return root, rest


VARS = ("x0", "x1", "x2", "x3")
DV = set(combinations(VARS, 2))


def problem(k, a, v, q, r):
    g, w, f = relations(k, a, v, q, r)
    return conj(
        conj(lt(ZERO, a), lt(ZERO, v)), exists(q, exists(r, conj(g, conj(w, f))))
    )


def statement(k, solutions):
    a, v, q, r = map(N, VARS)
    return allof(a, allof(v, iff(problem(k, a, v, q, r), listing(a, v, solutions))))


def translate(book, root, rest, distances):
    if root % 2:
        raise ValueError("integer center required")
    h = root // 2
    n = 2 * h * h + rest
    H = numeral(h)
    solutions = sorted(
        {
            (h + i * du, h + j * dv)
            for i, j in distances
            for du, dv in product((1, -1), repeat=2)
            if min(h + i * du, h + j * dv) > 0
        }
    )
    if not solutions:
        raise ValueError("no positive pairs")

    def proof(b, x, y):
        t = Theory(b)
        m = b.hyp(conj(lt(ZERO, x), lt(ZERO, y)))
        g = b.hyp(
            eq(add(sq(x), sq(y)), add(mul(numeral(root), add(x, y)), numeral(rest)))
        )
        goal = listing(x, y, solutions)

        def complete(u, v, fx, fy):
            extra = add(mul(TWO, mul(x, H)), mul(TWO, mul(y, H)))
            norm = t.r.cancel(
                add(sq(u), sq(v)),
                numeral(n),
                extra,
                b.same("+", b.sym(fx), b.sym(fy)),
                b.same("+", g, b.refl(add(sq(H), sq(H)))),
            )
            choices = b.mp(norm, b.law("classifyNorm", u, v))

            def take(pair, values):
                def solve(i, known):
                    if i == 2:
                        item = tuple(value for value, _ in known)
                        return alternative(
                            b,
                            goal,
                            solutions.index(item),
                            len(solutions),
                            b.and_intro(*(p for _, p in known)),
                        )
                    coord = (x, y)[i]
                    delta = values[i]
                    D = numeral(delta)
                    f = (fx, fy)[i]
                    e = b.and_elim(pair, i)
                    change = b.same(
                        "+", b.refl(mul(TWO, mul(coord, H))), b.same("*", e, e)
                    )
                    exact = t.r.bridge(*square(coord, H, D).args, f, change)
                    result = b.mp(exact, b.law("absolute", coord, H, D))

                    def plus(hyp):
                        return solve(
                            i + 1,
                            known
                            + [(h + delta, t.r.bridge(coord, numeral(h + delta), hyp))],
                        )

                    def minus(hyp):
                        if delta > h:
                            return contradiction(t, [hyp], goal, degree=0)
                        e = t.r.cancel(coord, numeral(h - delta), D, b.sym(hyp))
                        if delta == h:
                            zero = t.change(b.and_elim(m, i), b.refl(ZERO), e)
                            return b.explosion(zero, b.law("irreflexive", ZERO), goal)
                        return solve(i + 1, known + [(h - delta, e)])

                    return b.split(result, plus, minus)

                return solve(0, [])

            return dispatch(b, choices, distances, take)

        hx = b.law("squaredGap", x, H, b.fresh())
        hy = b.law("squaredGap", y, H, b.fresh())
        result = b.eliminate(
            hx, lambda u, fx: b.eliminate(hy, lambda v, fy: complete(u, v, fx, fy))
        )
        return b.ded(result, m.formula, g.formula)

    book.add("translatedNorm", "a b", proof)
    return solutions


def finish(book, k, root, rest, solutions):
    goal = statement(k, solutions)
    Q, R = map(numeral, (root, rest))

    def proof(b, x, y, q, r):
        t = Theory(b)
        test = problem(k, x, y, q, r)
        answer = listing(x, y, solutions)
        h = b.hyp(test)
        # Keep only positivity in scope while opening the two witnesses.
        pos = b.hyp(test.args[0])

        def use(v):
            s = b.and_elim(v, 0)
            f = b.and_elim(v, 1)
            both = b.ap(
                b.law("fixed", x, y, q, r), s, b.and_elim(f, 0), b.and_elim(f, 1)
            )
            change = b.same(
                "+",
                b.same("*", b.and_elim(both, 0), b.refl(add(x, y))),
                b.and_elim(both, 1),
            )
            return b.ap(b.law("translatedNorm", x, y), pos, b.chain(s, change))

        necessity = b.eliminate(
            b.and_elim(h, 1), lambda q0, v: b.eliminate(v, lambda r0, f: use(f))
        )

        necessity = b.mp(b.and_elim(h, 0), b.deduct(pos.formula, necessity))

        def accept(z, values):
            changes = [b.and_elim(z, i) for i in range(2)]
            positive = b.and_intro(*(gap(t, ZERO, coord, changes) for coord in (x, y)))
            inner = replace(test.args[1].args[1], q, Q)
            g, w, final = relations(k, x, y, Q, R)
            facts = b.and_intro(
                equivalent(t, *g.args, changes),
                b.and_intro(gap(t, *w.args, changes), t.r.prove(*final.args)),
            )
            return b.and_intro(
                positive, t.witness(test.args[1], Q, t.witness(inner, R, facts))
            )

        sufficient = dispatch(b, b.hyp(answer), solutions, accept)
        return b.gen(
            b.iff_intro(b.deduct(test, necessity), b.deduct(answer, sufficient)), x, y
        )

    book.add("quotientPairs", VARS, proof, expected=goal, distinct=DV)
    return goal


def run(out, k, verbose=False):
    from .fit import record, sha

    if type(k) is not int or k < 1 or k > 10000:
        raise ValueError("positive small parameter required")
    start = perf_counter()
    out.mkdir(exist_ok=False, parents=True)
    log = []
    book = nonnegative(absolute(library(verbose)))
    root, rest = fixed(book, k, log)
    if root % 2:
        raise ValueError("current reduction needs an even quotient")
    c = 2 * (root // 2) ** 2 + rest
    distances = classify(book, c)
    solutions = translate(book, root, rest, distances)
    print(root, rest, c, distances, solutions, flush=True)
    goal = finish(book, k, root, rest, solutions)
    f = book.write(out / "proofs.mm")
    result = dict(
        goal=str(goal),
        parameter=k,
        quotient=root,
        remainder=rest,
        norm=c,
        distances=distances,
        solutions=solutions,
        certificates=log,
        sha256=sha(f),
        bytes=f.stat().st_size,
        generation_s=perf_counter() - start,
        nodes={k: v.nodes for k, v in book.entries.items()},
    )
    record(out / "generated.json", result)
    print(result["sha256"], result["bytes"], result["generation_s"], flush=True)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("k", type=int)
    p.add_argument("--verbose", action="store_true")
    run(**vars(p.parse_args()))
