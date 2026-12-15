"""Find, attain, and certify the minimum of the smaller of two squares."""

import argparse
from itertools import combinations, product
from math import prod, gcd
from pathlib import Path
from time import perf_counter

from .book import (
    ZERO,
    N,
    imp,
    conj,
    either,
    lt,
    eq,
    sq,
    add,
    mul,
    allof,
    exists,
    replace,
)
from .ring import numeral
from .theory import library, Theory
from .modproof import modular
from .quadratic import force_divisor, join_coprime, lower_square, le
from .euclid import change_value

VARS = tuple("x" + str(i) for i in range(4))
DV = set(combinations(VARS, 2))


def search(c, d, max_mod=64, max_witness=10):
    if not (type(c) is int and type(d) is int and c > 0 and d > 0):
        raise ValueError("positive integer coefficients required")
    determinant = c * c + d * d
    candidates = []
    for m in range(2, max_mod + 1):
        if determinant % m:
            continue
        invertible = all(gcd(m, r) == 1 for r in range(1, m))
        admissible = all(
            (s + t * r * r) % m for s, t in [(c, d), (d, c)] for r in range(m)
        )
        if invertible and admissible:
            candidates.append(m)
    root = prod(candidates)
    for i, j in product(range(1, max_witness + 1), repeat=2):
        if min(i, j) != 1:
            continue
        x, y = root * i, root * j
        a, ra = divmod(c * x * x + d * y * y, determinant)
        b, rb = divmod(d * x * x - c * y * y, determinant)
        if not (ra or rb) and min(a, b) > 0:
            if x * x != c * a + d * b or y * y + c * b != d * a:
                raise ValueError("invalid integral solution")
            return dict(
                coefficients=[c, d],
                determinant=determinant,
                moduli=candidates,
                root=root,
                answer=root * root,
                witness=[a, b, x, y],
            )
    raise ValueError("no witness attaining the proved lower bound in search budget")


def equations(C, D, a, b, x, y):
    return (eq(sq(x), add(mul(C, a), mul(D, b))), eq(add(sq(y), mul(C, b)), mul(D, a)))


def positive(a, b, x, y):
    return conj(conj(lt(ZERO, a), lt(ZERO, b)), conj(lt(ZERO, x), lt(ZERO, y)))


def premise(c, d, *xs):
    return conj(positive(*xs), conj(*equations(numeral(c), numeral(d), *xs)))


def statement(c, d, root):
    xs = tuple(map(N, VARS))
    a, b, x, y = xs
    h = premise(c, d, *xs)
    q = sq(numeral(root))
    lower = imp(h, conj(le(q, sq(x)), le(q, sq(y))))
    attained = conj(h, either(eq(sq(x), q), eq(sq(y), q)))
    for term in reversed(xs):
        lower = allof(term, lower)
        attained = exists(term, attained)
    return conj(lower, attained)


def eliminate(book):
    def proof(b, C, D, a, v, x, y):
        t = Theory(b)
        f, g = map(b.hyp, equations(C, D, a, v, x, y))
        total = add(mul(C, sq(x)), mul(D, sq(y)))
        side = mul(add(sq(C), sq(D)), a)
        known = b.same("+", b.same("*", b.refl(C), f), b.same("*", b.refl(D), g))
        h = t.r.cancel(total, side, mul(mul(C, D), v), known)
        return b.ded(h, f.formula, g.formula)

    book.add("quadraticSum", "a b c d e f", proof)
    return book


def forces(book, c, d, moduli):
    """Given the two equations, prove that both roots are multiples of M."""
    for m in moduli:
        force_divisor(book, m, c, d)
        force_divisor(book, m, d, c)
    C, D = map(numeral, (c, d))
    det = c * c + d * d

    def proof(b, a, v, x, y):
        t = Theory(b)
        f, g = map(b.hyp, equations(C, D, a, v, x, y))
        identity = b.ap(b.law("quadraticSum", C, D, a, v, x, y), f, g)
        expr = identity.formula.args[0]
        swapped = add(mul(D, sq(y)), mul(C, sq(x)))
        found = []
        for m in moduli:
            M = numeral(m)
            factor = mul(numeral(det // m), a)
            e = t.r.bridge(expr, mul(M, factor), identity)
            fact = t.pack(M, expr, factor, e)
            u = b.mp(fact, b.law(f"vanish{m}_{c}_{d}", x, y))
            w = b.mp(change_value(t, fact, swapped), b.law(f"vanish{m}_{d}_{c}", y, x))
            found.append((m, u, w))
        if found:
            m, left, right = found[0]
            for n, u, w in found[1:]:
                left = join_coprime(t, left, u, m, n)
                right = join_coprime(t, right, w, m, n)
                m *= n
        else:
            one = numeral(1)
            left = t.pack(one, x, x, t.r.prove(x, mul(one, x)))
            right = t.pack(one, y, y, t.r.prove(y, mul(one, y)))
        return b.ded(b.and_intro(left, right), f.formula, g.formula)

    book.add("simultaneous", "a b c d", proof)
    return book


def minimum(book, result):
    c, d = result["coefficients"]
    root = result["root"]
    target = statement(c, d, root)

    def proof(b, a, v, x, y):
        t = Theory(b)
        h = b.hyp(premise(c, d, a, v, x, y))
        pos = b.and_elim(b.and_elim(h, 0), 1)
        facts = b.and_elim(h, 1)
        both = b.ap(
            b.law("simultaneous", a, v, x, y),
            b.and_elim(facts, 0),
            b.and_elim(facts, 1),
        )

        def at(i, z):
            return b.ap(
                b.law("squareLower", numeral(root), z),
                b.and_elim(pos, i),
                b.and_elim(both, i),
            )

        lower = b.gen(b.deduct(h.formula, b.and_intro(at(0, x), at(1, y))), a, v, x, y)
        witness = tuple(map(numeral, result["witness"]))

        def show(goal, items):
            if items:
                u, body = goal.args
                w = items[0]
                p = show(replace(body, u, w), items[1:])
                return t.witness(goal, w, p)
            if goal.op == "and":
                return b.and_intro(*(show(q, []) for q in goal.args))
            if goal.op == "or":
                idx = 0 if result["witness"][2] == root else 1
                return b.or_intro(goal, idx, show(goal.args[idx], []))
            if goal.op == "<":
                return t.gap(
                    *goal.args,
                    numeral(result["witness"][witness.index(goal.args[1])] - 1),
                )
            if goal.op == "=":
                return t.r.prove(*goal.args)
            raise ValueError("unsupported numerical claim")

        attained = show(target.args[1], witness)
        return b.and_intro(lower, attained)

    book.add("minimum", VARS, proof, expected=target, distinct=DV)
    return target


def run(out, c, d, verbose=False):
    from .fit import record, sha

    start = perf_counter()
    out.mkdir(parents=True, exist_ok=False)
    result = search(c, d)
    print(result, flush=True)
    record(out / "search.json", result)
    book = lower_square(eliminate(modular(library(verbose))))
    forces(book, c, d, result["moduli"])
    goal = minimum(book, result)
    file = book.write(out / "proofs.mm")
    summary = dict(
        goal=str(goal),
        result=result,
        sha256=sha(file),
        bytes=file.stat().st_size,
        generation_s=perf_counter() - start,
        nodes={k: v.nodes for k, v in book.entries.items()},
    )
    record(out / "generated.json", summary)
    print(summary["sha256"], summary["bytes"], summary["generation_s"], flush=True)
    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--coefficients", nargs=2, type=int, default=(15, 16))
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args()
    run(args.out, *args.coefficients, args.verbose)
