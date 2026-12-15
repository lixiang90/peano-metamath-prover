"""Symmetry and residue certificates over integer pairs, public 1982 P4."""

from itertools import combinations, product
from math import comb
from .book import N, ZERO, lt, add, mul, eq, allof, exists, imp, neg, conj, replace
from .orbit import CUBIC, evaluate
from .lattice import affine, times
from .signed import value, same, action, emit, linear_zero
from .ring import numeral
from .theory import Theory
from .positive import polynomial, delta, natural, difference
from .modproof import partition, split_residues, disagree, multiple, many
from .bounds import rewrite
from .lifts import split

VARS = tuple(f"x{i}" for i in range(13))
DV = set(combinations(VARS, 2))
NUMBER = 2891


def quantify(fn, variables, claim):
    for x in reversed(variables):
        claim = fn(x, claim)
    return claim


def point_assertion(p, xs, n):
    x, y, z = xs[:4], xs[4:8], xs[8:]
    return many(
        "and",
        [
            value(p, y, n),
            value(p, z, n),
            neg(same(x, y)),
            neg(same(x, z)),
            neg(same(y, z)),
        ],
    )


def statements(p=CUBIC, number=NUMBER):
    n, *xs = map(N, VARS)
    a = xs[:4]
    goal = point_assertion(p, xs, n)
    new = quantify(exists, xs[4:], goal)
    first = quantify(allof, (n, *a), imp(lt(ZERO, n), imp(value(p, a, n), new)))
    second = quantify(allof, a, neg(value(p, a, numeral(number))))
    return first, second


def statement(p=CUBIC, number=NUMBER):
    return conj(*statements(p, number))


def modulus(poly, number, max_mod=32):
    tested = []
    for m in range(2, max_mod + 1):
        tested.append(m)
        if any(
            (evaluate(poly, x, y) - number) % m == 0
            for x, y in product(range(m), repeat=2)
        ):
            continue
        # Per-monomial period, so signed coefficients can be split safely.
        for step in range(2, m + 1):
            if m % step:
                continue
            if all(
                c * comb(k, i) * step**i % m == 0
                for word, c in poly.items()
                for k in word
                for i in range(1, k + 1)
            ):
                return dict(modulus=m, period=step, tested=tested)
    raise ValueError("no modular obstruction")


def unsigned(p, x, y):
    return emit((x, y), {(0,) * a + (1,) * b: k for (a, b), k in p.items()})


def decompose(expr, m):
    z = polynomial(expr)
    q = {}
    rem = 0
    for w, k in z.items():
        v, u = divmod(k, m)
        if u and w:
            raise ValueError("period did not eliminate a variable")
        q[w] = v
        rem += u
    return natural(q), rem


def local_exclusion(book, p, number, plan):
    """Rule out F(x,y)=number modulo m for nonnegative x,y."""
    m, step = plan["modulus"], plan["period"]
    partition(book, step)
    M = numeral(m)

    def proof(b, x, y, u, v):
        t = Theory(b)
        top, low = unsigned(p, x, y)
        left = add(top, mul(M, u))
        right = add(add(low, numeral(number)), mul(M, v))
        h = b.hyp(eq(left, right))

        def leaf(f, g):
            a, c = [rewrite(t, z, (f, g)) for z in (left, right)]
            (s, r), (w, d) = [decompose(z.formula.args[1], m) for z in (a, c)]
            rewrite_eq = t.r.bridge(
                multiple(M, s, numeral(r)), multiple(M, w, numeral(d)), b.sym(a), h, c
            )
            return disagree(t, m, s, r, w, d, rewrite_eq)

        result = split_residues(
            t,
            step,
            x,
            lambda i, j, f: split_residues(t, step, y, lambda k, idx, g: leaf(f, g)),
        )
        return b.deduct(h.formula, result)

    book.add("noModSolution", "a b c d", proof)
    return book


