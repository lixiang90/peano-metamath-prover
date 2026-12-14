"""Construct a sum a piece at a time, distributing only across a needed cut.

A sub-polynomial guides a split, but every move must still be a legal PA+
rewrite in the original bounded expression. Both sides share one budget.
"""

from collections import Counter
from dataclasses import dataclass

from .algebra import combine, divide, expanded, target
from .normalize import Exhausted, Plan, flatten
from .regroup import same_bag, transform
from .terms import advance, inverse, parts


@dataclass(frozen=True)
class Order:
    expose_first: bool = False
    left_first: bool = False
    from_right: bool = False
    last_factor: bool = False


ORDERS = {
    "cut": Order(),
    "peel": Order(left_first=True, from_right=True, last_factor=True),
    "left": Order(left_first=True, from_right=True),
    "factor": Order(expose_first=True),
    "stage": Order(expose_first=True, from_right=True),
}


@dataclass
class CutPlan(Plan):
    order: Order = Order()


def poly(t):
    return Counter(expanded(t))


def expose(p, t, offset):
    """Make the top operation a sum, exposing just one distributive split."""
    if t[0] == "+":
        return t
    x, y = parts(t)
    choices = []
    for side, (a, b) in enumerate(((x, y), (y, x))):
        if len(expanded(a)) > 1:
            direction = -1 if p.order.from_right else 1
            choices.append((a[0] != "+", direction * len(b), direction * side))
    if not choices:
        raise ValueError("cannot split a single monomial")
    if min(choices)[2] == 0:
        x = expose(p, x, offset + 1)
        return p.local("*" + x + y, 8, offset, p.actions)
    y = expose(p, y, offset + 1 + len(x))
    return p.local("*" + x + y, 6, offset, p.actions)


def select(p, t, wanted, offset):
    """Prove t = chosen + rest. Retain entire products wherever possible."""
    if not wanted:
        raise ValueError("empty cut")
    if poly(t) == wanted:
        return t
    x, y = parts(t)
    if t[0] == "*":
        directions = [(0, (x, y)), (1, (y, x))]
        if p.order.last_factor:
            directions.reverse()
        for i, (a, b) in directions:
            if len(expanded(b)) == 1:
                continue
            try:
                small = divide(wanted, poly(a))
            except ValueError:
                continue
            if "" in small or not small <= poly(b):
                continue
            u = select(p, b, small, offset + (1 if i else 1 + len(a)))
            if i:
                return p.local("*" + u + a, 8, offset, p.actions)
            return p.local("*" + a + u, 6, offset, p.actions)
        return select(p, expose(p, t, offset), wanted, offset)
    # Prefer whole operands over splitting monomials across both sides.
    a, b = poly(x), poly(y)
    if wanted <= a:
        u = select(p, x, wanted, offset + 1)
        result = "+" + u + y
        return result if a == wanted else p.local(result, 2, offset, p.actions)
    if wanted <= b:
        u = select(p, y, wanted, offset + 1 + len(x))
        result = p.local("+" + x + u, 0, offset, p.actions)
        return result if b == wanted else p.local(result, 2, offset, p.actions)
    if p.order.from_right:
        left = a if a <= wanted else wanted - b
    else:
        left = wanted - b if b <= wanted else wanted & a
    right = wanted - left
    u = select(p, x, left, offset + 1)
    v = select(p, y, right, offset + 1 + len(u))
    result = "+" + u + v
    if left == a:
        return p.local(result, 3, offset, p.actions)
    if right == b:
        result = p.local(result, 0, offset, p.actions)
        return p.local(result, 3, offset, p.actions)
    # (A+X)+(B+Y) -> (A+B)+(X+Y), without flattening A, B, X or Y.
    j = 1 + len(parts(u)[0])
    for code in (2, 10 * j + 3, 10 * (j + 1), 10 * j + 2, 3):
        result = p.local(result, code, offset, p.actions)
    return result


def reverse_from(p, i):
    p.actions[i:] = list(map(inverse, reversed(p.actions[i:])))


def children(p, a, b, offset):
    x, y = parts(a)
    u, v = parts(b)
    if expanded(x) != expanded(u) or expanded(y) != expanded(v):
        raise ValueError("split changed a polynomial")
    # First shrink a child if this frees space for a larger expansion.
    if len(v) - len(y) < len(u) - len(x):
        connect(p, y, v, offset + 1 + len(x))
        connect(p, x, u, offset + 1)
    else:
        connect(p, x, u, offset + 1)
        connect(p, y, v, offset + 1 + len(u))


def factor_out(p, a, b, offset):
    """Factor the same operand out of both summands before recursing."""
    x, y = parts(b)
    xs = flatten(x, "*")
    ys = flatten(y, "*")
    if min(len(xs), len(ys)) < 2:
        return False
    for f in parts(a):
        if f not in xs or f not in ys:
            continue
        xs.remove(f)
        ys.remove(f)
        w = "+" + combine("*", xs) + combine("*", ys)
        step = []
        z = p.local("*" + f + w, 6, offset, step)
        connect(p, a, "*" + f + w, offset)
        p.actions.extend(step)
        children(p, z, b, offset)
        return True
    return False


def connect(p, a, b, offset=0):
    if a == b:
        return
    if expanded(a) != expanded(b):
        raise ValueError("inconsistent goal")
    if a[0] == b[0]:
        x, y = parts(a)
        u, v = parts(b)
        if expanded(x) == expanded(u) and expanded(y) == expanded(v):
            return children(p, a, b, offset)
        if expanded(x) == expanded(v) and expanded(y) == expanded(u):
            a = p.local(a, int(a[0] == "*"), offset, p.actions)
            return children(p, a, b, offset)
        if same_bag(a, b):
            return transform(p, a, b, offset)
    if p.order.expose_first and a[0] == "*" and b[0] == "+":
        if factor_out(p, a, b, offset):
            return
        a = expose(p, a, offset)
        mark = len(p.actions)
        connect(p, b, a, offset)
        reverse_from(p, mark)
        return
    if b[0] != "+":
        if a[0] != "+":
            a = expose(p, a, offset)
        mark = len(p.actions)
        connect(p, b, a, offset)
        reverse_from(p, mark)
        return
    u, v = parts(b)
    if p.order.left_first or len(expanded(u)) <= len(expanded(v)):
        a = select(p, a, poly(u), offset)
    else:
        a = select(p, a, poly(v), offset)
        a = p.local(a, 0, offset, p.actions)
    children(p, a, b, offset)


def solve(q, budget, limit, method="cut", *, end=None):
    if end is None:
        end = target(q)
    elif not q.done(end) or expanded(q.start) != expanded(end):
        raise ValueError("candidate must witness the original statement")
    p = CutPlan(budget, limit, order=ORDERS[method])
    try:
        if max(len(q.start), len(end)) > limit:
            raise Exhausted
        connect(p, q.start, end)
        if p.used != len(p.actions):
            raise ValueError("unaccounted move")
        t = q.start
        for j, action in enumerate(p.actions, 1):
            try:
                t = advance(t, action, limit)
            except ValueError:
                if action % 10 not in (6, 8):
                    raise
                advance(t, action, 2 * limit + 1)
                raise Exhausted from None
            if q.done(t):
                return dict(path=p.actions[:j], expanded=p.used, edges=p.used)
        if t != end:
            raise ValueError("incomplete cut")
        return dict(path=p.actions, expanded=p.used, edges=p.used)
    except Exhausted:
        return dict(path=None, expanded=p.used, edges=p.used)
