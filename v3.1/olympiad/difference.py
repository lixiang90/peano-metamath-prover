"""Lift a square divisibility problem to a second Vieta descent.

Used for the public 2007 P5. The original input has no quotient,
transformed equation or second root. The reduction to the difference
is selected by a polynomial search and is certified below. The induction over ordered
pairs is shared with the quotient-square exercise.
"""

from itertools import combinations
from pathlib import Path
import argparse
from time import perf_counter

from .book import (
    N,
    ZERO,
    eq,
    imp,
    conj,
    allof,
    exists,
    lt,
    div,
    mul,
    add,
    sq,
    succ,
    nat,
)
from .theory import Theory, library
from .descent import pair_induction, transport
from .ring import numeral, TWO
from .modproof import FALSE
from .positive import contradiction


VARS = ("x0", "x1", "x2", "x3")
DV = set(combinations(VARS, 2))


def statement(m=4):
    a, b, u, v = map(N, VARS)
    positive = conj(lt(ZERO, a), lt(ZERO, b))
    divisor = eq(succ(u), mul(nat(m), mul(a, b)))
    base = eq(succ(v), mul(nat(m), sq(a)))
    hypothesis = exists(u, exists(v, conj(divisor, conj(base, div(u, sq(v))))))
    return allof(a, allof(b, imp(positive, imp(hypothesis, eq(a, b)))))


def equation(x, y, k, m=4):
    return eq(add(add(sq(x), sq(y)), k), mul(add(mul(numeral(m), k), TWO), mul(x, y)))


def read_symmetry(m=4):
    from .discover import read_relation

    x, y, k, r = map(N, "xykr")
    return read_relation(equation(x, y, k, m), [x, y, k, r])


def discover(m=4):
    from .lifts import seek

    h = statement(m).args[1].args[1].args[1].args[0]
    axes = tuple(map(N, VARS))
    lift, rows, attempts = seek(h, axes)
    if rows != read_symmetry(m):
        raise ValueError("no compatible descent compiler")
    return lift, rows, attempts


def jumps(book, center, log, m=4):
    def root(b, x, y, k, v):
        t = Theory(b)
        trial = center(y, k, ZERO)
        target = exists(v, eq(add(x, v), trial))
        h = b.hyp(equation(x, y, k, m))

        def inside(w, p):
            return t.witness(target, w, b.sym(p))

        def outside(w, p):
            return contradiction(t, [transport(t, h, p)], target, log=log)

        return b.deduct(h.formula, t.compare(x, trial, inside, outside))

    book.add("newRoot", "a b c x0", root, distinct={(v, "x0") for v in "abc"})

    def transfer(b, x, y, k, c):
        t = Theory(b)
        h = b.hyp(equation(x, y, k, m))
        p = b.hyp(eq(add(x, c), center(y, k, ZERO)))
        product = t.r.cancel(
            mul(x, c), add(sq(y), k), sq(x), b.same("*", b.refl(x), p), b.sym(h)
        )
        step = t.r.bridge(
            *equation(y, c, k, m).args,
            b.same("+", b.sym(product), b.refl(sq(c))),
            b.same("*", b.refl(c), p),
        )
        return b.ded(b.and_intro(product, step), h.formula, p.formula)

    book.add("newPair", "a b c d", transfer)

    def smaller(b, i, u, j, c):
        t = Theory(b)
        k = succ(j)
        y = succ(i)
        x = add(y, u)
        h = b.hyp(equation(x, y, k, m))
        product = b.hyp(eq(mul(x, c), add(sq(y), k)))

        def ge(w, p):
            # Find multipliers giving a strictly positive polynomial difference.
            return contradiction(t, [h, transport(t, product, p)], lt(c, y), log=log)

        def below(w, p):
            return t.gap(c, y, w, p)

        return b.ded(t.compare(y, c, ge, below), h.formula, product.formula)

    book.add("decrease", "a b c d", smaller)

    def impossible(b, j, u, k):
        t = Theory(b)

        def descend(x, y, i, d, given, again):
            other = b.mp(given, b.law("newRoot", x, y, succ(k), b.fresh()))

            def with_root(c, p):
                pair = b.ap(b.law("newPair", x, y, succ(k), c), given, p)
                product = b.and_elim(pair, 0)

                def done(e):
                    return contradiction(t, [transport(t, product, e)], FALSE, log=log)

                def positive(z, e):
                    less = b.ap(b.law("decrease", i, d, k, c), given, product)
                    return again(c, z, e, less, b.and_elim(pair, 1))

                return t.cover(c, done, positive)

            return b.eliminate(other, with_root)

        return pair_induction(
            t, j, u, lambda x, y: equation(x, y, succ(k), m), FALSE, descend
        )

    book.add("noPositiveJump", "a b c", impossible)
    return book


