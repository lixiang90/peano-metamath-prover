"""One public test of a finite-set reduction and an arithmetic backend."""

from itertools import combinations
from pathlib import Path
import time
import argparse

from .book import (
    N,
    ZERO,
    ONE,
    eq,
    neg,
    lt,
    imp,
    allof,
    exists,
    add,
    mul,
    sq,
    nat,
    replace,
)
from .theory import Theory, library, rename
from .modproof import FALSE, modular, many, alternative, prove_obstruction
from .residues import MODS, square_obstruction, solve
from .ring import numeral


VARS = ("x0", "x1", "x2", "x3")
DV = set(combinations(VARS, 2))


def statement(coeffs):
    """The full original quantified conclusion, with neither pair specified."""
    d, x, y, t = map(N, VARS)
    numbers = [nat(c) for c in coeffs]

    def member(v):
        return many("or", [eq(v, c) for c in [*numbers, d]])

    given = many("and", [lt(ZERO, d)] + [neg(eq(d, c)) for c in numbers])
    square = exists(t, eq(mul(x, y), add(sq(t), ONE)))
    target = many("and", [member(x), member(y), neg(eq(x, y)), neg(square)])
    return allof(d, imp(given, exists(x, exists(y, target))))


def pair(b, proofs):
    p = proofs[-1]
    for q in reversed(proofs[:-1]):
        p = b.and_intro(q, p)
    return p


def parts(b, h, k):
    out = []
    for _ in range(k - 1):
        out.append(b.and_elim(h, 0))
        h = b.and_elim(h, 1)
    return [*out, h]


def prove_set(book, coeffs, obstruction="joint_obstruction", label="nonsquare_result"):
    if len(set(coeffs)) != len(coeffs) or any(
        type(c) is not int or c < 2 for c in coeffs
    ):
        raise ValueError("expected different integers >= 2")
    target = statement(coeffs)

    def prove(b, d, x, y, t):
        theory = Theory(b)
        given, goal = target.args[1].args
        h = b.hyp(given)
        no = b.hyp(neg(goal))
        distinct = parts(b, h, len(coeffs) + 1)[1:]
        roots = []
        for i, c in enumerate(coeffs):
            n = nat(c)
            inner = replace(goal.args[1], x, n)
            body = replace(inner.args[1], y, d)
            condition = body.args[1].args[1].args[1].args[0]
            count = len(coeffs) + 1
            first = alternative(b, body.args[0], i, count, b.refl(n))
            second = alternative(b, body.args[1].args[0], count - 1, count, b.refl(d))
            hd = eq(n, d)
            diff = b.exclude(hd, b.sym(b.hyp(hd)), distinct[i])
            full = pair(b, [first, second, diff, b.hyp(neg(condition))])
            choice = theory.witness(goal, n, theory.witness(inner, d, full))
            roots.append(rename(b, b.raa(condition, choice, no)))

        def visit(vs, es):
            i = len(vs)
            if i == len(roots):
                return b.ap(b.law(obstruction, d, *vs), *es)

            def expand(v, p):
                e = theory.r.bridge(mul(numeral(coeffs[i]), d), add(sq(v), ONE), p)
                return visit([*vs, v], [*es, e])

            return b.eliminate(roots[i], expand)

        contradiction = visit([], [])
        if contradiction.formula != FALSE:
            raise ValueError("wrong contradiction")
        result = b.raa(goal, contradiction, b.law("nonzero", ZERO))
        return b.gen(b.deduct(given, result), d)

    book.add(label, VARS, prove, expected=target, distinct=DV)
    return target


def create(coeffs, m, out, verbose=False):
    from .fit import record, sha

    started = time.perf_counter()
    book = modular(library(verbose))
    summary = prove_obstruction(book, square_obstruction(coeffs), m)
    wanted = prove_set(book, coeffs)
    file = book.write(out / "proofs.mm")
    info = dict(
        coeffs=list(coeffs),
        modulus=m,
        branches=summary,
        goal=str(wanted),
        bytes=file.stat().st_size,
        sha256=sha(file),
        generation_s=round(time.perf_counter() - started, 4),
        nodes={name: entry.nodes for name, entry in book.entries.items()},
    )
    record(out / "generated.json", info)
    return info


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--coeffs", type=int, nargs="+", default=[2, 5, 13])
    group = p.add_mutually_exclusive_group()
    group.add_argument("--order", type=int, nargs="+")
    group.add_argument("--checkpoint", type=Path)
    p.add_argument("--verbose", action="store_true")
    a = p.parse_args()
    from .fit import sha, record

    question = square_obstruction(a.coeffs)
    order = a.order or MODS
    if a.checkpoint:
        from .modfit import ModNet, predict
        from .coach import restore

        order = predict(restore(ModNet, a.checkpoint), question)
    ans = solve(question, order)
    print(ans, flush=True)
    if ans["modulus"] is None:
        raise SystemExit("no modular proof in this search")
    a.out.mkdir(parents=True, exist_ok=False)
    summary = create(a.coeffs, ans["modulus"], a.out, a.verbose)
    record(
        a.out / "search.json",
        dict(
            order=order,
            checkpoint=sha(a.checkpoint) if a.checkpoint else None,
            search=ans,
            proof=summary["sha256"],
        ),
    )
    print("created", summary["sha256"], summary["bytes"], summary["branches"])


if __name__ == "__main__":
    main()
