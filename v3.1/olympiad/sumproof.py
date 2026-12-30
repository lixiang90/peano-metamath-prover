"""Compile a complete separable search tree into PA+, retaining all digits."""

from itertools import combinations

from .book import ZERO, N, eq, lt, conj, add, exists, succ, allof, iff
from .bounds import gap, equivalent, rewrite
from .lifts import split
from .modproof import many, alternative, FALSE
from .norm import dispatch
from .positive import natural, contradiction
from .ring import numeral
from .sumsearch import values
from .theory import Theory


def together(b, items):
    p = items[-1]
    for f in reversed(items[:-1]):
        p = b.and_intro(f, p)
    return p


def part(b, h, i, n):
    for _ in range(i):
        h = b.and_elim(h, 1)
    return h if i == n - 1 else b.and_elim(h, 0)


def region(row, x):
    lo, _, hi = row
    low = lt(numeral(lo - 1), x) if lo else lt(ZERO, succ(x))
    return conj(low, lt(x, numeral(hi + 1)))


def parts(row, x):
    p = {(x.op,) * j: k for j, k in enumerate(row[1]) if k}
    return tuple(natural(q) for q in split(p))


def equation(rows, target, xs):
    sides = [parts(row, x) for row, x in zip(rows, xs, strict=True)]

    def plus(terms):
        return many("+", terms) if terms else ZERO

    a = plus(
        [p for p, q in sides if p != ZERO] + ([numeral(-target)] if target < 0 else [])
    )
    b = plus(
        [q for p, q in sides if q != ZERO] + ([numeral(target)] if target > 0 else [])
    )
    return eq(a, b)


def premise(rows, target, xs):
    return conj(
        many("and", [region(r, x) for r, x in zip(rows, xs, strict=True)]),
        equation(rows, target, xs),
    )


def point(xs, entry):
    return many("and", [eq(x, numeral(i)) for x, i in zip(xs, entry, strict=True)])


def answer(xs, solutions):
    return many("or", [point(xs, p) for p in solutions]) if solutions else FALSE


def bound(row, x, w, upper):
    a, b = parts(row, x)
    v = values(row)
    m = min(v)
    if upper:
        a, b = b, a
        m = -max(v)
    if m < 0:
        a = add(a, numeral(-m))
    if m > 0:
        b = add(b, numeral(m))
    return eq(a, add(b, w))


def table(book, row, idx):
    lo, _, hi = row
    indices = list(range(lo, hi + 1))

    def proof(b, x):
        t = Theory(b)
        limits = b.hyp(region(row, x))
        goal = many("or", [eq(x, numeral(i)) for i in indices])

        def cases(i, w, e):
            k = numeral(i)
            if i > hi:
                return t.open_gap(
                    b.and_elim(limits, 1),
                    lambda v, f: contradiction(
                        t, [b.chain(f, b.same("+", e, b.refl(succ(v))))], goal, degree=0
                    ),
                )

            def head(g):
                result = t.r.bridge(x, k, e, b.same("+", b.refl(k), g))
                return alternative(b, goal, i - lo, len(indices), result)

            def tail(z, g):
                result = t.r.bridge(
                    x, add(numeral(i + 1), z), e, b.same("+", b.refl(k), g)
                )
                return cases(i + 1, z, result)

            return t.cover(w, head, tail)

        if lo:
            f = t.open_gap(
                b.and_elim(limits, 0),
                lambda w, e: cases(lo, w, t.r.bridge(x, add(numeral(lo), w), e)),
            )
        else:
            f = cases(0, x, t.r.prove(x, add(ZERO, x)))
        return b.deduct(limits.formula, f)

    book.add(f"domain{idx}", "a", proof)

    def inequality(upper):
        def proof(b, x, w):
            t = Theory(b)
            limits = b.hyp(region(row, x))
            goal = exists(w, bound(row, x, w, upper))
            choices = b.mp(limits, b.law(f"domain{idx}", x))
            data = values(row)

            def finish(e, i):
                value = data[i - lo]
                v = numeral(max(data) - value if upper else value - min(data))
                match = equivalent(t, *bound(row, x, v, upper).args, [e])
                return t.witness(goal, v, match)

            return b.deduct(limits.formula, dispatch(b, choices, indices, finish))

        return proof

    for upper in (False, True):
        book.add(
            f"table{idx}_{int(upper)}",
            "a x0",
            inequality(upper),
            distinct={("a", "x0")},
        )