def after_subst(t, left, right, change):
    """Equality by normalization after one certified substitution."""
    b = t.b
    p, q = [b.term_subst(c, *change.formula.args, change) for c in (left, right)]
    return t.r.bridge(left, right, p, b.sym(q))


def reductions(book, log, lift, m=4):
    def norm(b, a, c, u, v):
        # Rebuild A*V + A = B*U + B using the two proposed multipliers.
        A, B, _, _ = lift.instantiate(VARS[:2], (a, c))
        t = Theory(b)
        p = b.hyp(eq(succ(u), mul(nat(m), mul(a, c))))
        q = b.hyp(eq(succ(v), mul(nat(m), sq(a))))
        e = t.r.bridge(
            add(mul(A, v), A),
            add(mul(B, u), B),
            b.same("*", b.refl(A), q),
            b.sym(b.same("*", b.refl(B), p)),
        )
        return b.ded(e, p.formula, q.formula)

    book.add("offset", "a b c d", norm)

    def diff_sq(b, u, c, d, w):
        # Both offsets are multiples in the required degree.
        f = b.hyp(div(u, sq(c)))
        g = b.hyp(div(u, d))
        p = b.hyp(eq(add(sq(c), sq(d)), add(mul(mul(TWO, c), d), sq(w))))
        h = b.mp(g, b.law("multiple", u, d, d))
        both = b.ap(b.law("divSum", u, sq(c), sq(d)), f, h)
        dd = b.ap(b.law("divChange", u, *p.formula.args), both, p)
        twice = b.mp(g, b.law("multiple", u, d, mul(TWO, c)))
        proof = b.ap(b.law("divDiff", u, twice.formula.args[1], sq(w)), twice, dd)
        return b.ded(proof, f.formula, g.formula, p.formula)

    book.add("diffSquare", "a b c d", diff_sq)

    def gap_case(b, x, y, w, u):
        t = Theory(b)
        pos = b.hyp(lt(ZERO, y))
        separated = b.hyp(eq(x, add(y, w)))
        modulus = b.hyp(eq(succ(u), mul(nat(m), mul(x, y))))
        fact = b.hyp(div(u, sq(w)))

        def use(k, e):
            def zero(h):
                trivial = t.r.bridge(sq(w), ZERO, e, b.same("*", b.refl(u), h))

                def yes(p):
                    return t.r.bridge(x, y, separated, b.same("+", b.refl(y), p))

                def no(z, p):
                    return contradiction(
                        t, [transport(t, trivial, p)], eq(x, y), log=log
                    )

                return t.cover(w, yes, no)

            def positive(j, h):
                lhs, rhs = equation(x, y, k, m).args
                twice = mul(TWO, mul(x, y))
                match = after_subst(t, add(sq(x), sq(y)), add(twice, sq(w)), separated)
                relation = t.r.bridge(
                    lhs,
                    rhs,
                    b.same("+", match, b.refl(k)),
                    b.same("+", b.refl(twice), b.same("+", e, b.refl(k))),
                    b.same("+", b.refl(twice), b.same("*", modulus, b.refl(k))),
                )

                def prec(i, g):
                    exact = t.r.bridge(y, succ(i), g)
                    moved = transport(t, relation, separated, exact, h)
                    bad = b.mp(moved, b.law("noPositiveJump", i, w, j))
                    return b.explosion(bad, b.law("nonzero", ZERO), eq(x, y))

                return t.open_gap(pos, prec)

            return t.cover(k, zero, positive)

        answer = t.unpack(fact, use)
        return b.ded(
            answer, pos.formula, separated.formula, modulus.formula, fact.formula
        )

    book.add("gapCase", "a b c d", gap_case)
    return book


