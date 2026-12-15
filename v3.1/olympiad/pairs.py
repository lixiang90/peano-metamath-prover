"""Compile an unbounded classification tree to an iff in PA+."""

from itertools import combinations
from pathlib import Path
from time import perf_counter
import argparse

from .book import N, ZERO, ONE, conj, eq, lt, succ, add, mul, exists, div, allof, iff
from .bounds import assignments, expand, equivalent, rewrite
from .classify import DEN, SYMBOLS, remainder, search, generate_rows
from .euclid import congruence, change_value
from .modproof import FALSE, many, alternative
from .positive import polynomial, natural
from .ring import numeral
from .theory import Theory, library, rename

VARS = (*SYMBOLS, "x2")
DV = set(combinations(VARS, 2))


def problem(exponent, constant):
    m, n, d = map(N, VARS)
    f = natural(generate_rows(exponent, constant)[0].r)
    good = conj(lt(ZERO, m), lt(ZERO, n))
    test = conj(lt(ZERO, d), conj(eq(succ(d), mul(m, n)), div(d, f)))
    return conj(good, exists(d, test))


def answer(pairs):
    m, n = map(N, SYMBOLS)
    return many("or", [conj(eq(m, numeral(a)), eq(n, numeral(c))) for a, c in pairs])


def statement(exponent, constant, pairs):
    m, n = map(N, SYMBOLS)
    return allof(m, allof(n, iff(problem(exponent, constant), answer(pairs))))


def small_lemma(book):
    def proof(b, d, x):
        t = Theory(b)
        pos = b.hyp(lt(ZERO, x))
        small = b.hyp(lt(x, d))
        fact = b.hyp(div(d, x))

        def use(k, h):
            def zero(e):
                z = t.r.bridge(x, ZERO, h, b.same("*", b.refl(d), e))
                bad = t.change(pos, b.refl(ZERO), z)
                return b.explosion(bad, b.law("irreflexive", ZERO), FALSE)

            def more(j, e):
                def beyond(w, g):
                    r = add(w, mul(d, j))
                    bad = t.r.bridge(
                        x,
                        add(x, succ(r)),
                        h,
                        b.same("*", b.refl(d), e),
                        b.same("+", g, b.refl(mul(d, j))),
                    )
                    return b.explosion(bad, b.law("noSelf", x, r), FALSE)

                return t.open_gap(small, beyond)

            return t.cover(k, zero, more)

        return b.ded(t.unpack(fact, use), pos.formula, small.formula, fact.formula)

    book.add("noSmall", "a b", proof)
    return book


def reductions(book, rows, used):
    f = natural(rows[0].r)
    for i in sorted(used - {0}):
        row = rows[i]
        row.check(DEN, rows[0].r)

        def proof(b, m, n, d):
            t = Theory(b)
            h = b.hyp(eq(succ(d), mul(m, n)))
            k = b.hyp(div(d, f))
            A, B, r, z = row.instantiate(SYMBOLS, (m, n))
            if z != ZERO:
                raise ValueError("negative remainder")
            hi = b.mp(k, b.law("multiple", d, f, A))
            lo = t.pack(d, mul(d, B), B, b.refl(mul(d, B)))
            match = b.same("+", b.same("*", b.sym(h), b.refl(B)), b.refl(r))
            both = t.r.cancel(mul(A, f), add(mul(d, B), r), B, match)
            total = change_value(t, hi, add(mul(d, B), r), both)
            proof = b.ap(b.law("divDiff", d, mul(d, B), r), lo, total)
            return b.ded(proof, h.formula, k.formula)

        book.add(f"remainder{i}", VARS, proof)
    return book


def exclude(t, den, fact, k, changes, goal):
    """Recheck 0 < f-k*d < d by proving both inequalities."""
    b = t.b
    d, f = fact.formula.args
    subs = assignments(changes)
    diff = expand(DEN, subs)
    cert = remainder(expand(polynomial(f), subs), diff, k)
    if cert is None:
        raise ValueError("unsound cell exclusion")
    rem, over = cert
    r = natural(rem)
    rem[()] -= 1
    over[()] -= 1
    u, v = natural(rem), natural(over)
    positive = t.gap(ZERO, r, u)
    # d+1=mn and mn=1+R+1+v by expansion on this entire cell.
    lower = add(r, succ(v))
    product = den.formula.args[1]
    exact = equivalent(t, product, succ(lower), changes)
    eqn = b.mp(b.chain(den, exact), b.law("inject", d, lower))
    smaller = t.gap(r, d, v, eqn)
    if k:
        q = numeral(k)
        term = mul(d, q)
        low = t.pack(d, term, q, b.refl(term))
        before = equivalent(t, add(f, q), add(mul(product, q), r), changes)
        known = b.same("+", b.same("*", b.sym(den), b.refl(q)), b.refl(r))
        reduce = t.r.cancel(f, add(term, r), q, before, known)
        full = change_value(t, fact, add(term, r), reduce)
        result = b.ap(b.law("divDiff", d, term, r), low, full)
    else:
        result = change_value(t, fact, r, equivalent(t, f, r, changes))
    bad = b.ap(b.law("noSmall", d, r), positive, smaller, result)
    return b.explosion(bad, b.law("nonzero", ZERO), goal)


