"""Search products with bounded factors in the ideal of a premise and a target.

The target is a negated primality assertion. The user-facing mathematical
input is encoded literally with signed pairs for the two differences.
All bounds are derived from strict order and the equation. No factor,
product identity, or strengthened inequality is an extra premise.
"""

import argparse
from itertools import combinations
from pathlib import Path
from time import perf_counter

from .book import N, ZERO, ONE, mul, eq, add, lt, succ, allof, conj, neg, imp
from .bounds import (
    expand,
    assignments,
    gap,
    ideal_multiple,
    product_difference,
    equivalent,
)
from .lifts import split as signs
from .descent import transport
from .euclid import prime, prime_product, congruence
from .ideal import factor_groups, prod
from .positive import contradiction, sign, polynomial, delta, natural, difference
from .theory import Theory, library

VARS = tuple("x" + str(i) for i in range(4))
DV = set(combinations(VARS, 2))


def relation(a, b, c, d):
    # (b+d+a - c)(b+d+c - a) = ac + bd
    # (positive, negative) * (positive, negative) in the ring of differences.
    u = add(add(b, d), a)
    v = add(add(b, d), c)
    lhs = add(mul(u, v), mul(c, a))
    rhs = add(add(mul(a, c), mul(b, d)), add(mul(u, a), mul(c, v)))
    return eq(lhs, rhs)


def candidate(a, b, c, d):
    return add(mul(a, b), mul(c, d))


def statement():
    values = tuple(map(N, VARS))
    a, b, c, d = values
    ordered = conj(lt(b, a), conj(lt(c, b), conj(lt(d, c), lt(ZERO, d))))
    goal = imp(ordered, imp(relation(*values), neg(prime(candidate(*values)))))
    for x in reversed(values):
        goal = allof(x, goal)
    return goal


def symbolic_bounds(names, condition):
    """Compare each adjacent positive gap with the smallest coordinate."""
    xs = tuple(map(N, names))
    bottom = xs[-1]
    gaps = tuple(succ(N("u" + str(i))) for i in range(len(xs)))
    normal = [add(y, z) for y, z in zip(xs[1:], gaps)] + [gaps[-1]]

    def substitute(writes):
        replacements = {}
        for x, y in reversed(list(zip(names, writes, strict=True))):
            replacements[x] = expand(polynomial(y), replacements)
        return replacements

    yield None, substitute(normal)
    for i, amount in enumerate(gaps[:-1]):
        test = normal[:-1] + [add(amount, N("w"))]
        residual = expand(condition, substitute(test))
        if sign(residual) or sign({m: -v for m, v in residual.items()}):
            good = normal.copy()
            good[i] = add(good[i], bottom)
            yield i, substitute(good)


def evaluate_factors(parts, sub, p):
    for f in parts:
        x = expand(f, sub)
        if not sign(x) or not sign(difference(expand(p, sub), x)):
            return False
    return True


def search(names, equation, p, limit=10000, bound=4):
    start = perf_counter()
    rows = [delta(equation), polynomial(p)]
    subs = list(symbolic_bounds(names, rows[0]))
    n = identities = 0
    for fs, matrix in factor_groups(rows, names, bound):
        if n == limit:
            break
        n += 1
        w = matrix.solve(prod(fs))
        if w is None or not all(w):
            continue
        identities += 1
        for enhanced, s in subs:
            if evaluate_factors(fs, s, rows[1]):
                report = dict(
                    tested=n,
                    identities=identities,
                    inequality=enhanced,
                    elapsed_s=perf_counter() - start,
                    factors=[sorted(x.items()) for x in fs],
                    weights=[sorted(x.items()) for x in w],
                )
                return (fs, w, enhanced), report
    raise ValueError("no bounded factorization in budget")


def product_lemma(book, parts, weights):
    # Prove the high-degree identity before expanding witnesses as polynomials
    # of the order gaps. Only the quadratic bounds require these substitutions.
    def lemma(b, *args):
        t = Theory(b)
        xs = args[: len(VARS)]
        values = args[len(VARS) :]
        h = b.hyp(relation(*xs))
        facts = []
        for f, v in zip(parts, values, strict=True):
            u, r = map(natural, signs(f))
            facts.append(b.hyp(eq(u, add(r, v))))
        claim = product_difference(t, facts, values)
        target = claim.formula.args[1].args[1]
        result = ideal_multiple(
            t, h, candidate(*xs), target, weights, representative=claim
        )
        return b.ded(result, h.formula, *(f.formula for f in facts))

    book.add("idealProduct", VARS + tuple("abcdefgh"[: len(parts)]), lemma)