def prove_problem(book, lift, m=4):
    claim = statement(m)

    def prove(b, a, c, u, v):
        t = Theory(b)
        given, body = claim.args[1].args[1].args
        h = b.hyp(given)
        p = b.hyp(body.args[0])

        def both(v, conditions):
            modulus = b.and_elim(conditions, 0)
            tail = b.and_elim(conditions, 1)
            base = b.and_elim(tail, 0)
            divides = b.and_elim(tail, 1)
            A, B, plus, minus = lift.instantiate(VARS[:2], (a, c))
            if (plus, minus) != (a, c):
                raise ValueError("cannot certify this remainder with gap descent")
            L, R = mul(A, v), mul(B, u)
            offset = b.ap(b.law("offset", a, c, u, v), modulus, base)
            vsquare = b.mp(divides, b.law("multiple", u, sq(v), sq(A)))
            scale = t.r.prove(vsquare.formula.args[1], sq(L))
            first = b.ap(b.law("divChange", u, *scale.formula.args), vsquare, scale)
            second = t.pack(u, R, B, b.law("mc", B, u))

            def reduce(w, e, flip):
                if not flip:
                    shifted = t.r.cancel(
                        L, add(R, w), minus, offset, b.same("+", b.refl(R), e)
                    )
                else:
                    shifted = t.r.cancel(
                        R, add(L, w), plus, b.sym(offset), b.same("+", b.refl(L), e)
                    )
                diffs = after_subst(
                    t, add(sq(L), sq(R)), add(mul(mul(TWO, L), R), sq(w)), shifted
                )
                result = b.ap(b.law("diffSquare", u, L, R, w), first, second, diffs)
                if not flip:
                    return b.ap(
                        b.law("gapCase", a, c, w, u),
                        b.and_elim(h, 1),
                        e,
                        modulus,
                        result,
                    )
                switched = t.r.bridge(succ(u), mul(nat(m), mul(c, a)), modulus)
                return b.sym(
                    b.ap(
                        b.law("gapCase", c, a, w, u),
                        b.and_elim(h, 0),
                        e,
                        switched,
                        result,
                    )
                )

            return t.compare(
                c,
                a,
                lambda w, e: reduce(w, e, False),
                lambda w, e: reduce(succ(w), e, True),
            )

        answer = b.eliminate(p, lambda u, k: b.eliminate(k, both))
        return b.gen(b.ded(answer, given, p.formula), a, c)

    book.add("divisor_square", VARS, prove, expected=claim, distinct=DV)
    return claim


def run(out, checkpoint=None, verbose=False, m=4):
    from .fit import record, sha
    from .discover import propose, render, search

    out.mkdir(parents=True, exist_ok=False)
    if type(m) is not int or not 2 <= m <= 5:
        raise ValueError("coefficient must be in 2..5")
    lift, rows, attempts = discover(m)
    record(out / "lifts.json", attempts)
    if checkpoint:
        report = propose(rows, checkpoint, 64)
        center = report["methods"]["model"]["center"]
    else:
        report = search(rows, "exact")
        center = report["center"]
    record(out / "search.json", report)
    if not center:
        raise ValueError("no valid reflection")
    start = perf_counter()
    aux = []
    book = jumps(library(verbose), lambda y, q, r: render(center, y, q, r), aux, m)
    reductions(book, aux, lift, m)
    goal = prove_problem(book, lift, m)
    file = book.write(out / "proofs.mm")
    result = dict(
        goal=str(goal),
        solver="network" if checkpoint else "exact",
        auxiliary=aux,
        sha256=sha(file),
        bytes=file.stat().st_size,
        generation_s=perf_counter() - start,
        nodes={k: v.nodes for k, v in book.entries.items()},
    )
    record(out / "generated.json", result)
    print("done", result["sha256"], result["bytes"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--checkpoint", type=Path)
    p.add_argument("--verbose", action="store_true")
    p.add_argument("--coefficient", type=int, default=4)
    a = p.parse_args()
    run(a.out, a.checkpoint, a.verbose, a.coefficient)