def integer_exclusion(book, p, number, plan):
    """Adding a period times the negative component preserves F modulo m."""
    m, step = plan["modulus"], plan["period"]
    M = numeral(m)
    MORE = numeral(step - 1)

    def proof(b, *xy):
        t = Theory(b)
        a, c, d, e = xy
        h = b.hyp(value(p, xy, numeral(number)))
        x = add(a, mul(MORE, c))
        y = add(d, mul(MORE, e))
        upper, lower = unsigned(p, x, y)
        lower = add(lower, numeral(number))
        offsets = difference(delta(h.formula), delta(eq(upper, lower)))
        if any(k % m for k in offsets.values()):
            raise ValueError("nonintegral lift of the obstruction")
        v, u = map(natural, split({w: k // m for w, k in offsets.items()}))
        left, right = add(upper, mul(M, u)), add(lower, mul(M, v))
        old = h.formula.args[0]
        match = t.r.cancel(left, right, old, b.same("+", b.refl(left), h))
        bad = b.mp(match, b.law("noModSolution", x, y, u, v))
        return b.gen(b.exclude(h.formula, bad, b.law("nonzero", ZERO)), *xy)

    names = VARS[1:5]
    return book.add(
        "noIntegerSolution",
        names,
        proof,
        expected=statements(p, number)[1],
        distinct=set(combinations(names, 2)),
    )


def three_solutions(book, p, rotation):
    """Produce two more integer points from any one solution with n>0."""
    m, u, v = rotation
    if u or v or p.get((0, 0), 0):
        raise ValueError("certificate requires a homogeneous origin")
    target = statements(p)[0]

    def proof(b, n, *xs):
        t = Theory(b)
        pos = b.hyp(lt(ZERO, n))
        a = xs[:4]
        h = b.hyp(value(p, a, n))
        y = action(a, affine(m, 0, 0))
        z = action(a, affine(times(m, m), 0, 0))

        def preserves(point):
            left, right = value(p, point, n).args
            extra = h.formula.args[0]
            return t.r.cancel(left, right, extra, b.same("+", b.refl(left), h))

        def different(first, second):
            from .bounds import equivalent

            collision = b.hyp(same(first, second))
            es = [b.and_elim(collision, j) for j in (0, 1)]
            x0 = linear_zero(t, es, a[:2], a[2:])
            y0 = linear_zero(t, es, a[2:], a[:2])
            top, low = h.formula.args
            match = equivalent(t, low, add(n, top), [x0, y0])
            bad = t.r.cancel(ZERO, n, top, h, match)
            nothing = t.change(pos, b.refl(ZERO), b.sym(bad))
            return b.exclude(collision.formula, nothing, b.law("irreflexive", ZERO))

        solved = [
            preserves(y),
            preserves(z),
            different(a, y),
            different(a, z),
            different(y, z),
        ]
        combined = solved[-1]
        for q in reversed(solved[:-1]):
            combined = b.and_intro(q, combined)
        final = quantify(exists, xs[4:], point_assertion(p, xs, n))
        values = (*y, *z)

        def pack(goal, rest):
            if not rest:
                if combined.formula != goal:
                    raise ValueError("witness changed the integer statement")
                return combined
            x, body = goal.args
            return t.witness(goal, rest[0], pack(replace(body, x, rest[0]), rest[1:]))

        answer = pack(final, values)
        return b.gen(b.ded(answer, pos.formula, h.formula), n, *a)

    return book.add("integerOrbit", VARS, proof, distinct=DV, expected=target)


def build(p, number, rotation, plan, verbose=False):
    from .theory import library
    from .modproof import modular
    from .signed import signed_rules

    book = signed_rules(modular(library(verbose)))
    local_exclusion(book, p, number, plan)
    integer_exclusion(book, p, number, plan)
    three_solutions(book, p, rotation)

    def finish(b, *xs):
        return b.and_intro(
            b.law("integerOrbit", *xs), b.law("noIntegerSolution", *xs[1:5])
        )

    book.add("integerCubic", VARS, finish, expected=statement(p, number), distinct=DV)
    return book


def run(out, checkpoint=None, limit=128, verbose=False, p=None, number=NUMBER):
    from .orbit import proposal
    from .fit import record, sha
    from time import perf_counter

    start = perf_counter()
    if p is None:
        p = CUBIC
    out.mkdir(parents=True, exist_ok=False)
    plan = modulus(p, number)
    choice, info = proposal(p, checkpoint, limit)
    report = dict(period=plan, orbit=info)
    if checkpoint:
        report["baseline"] = proposal(p, None, limit)[1]
        from .frames import isotropy, search
        from .lattice import table

        row = table(p)
        priority = (-isotropy([row])[0]).argsort(kind="stable")
        report["moment"] = search(row, priority, limit)
    print(report, flush=True)
    record(out / "search.json", report)
    if not choice:
        raise ValueError("no orbit in the search budget")
    book = build(p, number, choice, plan, verbose)
    file = book.write(out / "proofs.mm")
    summary = dict(
        goal=str(statement(p, number)),
        search=report,
        sha256=sha(file),
        bytes=file.stat().st_size,
        generation_s=perf_counter() - start,
        nodes={k: v.nodes for k, v in book.entries.items()},
    )
    record(out / "generated.json", summary)
    print(summary["sha256"], summary["bytes"], summary["generation_s"], flush=True)
    return summary


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--checkpoint", type=Path)
    parser.add_argument("--limit", type=int, default=128)
    parser.add_argument("--verbose", action="store_true")
    a = parser.parse_args()
    run(a.out, a.checkpoint, a.limit, a.verbose)
