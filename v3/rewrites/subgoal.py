"""Expose a smaller equality to the policy without altering the proof graph."""

from .algebra import expanded
from .terms import Question, parts


def focus(q, t, scope):
    """Map one visible state to (local goal, absolute prefix offset).

    The witness itself is not fixed in advance. If the two candidate factors
    already have the same polynomial, try to make one look like the other.
    """
    if not scope or len(t) == 1:
        return None
    x, y = parts(t)
    j = 1 + len(x)
    if q.kind == "equal":
        if scope == "witness":
            return None
        offset = 0
        dest = q.target
    elif q.kind == "divides":
        if t[0] != "*":
            return None
        dest = q.target
        if expanded(x) == expanded(dest):
            t, offset = x, 1
        elif expanded(y) == expanded(dest):
            t, offset = y, j
        else:
            return None
    else:
        op = "+" if q.kind == "even" else "*"
        if t[0] != op or expanded(x) != expanded(y):
            return None
        if len(x) >= len(y):
            t, dest, offset = x, y, 1
        else:
            t, dest, offset = y, x, j
    if scope == "all":
        while len(t) > 1 and t != dest and t[0] == dest[0]:
            x, y = parts(t)
            u, v = parts(dest)
            if expanded(x) != expanded(u) or expanded(y) != expanded(v):
                break
            if x != u and (y == v or len(u) - len(x) <= len(v) - len(y)):
                t, dest, offset = x, u, offset + 1
            else:
                t, dest, offset = y, v, offset + 1 + len(x)
    return (Question("equal", t, dest), offset) if offset and t != dest else None
