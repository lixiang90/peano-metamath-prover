"""A natural-number Vieta descent with independently certified side conditions.

Core lemma, stronger than the public exercise:
  x,y > 0, x^2+y^2 = q*x*y+r, r+h=q+1  ==>  square(r).
The choice of a second point is supplied as a polynomial. Nothing in the
kernel permits negative subtraction, induction on unproved decreases, or
substituting fresh symbols for natural witnesses.
"""

from .book import (
    N,
    ONE,
    ZERO,
    eq,
    imp,
    lt,
    conj,
    allof,
    exists,
    div,
    mul,
    add,
    sq,
    succ,
)
from .theory import Theory


def relation(x, y, q, r):
    return eq(add(sq(x), sq(y)), add(mul(q, mul(x, y)), r))


def square(n):
    return N("square", n)


def square_def(b, n):
    return b.ax("df-square", dict(a=n, x0=b.fresh()))


def is_square(t, n, v, p):
    de = square_def(t.b, n)
    return t.b.at(de, 1, t.witness(de.formula.args[1], v, p))


def transport(t, proof, *equalities):
    """Replace a term by an equal term inside an atomic relation."""
    for p in equalities:
        a, c = p.formula.args
        proof = t.change(
            proof, *(t.b.term_subst(expr, a, c, p) for expr in proof.formula.args)
        )
    return proof


def successor_gap(t, p, fn):
    """Turn a < S n into n=a+w, with w fresh."""
    b = t.b
    a, s = p.formula.args
    if s.op != "S":
        raise ValueError("expected successor")
    n = s.args[0]

    def open_(w, h):
        e = b.chain(h, b.sym(b.law("aS", a, w)))
        return fn(w, b.mp(e, b.law("inject", n, add(a, w))))

    return t.open_gap(p, open_)


def core(book, center):
    def existence(b, x, i, q, r, h, v):
        t = Theory(b)
        y = succ(i)
        m = center(y, q, r)
        given = b.hyp(relation(x, y, q, r))
        bound = b.hyp(eq(add(r, h), succ(q)))
        target = exists(v, eq(add(x, v), m))

        def inside(c, p):
            return t.witness(target, c, b.sym(p))

        def outside(w, p):
            # If x=m+S w, cancellation gives r=x*(S w)+y^2.
            prod = mul(q, mul(x, y))
            fact = t.r.cancel(
                r,
                add(mul(x, succ(w)), sq(y)),
                prod,
                b.sym(given),
                b.same("+", b.same("*", b.refl(x), p), b.refl(sq(y))),
            )
            v = add(add(mul(q, i), w), add(mul(x, w), add(add(add(i, i), sq(i)), h)))
            expand = b.same(
                "+", b.same("+", p, b.refl(mul(x, w))), b.refl(add(sq(y), h))
            )
            bad = t.r.bridge(
                succ(q),
                add(succ(q), succ(v)),
                b.sym(bound),
                b.same("+", fact, b.refl(h)),
                expand,
            )
            return b.explosion(bad, b.law("noSelf", succ(q), v), target)

        result = t.compare(x, m, inside, outside)
        return b.ded(result, given.formula, bound.formula)

    book.add(
        "otherRoot", "a b c d e x0", existence, distinct={(k, "x0") for k in "abcde"}
    )

    def transfer(b, x, y, q, r, c):
        t = Theory(b)
        given = b.hyp(relation(x, y, q, r))
        hint = b.hyp(eq(add(x, c), center(y, q, r)))
        product = t.r.cancel(
            add(mul(x, c), r),
            sq(y),
            sq(x),
            b.same("+", b.same("*", b.refl(x), hint), b.refl(r)),
            b.sym(given),
        )
        move = t.r.bridge(
            *relation(y, c, q, r).args,
            b.same("+", b.sym(product), b.refl(sq(c))),
            b.same("+", b.same("*", b.refl(c), hint), b.refl(r)),
        )
        return b.ded(b.and_intro(product, move), given.formula, hint.formula)

    book.add("transfer", "a b c d e", transfer)

    def smaller(b, y, u, r, c):
        t = Theory(b)
        original = b.hyp(eq(add(mul(add(y, u), c), succ(r)), sq(y)))

        def at_least(w, h):
            gap = add(add(mul(y, w), mul(y, u)), add(mul(u, w), r))
            bad = t.r.bridge(
                sq(y),
                add(sq(y), succ(gap)),
                b.sym(original),
                b.same("+", b.same("*", b.refl(add(y, u)), h), b.refl(succ(r))),
            )
            return b.explosion(bad, b.law("noSelf", sq(y), gap), lt(c, y))

        def below(w, h):
            return t.gap(c, y, w, h)

        return b.deduct(original.formula, t.compare(y, c, at_least, below))

    book.add("smaller", "a b c d", smaller)
    return book