def completeness(book, hyp, pairs, rows, branches):
    goal = answer(pairs)

    def proof(b, m, n, d):
        t = Theory(b)
        h = b.hyp(hyp)
        pos = b.and_elim(h, 0)

        def solve(d, body):
            positive = b.and_elim(body, 0)
            both = b.and_elim(body, 1)
            den, original = b.and_elim(both, 0), b.and_elim(both, 1)
            facts = {0: original}

            def walk(plan, params, changes):
                args = plan.args
                if plan.op == "point":
                    a, c, q = args
                    index = pairs.index((a, c))
                    first = equivalent(t, m, numeral(a), changes)
                    second = equivalent(t, n, numeral(c), changes)
                    return alternative(
                        b, goal, index, len(pairs), b.and_intro(first, second)
                    )
                if plan.op == "zero":
                    z = equivalent(t, mul(m, n), ONE, changes)
                    same = b.mp(b.chain(den, z), b.law("inject", d, ZERO))
                    bad = t.change(positive, b.refl(ZERO), same)
                    return b.explosion(bad, b.law("irreflexive", ZERO), goal)
                if plan.op == "reject":
                    i, k = args
                    if i not in facts:
                        facts[i] = b.ap(b.law(f"remainder{i}", m, n, d), den, original)
                    return exclude(t, den, facts[i], k, changes, goal)
                if plan.op != "cut":
                    raise ValueError("unknown tree action")
                i, head, tail = args

                def more(k, e):
                    nxt = list(params)
                    nxt[i] = k
                    return walk(tail, nxt, changes + [e])

                return t.cover(
                    params[i], lambda e: walk(head, params, changes + [e]), more
                )

            def side(i, j, e):
                return t.open_gap(
                    b.and_elim(pos, i), lambda k, f: walk(branches[i], [k, j], [e, f])
                )

            return t.compare(
                m, n, lambda j, e: side(0, j, e), lambda j, e: side(1, j, e)
            )

        result = b.eliminate(rename(b, b.and_elim(h, 1)), solve)
        return b.deduct(hyp, result)

    book.add("exhaustive", VARS, proof, distinct=DV)
    return book


def sufficient(book, hyp, solutions):
    pairs = [item[:2] for item in solutions]
    goal = answer(pairs)

    def proof(b, m, n, d):
        t = Theory(b)
        h = b.hyp(goal)

        def accept(f, item):
            a, c, q = item
            u = numeral(a * c - 1)
            x, y = b.and_elim(f, 0), b.and_elim(f, 1)
            pos = b.and_intro(
                t.gap(ZERO, m, numeral(a - 1), x), t.gap(ZERO, n, numeral(c - 1), y)
            )
            p = t.gap(ZERO, u, numeral(a * c - 2))
            g = t.r.bridge(succ(u), mul(m, n), b.sym(b.same("*", x, y)))
            expr = hyp.args[1].args[1].args[1].args[1].args[1]
            e = t.r.bridge(expr, mul(u, numeral(q)), rewrite(t, expr, [y]))
            ok = t.pack(u, expr, numeral(q), e)
            z = t.witness(hyp.args[1], u, b.and_intro(p, b.and_intro(g, ok)))
            return b.and_intro(pos, z)

        def visit(f, rem):
            if len(rem) == 1:
                return accept(f, rem[0])
            return b.split(f, lambda p: accept(p, rem[0]), lambda q: visit(q, rem[1:]))

        return b.deduct(goal, visit(h, solutions))

    book.add("instances", VARS, proof, distinct=DV)
    return book


def prove(book, rows, branches, data):
    used = {p.args[0] for q in branches for p in q.terminals() if p.op == "reject"}
    reductions(book, rows, used)
    hyp = problem(data["exponent"], data["constant"])
    solutions = data["solutions"]
    pairs = [t[:2] for t in solutions]
    goal = statement(data["exponent"], data["constant"], pairs)
    completeness(book, hyp, pairs, rows, branches)
    sufficient(book, hyp, solutions)

    def proof(b, m, n, d):
        return b.gen(
            b.iff_intro(b.law("exhaustive", m, n, d), b.law("instances", m, n, d)), m, n
        )

    book.add("pairs", VARS, proof, expected=goal, distinct=DV)
    return goal


def run(out, exponent=3, constant=1, cap=6, verbose=False):
    from .fit import record, sha

    out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    rows, branches, info = search(exponent, constant, cap)
    print(info["solutions"], info["leaves"], flush=True)
    record(out / "search.json", info)
    book = small_lemma(congruence(library(verbose)))
    goal = prove(book, rows, branches, info)
    file = book.write(out / "proofs.mm")
    summary = dict(
        goal=str(goal),
        search=info,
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
    p.add_argument("--exponent", type=int, default=3)
    p.add_argument("--constant", type=int, default=1)
    p.add_argument("--cap", type=int, default=6)
    p.add_argument("--verbose", action="store_true")
    a = p.parse_args()
    run(a.out, a.exponent, a.constant, a.cap, a.verbose)
