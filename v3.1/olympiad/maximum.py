"""Maximize x^p+y^p over |F(x,y)| = k in a finite integer box.

Input is the six coefficients of any quadratic, the absolute value level,
power and bounds. There are no solutions or recurrence parameters in it.
"""

import argparse
from pathlib import Path
from time import perf_counter

from .book import N, add, sq, mul, eq, lt, imp, succ, conj, either, allof, exists
from .positive import contradiction
from .ring import numeral, TWO
from .theory import Theory, library
from .sectorproof import bounds, sides, compile_tree, transport, point_upper
from .sectors import solve


def square(p, q, k):
    return eq(add(sq(p), sq(q)), add(mul(TWO, mul(p, q)), sq(k)))


def absolute(book):
    def inject(b, x, y):
        t = Theory(b)
        h = b.hyp(eq(sq(x), sq(y)))

        def fail(e):
            def more(k, p):
                q = t.change(
                    h, *(b.term_subst(v, *p.formula.args, p) for v in h.formula.args)
                )
                return contradiction(t, [q], eq(x, y), degree=0)

            return t.open_gap(e, more)

        return b.deduct(h.formula, t.trichotomy(x, y, lambda e: e, fail, fail))

    book.add("squareUnique", "a b", inject)

    def proof(b, p, q, k):
        t = Theory(b)
        h = b.hyp(square(p, q, k))
        conclusion = either(eq(p, add(q, k)), eq(q, add(p, k)))

        def case(i, w, e):
            f = transport(t, h, eq(sq(w), sq(k)), [e])
            r = b.mp(f, b.law("squareUnique", w, k))
            proof = t.r.bridge(
                *conclusion.args[i].args, e, b.same("+", b.refl((q, p)[i]), r)
            )
            return b.or_intro(conclusion, i, proof)

        result = t.compare(
            q, p, lambda w, e: case(0, w, e), lambda w, e: case(1, succ(w), e)
        )
        return b.deduct(h.formula, result)

    book.add("absolute", "a b c", proof)
    return book


def objective(x, y, power):
    def power_of(w):
        z = w
        for i in range(1, power):
            z = mul(z, w)
        return z

    return add(power_of(x), power_of(y))


def allowed(coeff, level, lo, hi, m, n):
    return conj(bounds(m, n, lo, hi), square(*sides(coeff, m, n), numeral(level)))


def claim(coeff, level, lo, hi, power, result):
    m, n = N("x0"), N("x1")
    test = allowed(coeff, level, lo, hi, m, n)
    obj = objective(m, n, power)
    R = numeral(result)
    universal = allof(m, allof(n, imp(test, lt(obj, succ(R)))))
    attained = exists(m, exists(n, conj(test, eq(obj, R))))
    return conj(universal, attained)


def optimize(coeff, level, lo, hi, power, policy, budget, depth):
    if (
        any(type(i) is not int for i in (level, power))
        or level < 0
        or not 1 <= power <= 6
    ):
        raise ValueError("natural level and small positive power expected")
    plans = []
    points = set()
    spent = 0
    stats = []
    for k in (level, -level):
        c = (coeff[0] - k, *coeff[1:])
        tree, pts, data = solve(c, lo, hi, policy, budget - spent, depth)
        spent += data["nodes"]
        stats.append(dict(rhs=k, measures=data, points=pts, plan=tree.record()))
        points.update(pts)
        plans.append(tree)
    if not points:
        raise ValueError("empty feasible set")
    result, witness = max((x**power + y**power, (x, y)) for x, y in points)
    return plans, dict(
        coeff=coeff,
        level=level,
        lo=lo,
        hi=hi,
        power=power,
        trees=stats,
        nodes=spent,
        count=len(points),
        witness=witness,
        maximum=result,
    )


def certify(book, plans, info):
    coeff, level, lo, hi, power, result, witness = (
        info[k] for k in ("coeff", "level", "lo", "hi", "power", "maximum", "witness")
    )
    goal = claim(coeff, level, lo, hi, power, result)

    def target(m, n):
        return lt(objective(m, n, power), succ(numeral(result)))

    roots = [
        compile_tree(book, name, tree, hi, target, point_upper)
        for name, tree in zip(("pos", "neg"), plans, strict=True)
    ]

    def proof(b, m, n):
        t = Theory(b)
        h = b.hyp(allowed(coeff, level, lo, hi, m, n))
        absolute = b.mp(
            b.and_elim(h, 1), b.law("absolute", *sides(coeff, m, n), numeral(level))
        )

        def use(i, q):
            return roots[i](t, b.and_elim(h, 0), q if not i else b.sym(q), lo)

        ans = b.split(absolute, lambda q: use(0, q), lambda q: use(1, q))
        upper = b.gen(b.deduct(h.formula, ans), m, n)
        x, y = map(numeral, witness)
        lower = b.and_intro(
            *(
                t.gap(numeral(i - 1), p, numeral(v - i))
                if i
                else t.gap(numeral(0), succ(p), p)
                for i, v, p in zip(lo, witness, (x, y), strict=True)
            )
        )
        higher = b.and_intro(
            *(
                t.gap(p, numeral(i + 1), numeral(i - v))
                for i, v, p in zip(hi, witness, (x, y), strict=True)
            )
        )
        from .book import replace

        inner = replace(goal.args[1].args[1], m, x)
        literal = replace(inner.args[1], n, y)
        valid = b.and_intro(
            b.and_intro(lower, higher), t.r.prove(*literal.args[0].args[1].args)
        )
        value = t.r.prove(*literal.args[1].args)
        found = t.witness(inner, y, b.and_intro(valid, value))
        return b.and_intro(upper, t.witness(goal.args[1], x, found))

    book.add("maximum", "x0 x1", proof, distinct={("x0", "x1")}, expected=goal)
    return goal


def run(
    out,
    coeff,
    level,
    lo,
    hi,
    power,
    mode="cone",
    checkpoint=None,
    budget=2048,
    depth=160,
    verbose=False,
):
    from .fit import sha, record

    start = perf_counter()
    out.mkdir(exist_ok=False, parents=True)
    if checkpoint:
        import torch
        from .sectorfit import policy, SectorNet
        from .coach import restore

        torch.set_num_threads(1)
        mode = policy(restore(SectorNet, checkpoint))
    t = perf_counter()
    plans, info = optimize(
        tuple(coeff), level, tuple(lo), tuple(hi), power, mode, budget, depth
    )
    info.update(
        search_s=perf_counter() - t,
        budget=budget,
        depth_cap=depth,
        method="network" if checkpoint else mode,
        checkpoint=sha(checkpoint) if checkpoint else None,
    )
    record(out / "search.json", info)
    print(info["maximum"], info["witness"], info["nodes"], flush=True)
    book = absolute(library(verbose))
    goal = certify(book, plans, info)
    f = book.write(out / "proofs.mm")
    result = dict(
        goal=str(goal),
        search=info,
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
    p.add_argument("--coeff", type=int, nargs=6, required=True)
    p.add_argument("--level", type=int, required=True)
    p.add_argument("--lo", type=int, nargs=2, required=True)
    p.add_argument("--hi", type=int, nargs=2, required=True)
    p.add_argument("--power", type=int, required=True)
    p.add_argument(
        "--mode", choices=("side", "diagonal", "cone", "slope", "look"), default="cone"
    )
    p.add_argument("--checkpoint", type=Path)
    p.add_argument("--budget", type=int, default=2048)
    p.add_argument("--depth", type=int, default=160)
    p.add_argument("--verbose", action="store_true")
    run(**vars(p.parse_args()))
