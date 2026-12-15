"""Proof-producing interpreter for trees from sectors.py.

Each interior cell gives a small, separately compiled implication.
The variables a,b denote the original point; c,d are local coordinates.
The target only refers to a,b. This keeps depth out of the PA terms.
"""

from .book import ZERO, add, eq, lt, succ, conj
from .bounds import rewrite, gap
from .lifts import split
from .positive import natural, contradiction
from .ring import numeral
from .sectors import CHILD, choice, substitute
from .theory import Theory


def sides(coeff, x, y):
    items = [
        (),
        (x.op,),
        (y.op,),
        (x.op, x.op),
        tuple(sorted((x.op, y.op))),
        (y.op, y.op),
    ]
    # An absent coordinate can be the PA zero term. Its coefficients vanish.
    p = {w: v for w, v in zip(items, coeff, strict=True) if v}
    return tuple(natural(q) for q in split(p))


def bounds(x, y, lo, hi):
    lower = conj(
        *(
            lt(numeral(i - 1), v) if i else lt(ZERO, succ(v))
            for i, v in zip(lo, (x, y), strict=True)
        )
    )
    upper = conj(*(lt(v, numeral(i + 1)) for i, v in zip(hi, (x, y), strict=True)))
    return conj(lower, upper)


def enter(t, control, lo, callback):
    b = t.b
    lower = b.and_elim(control, 0)

    def open_one(i, callback):
        def case(w, h):
            v = h.formula.args[0]
            return callback(w, t.r.bridge(v, add(numeral(lo[i]), w), h))

        if lo[i]:
            return t.open_gap(b.and_elim(lower, i), case)
        # The parameter itself is a valid gap from 0.
        v = b.and_elim(lower, i).formula.args[1].args[0]
        return callback(v, b.refl(v))

    return open_one(0, lambda x, h: open_one(1, lambda y, p: callback(x, y, [h, p])))


def transport(t, h, target, changes):
    """From A=B and A'-B'=X-Y after substitution derive X=Y."""
    b = t.b
    a, c = h.formula.args
    x, y = target.args
    f = b.chain(b.sym(rewrite(t, a, changes)), h, rewrite(t, c, changes))
    return t.r.cancel(x, y, f.formula.args[0], b.same("+", b.refl(x), f))


def active(s):
    return [i for i in (0, 1) if s[7 + i] or s[10 + i]]


def coords(s, hi, x, y):
    def value(i):
        j = 6 + 3 * i
        c = hi[i] - s[j]
        parts = {(): c}
        if s[j + 1]:
            parts[(x.op,)] = s[j + 1]
        if s[j + 2]:
            parts[(y.op,)] = s[j + 2]
        return natural(parts)

    return value(0), value(1)


def bad_upper(t, upper, which, relation, goal):
    b = t.b
    h = b.and_elim(upper, which)
    return t.open_gap(
        h,
        lambda w, f: contradiction(
            t, [b.chain(f, b.same("+", relation, b.refl(succ(w))))], goal, degree=0
        ),
    )


def branch(t, action, x, y, run):
    b = t.b
    if action == 0:
        return t.cover(x, lambda e: run(0, ZERO, y, e), lambda k, e: run(1, k, y, e))
    if action == 1:
        return t.cover(y, lambda e: run(0, x, ZERO, e), lambda k, e: run(1, x, k, e))
    if action != 2:
        raise ValueError("unknown split")
    return t.trichotomy(
        x,
        y,
        lambda p: run(0, x, ZERO, b.sym(p)),
        lambda h: t.open_gap(h, lambda k, e: run(2, x, k, e)),
        lambda h: t.open_gap(h, lambda k, e: run(1, k, y, e)),
    )


def compile_tree(book, tag, plan, hi, target, at_point):
    """Return a function applying the proved tree to a root equation and box."""
    memo = {}

    def prove(node):
        if node.action < 0:
            return
        if (
            node.action >= 3
            or choice(node.s) not in (-1, node.action)
            or len(node.sub) != len(CHILD[node.action])
        ):
            raise ValueError("invalid branch")
        for child, k in zip(node.sub, CHILD[node.action], strict=True):
            if substitute(node.s, k) != child.s:
                raise ValueError("wrong cell map")
            prove(child)

        def proof(b, m, n, *args):
            t = Theory(b)
            axes = [ZERO, ZERO]
            for i, v in zip(active(node.s), args, strict=True):
                axes[i] = v
            x, y = axes
            goal = target(m, n)
            upper = b.hyp(bounds(m, n, (0, 0), hi).args[1])
            original = coords(node.s, hi, x, y)
            facts = [b.hyp(eq(v, w)) for v, w in zip((m, n), original, strict=True)]
            quadratic = b.hyp(eq(*sides(node.s[:6], x, y)))

            def go(i, u, v, h):
                return apply(t, node.sub[i], upper, facts, quadratic, [h], u, v)

            result = branch(t, node.action, x, y, go)
            if result.formula != goal:
                raise ValueError("wrong conclusion in cell")
            return b.ded(
                result,
                upper.formula,
                facts[0].formula,
                facts[1].formula,
                quadratic.formula,
            )

        name = f"{tag}Cell{len(memo)}"
        args = ("a", "b", *["cd"[i] for i in active(node.s)])
        book.add(name, args, proof)
        memo[id(node)] = name

    def apply(t, node, upper, facts, quadratic, changes, x, y):
        b = t.b
        m, n = (h.formula.args[0] for h in facts)
        goal = target(m, n)
        if node.action < 0 and choice(node.s) != node.action:
            raise ValueError("incorrect terminal declaration")
        if node.action == -3:
            return contradiction(
                t,
                [
                    t.change(
                        quadratic,
                        *(rewrite(t, w, changes) for w in quadratic.formula.args),
                    )
                ],
                goal,
                degree=0,
            )
        if node.action >= 0:
            # Use the child lemma's exact term order. Substituting a fresh
            # witness for c need not preserve lexicographic monomial order.
            rule = b.law(memo[id(node)], m, n, *[(x, y)[i] for i in active(node.s)])
            px, rest = rule.formula.args[1].args
            py, rest = rest.args
            current = (px.args[1], py.args[1])
            rel = rest.args[0]
        else:
            current = coords(node.s, hi, x, y)

        def identity(i):
            e = facts[i]
            u, v = e.formula.args
            return t.r.bridge(u, current[i], e, rewrite(t, v, changes))

        if node.action == -4:
            i = 0 if node.s[6] < 0 else 1
            return bad_upper(t, upper, i, identity(i), goal)
        gx, gy = identity(0), identity(1)
        if node.action == -2:
            xy = (hi[0] - node.s[6], hi[1] - node.s[9])
            return at_point(t, xy, goal, [gx, gy])
        q = transport(t, quadratic, rel, changes)
        return b.ap(rule, upper, gx, gy, q)

    prove(plan)

    def root(t, control, quadratic, lo):
        b = t.b
        facts = [b.refl(h.args[0]) for h in control.formula.args[1].args]
        return enter(
            t,
            control,
            lo,
            lambda x, y, changes: apply(
                t, plan, b.and_elim(control, 1), facts, quadratic, changes, x, y
            ),
        )

    return root


def point_upper(t, xy, goal, changes):
    return gap(t, *goal.args, changes)
