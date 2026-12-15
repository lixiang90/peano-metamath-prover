"""Synthesize an unbounded family of shifts making a power composite."""

from pathlib import Path
from itertools import combinations
from time import perf_counter
import argparse
import numpy as np

from .book import N, ONE, ZERO, eq, allof, exists, neg, conj, add, mul, lt, succ
from .ring import numeral
from .theory import Theory, library
from .euclid import prime, congruence
from .bounds import gap, equivalent
from .completion import search, complete, cones

VARS = ("x0", "x1", "x2")
DV = set(combinations(VARS, 2))


def power(x, d):
    if type(d) is not int or d < 0:
        raise ValueError("natural exponent needed")
    if d == 0:
        return ONE
    z = x
    for _ in range(d - 1):
        z = mul(z, x)
    return z


def statement(degree=4):
    bound, a, n = map(N, VARS)
    family = allof(n, neg(prime(add(power(n, degree), a))))
    return allof(bound, exists(a, conj(lt(bound, a), family)))


def proper(book):
    def lemma(b, p, x, y):
        t = Theory(b)
        fa = b.hyp(lt(ONE, x))
        fb = b.hyp(lt(ONE, y))
        h = b.hyp(eq(p, mul(x, y)))
        pr = b.hyp(prime(p))
        df = b.ax("df-prime", dict(a=p, x0=b.fresh()))
        test = b.and_elim(b.at(df, 0, pr), 1)
        divisor = t.pack(x, p, y, h)
        which = b.mp(divisor, b.via(test, x))

        def one(f):
            impossible = t.change(fa, b.refl(ONE), f)
            return b.explosion(impossible, b.law("irreflexive", ONE), eq(ZERO, ONE))

        def same(f):
            def argue(i, q):
                def rest(j, r):
                    k = mul(add(ONE, succ(i)), succ(j))
                    # p=x*y=x+x*(1+j)>x.
                    bad = b.chain(f, h, b.same("*", b.refl(x), r))
                    z = t.r.bridge(
                        x,
                        add(x, k),
                        bad,
                        b.same("+", b.refl(x), b.same("*", q, b.refl(succ(j)))),
                    )
                    d = gap(t, x, add(x, k))
                    impossible = t.change(d, b.refl(x), b.sym(z))
                    return b.explosion(
                        impossible, b.law("irreflexive", x), eq(ZERO, ONE)
                    )

                return t.open_gap(fb, rest)

            return t.open_gap(fa, argue)

        result = b.exclude(
            pr.formula, b.split(which, one, same), b.law("nonzero", ZERO)
        )
        return b.ded(result, fa.formula, fb.formula, h.formula)

    book.add("properProduct", "a b c", lemma)
    return book


def representative(coeffs, z, small, w, index):
    """Reify a signed homogeneous form as z^k plus a nonnegative form.

    On the chosen cone, small is min(x,z), w the nonnegative difference.
    Rows of the binomial matrix are checked again by the PA normalization.
    """
    d = len(coeffs) - 1
    v = np.array(coeffs, dtype=np.int64)
    v[-1] -= 1
    row = v @ cones(d)[index]
    if min(row) < 0:
        raise ValueError("negative term in the proposed cone certificate")
    f = power(z, d)
    for j, k in enumerate(row):
        if k > 0:
            term = mul(power(small, d - j), power(w, j))
            if k != 1:
                term = mul(numeral(int(k)), term)
            f = add(f, term)
    return f


def witness(k, degree, c):
    return mul(numeral(c), power(succ(succ(k)), degree))


def certify(book, observed, choice):
    d = len(observed)
    if tuple(observed) != (1,) + (0,) * (d - 1):
        raise ValueError("certificate expects a pure power")
    left, right, c = (choice[k] for k in ("left", "right", "coefficient"))
    if complete(observed, left) != choice:
        raise ValueError("incorrect factorization")

    def family(b, k, x, z):
        t = Theory(b)
        high = b.hyp(eq(z, succ(succ(k))))
        target = add(power(x, d), mul(numeral(c), power(z, d)))

        def prove(small, w, e, index):
            f = representative(left, z, small, w, index)
            g = representative(right, z, small, w, index)
            greater = [gap(t, ONE, h, [high]) for h in (f, g)]
            match = equivalent(t, target, mul(f, g), [e])
            return b.ap(b.law("properProduct", target, f, g), *greater, match)

        result = t.compare(
            z, x, lambda w, e: prove(z, w, e, 0), lambda w, e: prove(x, succ(w), e, 1)
        )
        return b.deduct(high.formula, result)

    book.add("powerFamily", "a b c", family)
    claim = statement(d)

    def final(b, k, a, x):
        t = Theory(b)
        z = succ(succ(k))
        chosen = witness(k, d, c)
        proof = b.mp(b.refl(z), b.law("powerFamily", k, x, z))
        both = b.and_intro(gap(t, k, chosen), b.gen(proof, x))
        answer = t.witness(claim.args[1], chosen, both)
        return b.gen(answer, k)

    book.add("unbounded", VARS, final, distinct=DV, expected=claim)
    return claim


def run(out, degree=4, checkpoint=None, mode=None, limit=256, verbose=False):
    from .fit import record, sha

    start = perf_counter()
    if type(degree) is not int or degree not in (2, 3, 4, 5, 6, 7, 8):
        raise ValueError("unsupported degree")
    out.mkdir(exist_ok=False, parents=True)
    observed = (1,) + (0,) * (degree - 1)
    d = degree // 2
    model = None
    methods = ["size", "points", "wide"]
    if checkpoint:
        import torch
        from .factorfit import FactorNet
        from .coach import restore

        torch.set_num_threads(2)
        model = restore(FactorNet, checkpoint)
        methods.extend(["neural", "joint"])
    active = mode or ("neural" if checkpoint else "size")
    if active not in methods:
        raise ValueError("checkpoint needed for this ranking")
    compare = {name: search(observed, d, name, model, limit) for name in methods}
    info = dict(
        observed=observed,
        factor_degree=d,
        mode=active,
        limit=limit,
        checkpoint=sha(checkpoint) if checkpoint else None,
        methods=compare,
    )
    record(out / "search.json", info)
    print(info, flush=True)
    choice = compare[active]["result"]
    if choice is None:
        raise ValueError("no shift in budget")
    book = proper(congruence(library(verbose)))
    goal = certify(book, observed, choice)
    file = book.write(out / "proofs.mm")
    result = dict(
        goal=str(goal),
        search=info,
        sha256=sha(file),
        bytes=file.stat().st_size,
        generation_s=perf_counter() - start,
        nodes={k: v.nodes for k, v in book.entries.items()},
    )
    record(out / "generated.json", result)
    print(result["sha256"], result["bytes"], result["generation_s"], flush=True)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--degree", type=int, default=4)
    p.add_argument("--checkpoint", type=Path)
    p.add_argument("--mode", choices=("size", "points", "wide", "neural", "joint"))
    p.add_argument("--limit", type=int, default=256)
    p.add_argument("--verbose", action="store_true")
    a = p.parse_args()
    run(a.out, a.degree, a.checkpoint, a.mode, a.limit, a.verbose)
