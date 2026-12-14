"""Proof-producing polynomial normalizer, including counterexamples to greedy search."""

from collections import Counter
from dataclasses import dataclass, field

from .algebra import canonical, expanded, target
from .terms import advance, inverse, parts


class Exhausted(Exception):
    pass


@dataclass
class Plan:
    budget: int
    limit: int
    actions: list = field(default_factory=list)
    used: int = 0

    def charge(self):
        if self.used >= self.budget:
            raise Exhausted
        self.used += 1

    def local(self, term, action, offset, path):
        self.charge()
        try:
            term = advance(term, action, self.limit)
        except ValueError as exc:
            raise Exhausted from exc
        path.append(action + 10 * offset)
        return term


def flatten(t, op):
    if t[0] != op:
        return [t]
    x, y = parts(t)
    return flatten(x, op) + flatten(y, op)


def associate(plan, term, offset, path):
    # Rotate a single block into a right comb, not its factors.
    op = term[0]
    items = []
    while term[0] == op:
        x, y = parts(term)
        if x[0] == op:
            term = plan.local(term, 2 if op == "+" else 4, offset, path)
        else:
            items.append(x)
            term = y
            offset += 1 + len(x)
    return items + [term]


def swap_adjacent(plan, items, j, op, offset):
    # X+(Y+R) -> (X+Y)+R -> (Y+X)+R -> Y+(X+R), analogously for *.
    i = offset + sum(1 + len(t) for t in items[:j])
    if j + 2 == len(items):
        codes = [int(op == "*")]
    else:
        codes = [3, 10, 2] if op == "+" else [5, 11, 4]
    for code in codes:
        plan.charge()
        plan.actions.append(10 * i + code)
    items[j], items[j + 1] = items[j + 1], items[j]


def rearrange(plan, left, right, offset, op):
    order = [expanded(t) for t in right]
    for j, key in enumerate(order):
        if expanded(left[j]) == key:
            continue
        k = next(i for i in range(j + 1, len(left)) if expanded(left[i]) == key)
        for i in range(k - 1, j - 1, -1):
            swap_adjacent(plan, left, i, op, offset)


def right_associate(plan, a, b, offset):
    op = a[0]
    left = associate(plan, a, offset, plan.actions)
    reverse = []
    right = associate(plan, b, offset, reverse)
    rearrange(plan, left, right, offset, op)
    pos = offset
    for j, (x, y) in enumerate(zip(left, right, strict=True)):
        connect(plan, x, y, pos + int(j + 1 < len(left)))
        pos += len(y) + 1
    plan.actions.extend(map(inverse, reversed(reverse)))


def expand_one(t):
    if len(t) == 1:
        return None
    x, y = parts(t)
    if t[0] == "*":
        if x[0] == "+":
            return 8
        if y[0] == "+":
            return 6
    a = expand_one(x)
    if a is not None:
        return a + 10
    b = expand_one(y)
    if b is not None:
        return b + 10 * (1 + len(x))
    return None


def full(plan, t, offset):
    while (code := expand_one(t)) is not None:
        t = plan.local(t, code, offset, plan.actions)
    v = canonical(expanded(t))
    if t != v:
        right_associate(plan, t, v, offset)


def connect(plan, a, b, offset=0):
    if a == b:
        return
    if expanded(a) != expanded(b):
        raise ValueError("incompatible endpoints")
    op = a[0]
    if op == b[0] and op in "+*":
        x, y = parts(a)
        u, v = parts(b)
        if (
            x != y
            and u != v
            and expanded(x) == expanded(v)
            and expanded(y) == expanded(u)
            and (x == v or y == u or expanded(x) != expanded(u))
        ):
            plan.charge()
            plan.actions.append(10 * offset + int(op == "*"))
            x, y = y, x
        if expanded(x) == expanded(u) and expanded(y) == expanded(v):
            connect(plan, x, u, offset + 1)
            connect(plan, y, v, offset + 1 + len(u))
            return
        if Counter(map(expanded, flatten(a, op))) == Counter(
            map(expanded, flatten(b, op))
        ):
            right_associate(plan, a, b, offset)
            return
    # Fallback to distributive normal forms. Charge rewrites on both sides.
    full(plan, a, offset)
    start = len(plan.actions)
    full(plan, b, offset)
    plan.actions[start:] = list(map(inverse, reversed(plan.actions[start:])))


def solve(q, budget, limit, local=True):
    goal = target(q)
    plan = Plan(budget, limit)
    try:
        if local:
            connect(plan, q.start, goal)
        else:
            full(plan, q.start, 0)
            n = len(plan.actions)
            full(plan, goal, 0)
            plan.actions[n:] = list(map(inverse, reversed(plan.actions[n:])))
        if len(plan.actions) != plan.used:
            raise ValueError("unaccounted action")
        t = q.start
        for code in plan.actions:
            # A local expansion must fit inside the *whole* expression as well.
            if code % 10 in (6, 8):
                try:
                    t = advance(t, code, limit)
                except ValueError:
                    raise Exhausted from None
            else:
                t = advance(t, code, limit)
        if t != goal or not q.done(t):
            raise ValueError("normalization produced the wrong result")
        path = plan.actions
    except Exhausted:
        path = None
    return {"path": path, "expanded": plan.used, "edges": plan.used, "recognized": True}