def pair_induction(t, j, diff, rel_fn, target, reduce_step):
    """Bounded induction on the smaller coordinate of an ordered positive pair.

    reduce_step may close a branch or call again with c=S z<y and the
    transported relation at (y,c). The proof of descent cannot be omitted.
    """
    b = t.b
    i0, u0 = b.fresh(), b.fresh()
    truth = b.refl(ZERO)

    def pred(n):
        y = succ(i0)
        test = imp(lt(i0, n), imp(rel_fn(add(y, u0), y), target))
        return imp(truth.formula, allof(i0, allof(u0, test)))

    def start():
        less = b.hyp(lt(i0, ZERO))

        def bad(w, p):
            z = b.chain(p, b.sym(b.law("aS", i0, w)))
            return b.explosion(z, b.law("nonzero", add(i0, w)), target)

        solve = t.open_gap(less, bad)
        rel = rel_fn(add(succ(i0), u0), succ(i0))
        return b.lift(b.gen(b.ded(solve, less.formula, rel), i0, u0), truth.formula)

    def step(n, ih):
        i, u = b.fresh(), b.fresh()
        y = succ(i)
        x = add(y, u)
        upper = b.hyp(lt(i, succ(n)))
        given = b.hyp(rel_fn(x, y))

        def again(c, z, p, smaller, shifted):
            def reduce_y(w, eqy):
                # y = c + S w, i = c+w. Substitute in the new pair.
                y_eq = b.chain(b.congr("S", (eqy,)), b.law("aS", c, w))
                next_eq = transport(t, shifted, y_eq, p)

                def reduce_n(v, eqn):
                    dec = t.gap(
                        z,
                        n,
                        add(w, v),
                        eqn,
                        b.same("+", eqy, b.refl(v)),
                        b.same("+", b.same("+", p, b.refl(w)), b.refl(v)),
                    )
                    smaller_case = b.via(b.mp(truth, ih), z, succ(w))
                    return b.ap(smaller_case, dec, next_eq)

                return successor_gap(t, upper, reduce_n)

            return successor_gap(t, smaller, reduce_y)

        result = reduce_step(x, y, i, u, given, again)
        result = b.ded(result, upper.formula, given.formula)
        # The IH contains the original *bound* variable names. Introduce
        # fresh eigenvariables first and use a proved alpha-equivalence.
        for actual, formal in ((u, u0), (i, i0)):
            general = b.gen(result, actual)
            result = b.at(b.rename_forall(general.formula, formal), 0, general)
        return b.lift(result, truth.formula)

    complete = b.induction(succ(j), pred, start, step)
    at_pair = b.via(b.mp(truth, complete), j, diff)
    always = t.gap(j, succ(j), ZERO)
    return b.mp(always, at_pair)


def bounded(book):
    """Induct on a bound on the smaller coordinate; quantify both gaps."""

    def proof(b, q, k, h, j, diff):
        t = Theory(b)
        r = succ(k)
        bound = b.hyp(eq(add(r, h), succ(q)))

        def step_for_square(x, y, i, u, given, again):
            pair = b.ap(b.law("otherRoot", x, i, q, r, h, b.fresh()), given, bound)

            def second(c, eqn):
                pair = b.ap(b.law("transfer", x, y, q, r, c), given, eqn)
                product = b.and_elim(pair, 0)
                shifted = b.and_elim(pair, 1)

                def done(p):
                    e = t.r.bridge(
                        r,
                        sq(y),
                        b.sym(b.same("+", b.same("*", b.refl(x), p), b.refl(r))),
                        product,
                    )
                    return is_square(t, r, y, e)

                def descend(z, p):
                    smaller = b.mp(product, b.law("smaller", y, u, k, c))

                    return again(c, z, p, smaller, shifted)

                return t.cover(c, done, descend)

            return b.eliminate(pair, second)

        result = pair_induction(
            t, j, diff, lambda x, y: relation(x, y, q, r), square(r), step_for_square
        )
        return b.deduct(bound.formula, result)

    book.add("bounded", "a b c d e", proof)
    return book