def compile_search(book, rows, target, plan, solutions):
    n = len(rows)
    names = tuple(f"x{i}" for i in range(n))
    dv = set(combinations(names, 2))
    if not 1 <= n <= 6:
        raise ValueError("at most six coordinates per certificate")
    for i, row in enumerate(rows):
        table(book, row, i)
    counter = 0

    def compile_cell(cell, fixed):
        nonlocal counter
        i = cell.split
        if type(i) is int:
            indices = list(range(rows[i][0], rows[i][2] + 1))
            if i in dict(fixed) or len(indices) != len(cell.children):
                raise ValueError("bad domain split")
            steps = [
                compile_cell(child, (*fixed, (i, k))) if child.children else None
                for k, child in zip(indices, cell.children, strict=True)
            ]
        else:
            steps = []

        def proof(b, *xs):
            t = Theory(b)
            goal = answer(xs, solutions)
            hyp = premise(rows, target, xs)
            h = b.hyp(hyp)
            constraints = b.and_elim(h, 0)
            shared = b.and_elim(h, 1)
            known = [b.hyp(eq(xs[j], numeral(k))) for j, k in fixed]

            def fact(j):
                return part(b, constraints, j, n)

            def finish(leaf, chosen, equalities):
                if leaf.split == "ok":
                    actual = tuple(dict(chosen)[j] for j in range(n))
                    items = {
                        entry[0]: e for entry, e in zip(chosen, equalities, strict=True)
                    }
                    p = together(b, [items[j] for j in range(n)])
                    return alternative(
                        b, goal, solutions.index(actual), len(solutions), p
                    )
                if leaf.split not in ("low", "high"):
                    raise ValueError("unexpected leaf")
                upper = leaf.split == "high"
                r = t.change(
                    shared, *(rewrite(t, w, equalities) for w in shared.formula.args)
                )

                def add_bounds(z, left):
                    if not left:
                        return contradiction(t, [z], goal, degree=0)
                    j = left[0]
                    fn = b.law(f"table{j}_{int(upper)}", xs[j], b.fresh())
                    return b.eliminate(
                        b.mp(fact(j), fn),
                        lambda w, e: add_bounds(b.same("+", z, e), left[1:]),
                    )

                return add_bounds(r if upper else b.sym(r), leaf.active)

            if steps:

                def branch(e, k):
                    index = k - rows[i][0]
                    name = steps[index]
                    if name:
                        return b.ap(b.law(name, *xs), h, *known, e)
                    return finish(cell.children[index], (*fixed, (i, k)), known + [e])

                membership = b.mp(fact(i), b.law(f"domain{i}", xs[i]))
                result = dispatch(b, membership, indices, branch)
            else:
                result = finish(cell, fixed, known)
            return b.ded(result, hyp, *(p.formula for p in known))

        name = f"sumCase{counter}"
        counter += 1
        book.add(name, names, proof, distinct=dv)
        return name

    label = compile_cell(plan, ())

    def instances(b, *xs):
        t = Theory(b)
        ans = answer(xs, solutions)
        h = b.hyp(ans)
        test = premise(rows, target, xs)

        def accept(p, entry):
            changes = [part(b, p, j, n) for j in range(n)]
            result = []
            for row, x in zip(rows, xs, strict=True):
                region_bounds = region(row, x)
                result.append(
                    b.and_intro(*(gap(t, *q.args, changes) for q in region_bounds.args))
                )
            return b.and_intro(
                together(b, result), equivalent(t, *test.args[1].args, changes)
            )

        proof = (
            dispatch(b, h, solutions, accept)
            if solutions
            else b.explosion(h, b.law("nonzero", ZERO), test)
        )
        return b.gen(b.iff_intro(b.law(label, *xs), b.deduct(ans, proof)), *xs)

    xs = list(map(N, names))
    goal = iff(premise(rows, target, xs), answer(xs, solutions))
    for x in reversed(xs):
        goal = allof(x, goal)
    book.add("sumSolutions", names, instances, expected=goal, distinct=dv)
    return goal
