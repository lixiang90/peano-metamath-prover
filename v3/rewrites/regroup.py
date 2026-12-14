"""A constructive AC comparator that avoids sorting both sides into normal form.

Choose the desired left operand from the actual right operand list, extract it
using rotations and a swap on right turns, then leave the rest as a tree.
The algebraic equality tests are heuristic guidance, never a certificate.
"""

from collections import Counter

from .algebra import expanded, target
from .normalize import Exhausted, Plan, associate, expand_one, flatten
from .terms import advance, inverse, parts


def same_bag(a, b):
    if a[0] != b[0] or a[0] not in "+*":
        return False
    return Counter(map(expanded, flatten(a, a[0]))) == Counter(
        map(expanded, flatten(b, b[0]))
    )


def extract(plan, t, offset, key):
    """Rotate one occurrence to the left, preserving the other operands."""
    op = t[0]
    x, y = parts(t)
    swap = int(op == "*")
    if x[0] != op and expanded(x) == key:
        return t
    if y[0] != op and expanded(y) == key:
        return plan.local(t, swap, offset, plan.actions)
    if x[0] != op or not any(expanded(z) == key for z in flatten(x, op)):
        t = plan.local(t, swap, offset, plan.actions)
        x, y = y, x
    first = extract(plan, x, offset + 1, key)
    return plan.local(op + first + y, 2 + 2 * swap, offset, plan.actions)


def align(plan, a, b, offset):
    op = a[0]
    undo = []
    wanted = associate(plan, b, offset, undo)
    original = offset
    for i, term in enumerate(wanted):
        if i == len(wanted) - 1:
            transform(plan, a, term, offset)
            break
        rearranged = extract(plan, a, offset, expanded(term))
        x, a = parts(rearranged)
        transform(plan, x, term, offset + 1)
        offset += 1 + len(term)
    if any(code // 10 < original for code in undo) or op != b[0]:
        raise ValueError("escaped the current term")
    plan.actions.extend(map(inverse, reversed(undo)))


def distributed(plan, t, offset, path):
    while (code := expand_one(t)) is not None:
        t = plan.local(t, code, offset, path)
    return t


def transform(plan, a, b, offset=0):
    if a == b:
        return
    if expanded(a) != expanded(b):
        raise ValueError("different polynomials")
    if a[0] == b[0] and a[0] in "+*":
        x, y = parts(a)
        u, v = parts(b)
        if (
            x != y
            and u != v
            and expanded(x) == expanded(v)
            and expanded(y) == expanded(u)
            and (x == v or y == u or expanded(x) != expanded(u))
        ):
            plan.local(a, int(a[0] == "*"), offset, plan.actions)
            x, y = y, x
        if expanded(x) == expanded(u) and expanded(y) == expanded(v):
            transform(plan, x, u, offset + 1)
            transform(plan, y, v, offset + 1 + len(u))
            return
        if same_bag(a, b):
            align(plan, a, b, offset)
            return
    undo = []
    x = distributed(plan, a, offset, plan.actions)
    y = distributed(plan, b, offset, undo)
    if (x, y) == (a, b):
        raise ValueError("expanded form is inconsistent")
    transform(plan, x, y, offset)
    plan.actions.extend(map(inverse, reversed(undo)))


def solve(q, budget, limit):
    end = target(q)
    p = Plan(budget, limit)
    answer = None
    try:
        transform(p, q.start, end)
        if len(p.actions) != p.used:
            raise ValueError("unaccounted transformation")
        t = q.start
        for i, code in enumerate(p.actions, 1):
            try:
                t = advance(t, code, limit)
            except ValueError:
                if code % 10 in (6, 8):
                    # Subterm operations may exceed the global term size.
                    advance(t, code, 2 * limit + 1)
                    raise Exhausted from None
                raise
            if q.done(t):
                answer = p.actions[:i]
                break
        if answer is None and q.done(t):
            answer = []
        if answer is None:
            raise ValueError("did not prove the original statement")
    except Exhausted:
        pass
    return {"path": answer, "expanded": p.used, "edges": p.used}