def general(book):
    def result(b, x, y, q, r, h):
        t = Theory(b)
        px = b.hyp(lt(ZERO, x))
        py = b.hyp(lt(ZERO, y))
        given = b.hyp(relation(x, y, q, r))
        bound = b.hyp(eq(add(r, h), succ(q)))

        def zero(p):
            return is_square(t, r, ZERO, b.chain(p, b.law("m0", ZERO)))

        def positive(k, p):
            new_bound = transport(t, bound, p)
            rel = transport(t, given, p)

            def ordered(small, at_least, w, pos, known):
                def smaller(i, e):
                    se = t.r.bridge(small, succ(i), e)
                    moved = transport(t, known, at_least, se)
                    return b.ap(b.law("bounded", q, k, h, i, w), new_bound, moved)

                return t.open_gap(pos, smaller)

            def xy(w, e):
                return ordered(y, e, w, py, rel)

            def yx(w, e):
                swapped = t.r.bridge(*relation(y, x, q, succ(k)).args, rel)
                return ordered(x, e, succ(w), px, swapped)

            solved = t.compare(y, x, xy, yx)
            hidden = b.at(square_def(b, succ(k)), 0, solved)
            return b.eliminate(
                hidden, lambda z, proof: is_square(t, r, z, b.chain(p, proof))
            )

        proof = t.cover(r, zero, positive)
        return b.ded(proof, px.formula, py.formula, given.formula, bound.formula)

    book.add("descent", "a b c d e", result)
    return book


VARS = ("x0", "x1", "x2")
DV = {("x0", "x1"), ("x0", "x2"), ("x1", "x2")}


def statement():
    a, c, k = map(N, VARS)
    s = add(sq(a), sq(c))
    m = add(mul(a, c), ONE)
    given = conj(lt(ZERO, a), lt(ZERO, c))
    return allof(
        a, allof(c, imp(given, imp(div(m, s), exists(k, eq(s, mul(m, sq(k)))))))
    )


def public_claim(book):
    wanted = statement()

    def prove(b, a, c, k):
        t = Theory(b)
        pos, body = wanted.args[1].args[1].args
        divides, goal = body.args
        m, s = divides.args
        h = b.hyp(pos)
        fact = b.hyp(divides)

        def quotient(q, eqn):
            eqr = t.r.bridge(*relation(a, c, q, q).args, eqn)
            bound = b.sym(b.law("toS", q))
            known = b.ap(
                b.law("descent", a, c, q, q, ONE),
                b.and_elim(h, 0),
                b.and_elim(h, 1),
                eqr,
                bound,
            )
            root = b.at(square_def(b, q), 0, known)

            def witness(x, p):
                proof = b.chain(eqn, b.same("*", b.refl(m), p))
                return t.witness(goal, x, proof)

            return b.eliminate(root, witness)

        result = t.unpack(fact, quotient)
        return b.gen(b.ded(result, pos, divides), a, c)

    book.add("quotient_square", VARS, prove, expected=wanted, distinct=DV)
    return wanted


def generate(out, center, verbose=False):
    """Emit the public exercise using a supplied center, without trusting it."""
    from .theory import library
    from .fit import record, sha
    from time import perf_counter

    out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    book = general(bounded(core(library(verbose), center)))
    wanted = public_claim(book)
    dest = book.write(out / "proofs.mm")
    info = dict(
        goal=str(wanted),
        center=str(center(N("y"), N("q"), N("r"))),
        nodes={k: v.nodes for k, v in book.entries.items()},
        sha256=sha(dest),
        bytes=dest.stat().st_size,
        generation_s=round(perf_counter() - start, 4),
    )
    record(out / "generated.json", info)
    return info


if __name__ == "__main__":
    from pathlib import Path
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--verbose", action="store_true")
    # Deliberate hint intervention. Never score this run as autonomous discovery.
    p.add_argument("--given-product", action="store_true", required=True)
    a = p.parse_args()
    print(generate(a.out, lambda y, q, r: mul(q, y), a.verbose))
