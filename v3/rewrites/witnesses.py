"""Choose an expression for a witness before any proof search.

All variants are derived from the public polynomial.  Feature extraction
uses no moves, probes of a solver, trial proofs, or data partition labels.
"""

from collections import Counter, defaultdict
from functools import lru_cache

from .algebra import canonical, expanded, target, witness
from .cut import solve
from .terms import KINDS, ends, parts

OPTIONS = ("stage", "factor", "peel")
LIMIT = 95


def flat(q):
    return len(q.start) == 2 * sum(map(len, expanded(q.start))) - 1


def plan_first(q, budget):
    # A completely distributed input with enough room for a linear-size proof.
    return budget >= max(48, len(q.start)) and flat(q)


@lru_cache(maxsize=32768)
def ordered(t):
    if len(t) == 1:
        return (t,)
    x, y = map(ordered, parts(t))
    if t[0] == "+":
        return x + y
    return tuple(a + b for a in x for b in y)


def render(q, w):
    if q.kind == "divides":
        return "*" + q.target + w
    return ("*" if q.kind == "square" else "+") + w + w


def destinations(q):
    first = target(q)
    yield first
    if q.kind == "equal":
        return
    seen = {first}
    poly = witness(q)
    position = {s: q.start.index(s) for s in set("".join(poly))}
    last = {s: -q.start.rindex(s) for s in position}
    count = Counter(q.start)
    forms = [poly, tuple(m[::-1] for m in poly)]
    for key in (
        position.__getitem__,
        last.__getitem__,
        lambda s: (-count[s], position[s]),
    ):
        form = tuple("".join(sorted(m, key=key)) for m in poly)
        forms.extend((form, tuple(m[::-1] for m in form)))
    for row in forms:
        for order in (row, row[::-1]):
            end = render(q, canonical(order))
            if end not in seen and len(end) <= LIMIT:
                seen.add(end)
                yield end


@lru_cache(maxsize=32768)
def stats(t):
    """Ordered monomial lists, visible subtrees, and depths of leaves."""
    terms = ordered(t)
    nested = Counter(t[i:j] for i, j in enumerate(ends(t)) if j > i + 1)
    leaves = defaultdict(list)

    def visit(t, depth, turn):
        if len(t) == 1:
            leaves[t].append((depth, turn))
            return
        x, y = parts(t)
        visit(x, depth + 1, turn)
        visit(y, depth + 1, turn + 1)

    visit(t, 0, 0)
    return terms, nested, leaves


def correspond(src, dst):
    positions = defaultdict(list)
    for i, s in reversed(list(enumerate(src))):
        positions[s].append(i)
    order = [positions[x].pop() for x in dst]
    lengths = [abs(i - j) for i, j in enumerate(order)]
    return [
        sum(n == 0 for n in lengths),
        sum(lengths),
        max(lengths),
        sum(i > j for i, j in zip(order, order[1:])),
        sum(i > j for k, i in enumerate(order) for j in order[k + 1 :]),
        int(order[0] == 0),
        int(order[-1] == len(order) - 1),
    ]


def unaligned(a, b):
    """Product order before quotienting by commutativity."""

    def key(x):
        return "".join(sorted(x))

    left, right = map(lambda r: list(map(key, r)), (a, b))
    ix = correspond(left, right)
    slots = defaultdict(list)
    for x in reversed(a):
        slots[key(x)].append(x)
    local = []
    for y in b:
        x = slots[key(y)].pop()
        prefix = 0
        for i, j in zip(x, y):
            if i != j:
                break
            prefix += 1
        local.append([int(x == y), prefix, len(y), len(set(y))] + correspond(x, y))
    return ix + [sum(col) for col in zip(*local)] + [max(col) for col in zip(*local)]


def features(q, end):
    a, left, u = stats(q.start)
    b, right, v = stats(end)
    common = left & right
    local = unaligned(a, b)
    leaf = []
    for s in sorted(u):
        x, y = u[s], v[s]
        leaf.append(
            [
                abs(len(x) - len(y)),
                abs(x[0][0] - y[0][0]),
                abs(x[0][1] - y[0][1]),
                max(i[0] for i in x),
                max(i[0] for i in y),
                sum(i[0] for i in y),
                sum(i[1] for i in y),
            ]
        )
    match = [sum(col) for col in zip(*leaf)] + [max(col) for col in zip(*leaf)]
    return (
        [int(q.kind == k) for k in KINDS]
        + [
            len(q.start),
            len(end),
            len(q.target),
            len(a),
            len(set(a)),
            len(u),
            q.start.count("+"),
            end.count("+"),
            len(left),
            len(right),
            int(q.start[0] == end[0]),
            len(common),
            sum(common.values()),
            sum(len(t) * n for t, n in common.items()),
            max(map(len, common), default=0),
        ]
        + local
        + match
    )


def estimate(q, end):
    """Nonlearned proxy favoring common subtrees and similar product order."""
    a, left, _ = stats(q.start)
    b, right, _ = stats(end)
    common = left & right
    f = unaligned(a, b)
    return (
        -f[11]
        - 1.5 * f[8]
        + 0.12 * f[12]
        + 0.5 * f[1]
        - sum(common.values())
        + 0.04 * len(end)
    )


def proposals(q):
    return [(end, features(q, end)) for end in destinations(q)]


def execute(q, budget, end, method):
    result = solve(q, budget, LIMIT, method, end=end)
    return dict(result, branch=method, destination=end)


def similar(q, budget, method="stage"):
    end = min(destinations(q), key=lambda w: estimate(q, w))
    return execute(q, budget, end, method)