def certify(t, p, h, parts, changes, expand_weights=None):
    """Select positive representatives, prove their product divisible by p,
    and remove the small factors one by one under the prime assumption.
    """
    b = t.b
    subs = assignments(changes)
    factors = [natural(expand(f, subs)) for f in parts]
    bounds = [(gap(t, ZERO, f), gap(t, f, p, changes)) for f in factors]
    products = [ONE]
    for f in reversed(factors):
        products.insert(0, mul(f, products[0]))
    if expand_weights is not None:
        result = ideal_multiple(t, h, p, products[0], expand_weights, changes)
    else:
        reps = []
        for f, value in zip(parts, factors, strict=True):
            u, r = map(natural, signs(f))
            reps.append(equivalent(t, u, add(r, value), changes))
        result = b.ap(b.law("idealProduct", *map(N, VARS), *factors), h, *reps)
    pr = b.hyp(prime(p))
    for (pos, below), f, tail in zip(bounds, factors, products[1:], strict=True):
        result = b.ap(b.law("primeProduct", p, f, tail), pr, pos, below, result)
    unit = b.mp(result, b.law("divUnit", p))
    df = b.ax("df-prime", dict(a=p, x0=b.fresh()))
    bigger = b.and_elim(b.at(df, 0, pr), 0)
    impossible = t.change(bigger, b.refl(ONE), unit)
    return b.exclude(pr.formula, impossible, b.law("irreflexive", ONE))


def prove(book, plan, direct=False):
    fs, weights, extra = plan
    if not direct:
        product_lemma(book, fs, weights)
    claim = statement()

    def proof(b, *xs):
        t = Theory(b)
        core = claim
        for x in xs:
            core = core.args[1]
        ordered = b.hyp(core.args[0])
        h = b.hyp(core.args[1].args[0])
        p = candidate(*xs)
        facts = []
        k = ordered
        for _ in range(len(xs) - 1):
            facts.append(b.and_elim(k, 0))
            k = b.and_elim(k, 1)
        facts.append(k)

        def finish(changes):
            return certify(t, p, h, fs, changes, weights if direct else None)

        def split(changes):
            if extra is None:
                return t.open_gap(facts[-1], lambda u, k: finish(changes + [k]))
            x = changes[extra]
            base, amount = x.formula.args[1].args
            bottom = xs[-1]

            def weak(w, e):
                # Substitute the upper bound on the gap. All coordinates
                # are now expressed in independent natural parameters.
                bad = transport(t, h, *changes, e)
                return contradiction(t, [bad], neg(prime(p)))

            def strict(w, e):
                replacement = b.chain(x, b.same("+", b.refl(base), e))
                new = changes.copy()
                new[extra] = replacement
                return t.open_gap(facts[-1], lambda u, k: finish(new + [k]))

            return t.compare(amount, bottom, weak, strict)

        def take(i, changes):
            if i == len(xs) - 1:
                return split(changes)
            return t.open_gap(facts[i], lambda w, e: take(i + 1, changes + [e]))

        result = take(0, [])
        return b.gen(b.ded(result, ordered.formula, h.formula), *xs)

    book.add("nonprime", VARS, proof, expected=claim, distinct=DV)
    return claim


def run(out, verbose=False, limit=10000, direct=False):
    from .fit import record, sha

    out.mkdir(exist_ok=False, parents=True)
    start = perf_counter()
    xs = tuple(map(N, VARS))
    plan, report = search(VARS, relation(*xs), candidate(*xs), limit)
    record(out / "search.json", report)
    print(report, flush=True)
    book = prime_product(congruence(library(verbose)))
    claim = prove(book, plan, direct)
    file = book.write(out / "proofs.mm")
    summary = dict(
        goal=str(claim),
        search=report,
        sha256=sha(file),
        generation_s=perf_counter() - start,
        bytes=file.stat().st_size,
        nodes={name: k.nodes for name, k in book.entries.items()},
    )
    record(out / "generated.json", summary)
    print(summary["sha256"], summary["bytes"], summary["generation_s"], flush=True)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--limit", type=int, default=10000)
    parser.add_argument(
        "--direct", action="store_true", help="expand quartics directly (slow)"
    )
    a = parser.parse_args()
    run(a.out, a.verbose, a.limit, a.direct)
