"""Lower bounds on proof length in the ten-law rewrite calculus.

These bounds refer to all possible positive terms, without the 95-symbol
limit. They make no assertion about minimum length in unrestricted PA+.
An instance is analyzed from the visible statement, not the search output.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import prod

from .algebra import witness
from .terms import Question, moves, parts
from .witnesses import ordered


def growth(base, required):
    """How many doublings are necessary to reach a lower bound?"""
    if required <= base:
        return 0
    if base < 1:
        raise ValueError("the variables must be preserved")
    return ((required - 1) // base).bit_length()


def distributions(q, poly):
    """A distribution can only increase the multiplicity of a leaf, at most twofold."""
    before = Counter(v for v in q.start if v.isalpha())
    if q.kind == "equal":
        low = high = Counter(v for v in q.target if v.isalpha())
        op = q.target[0]
    else:
        # An unknown positive expression contains each variable at least
        # as often as any one monomial and at most as often as its expansion.
        lower = Counter()
        upper = Counter()
        for word in poly:
            atoms = Counter(word)
            lower |= atoms
            upper += atoms
        fixed = Counter(v for v in q.target if v.isalpha())
        low = lower + (fixed if q.kind == "divides" else lower)
        high = upper + (fixed if q.kind == "divides" else upper)
        op = "+" if q.kind == "even" else "*"
    if before.keys() != low.keys() or low.keys() != high.keys():
        raise ValueError("inconsistent variables")
    expand = max(
        [
            int(q.start[0] == "*" and op == "+"),
            *(growth(before[v], low[v]) for v in before),
        ]
    )
    contract = max(
        [
            int(q.start[0] == "+" and op == "*"),
            *(growth(high[v], before[v]) for v in before),
        ]
    )
    return expand, contract


def rank(mat, mod):
    """Exact Gaussian elimination over a prime field."""
    basis = {}
    for vec in mat:
        row = [v % mod for v in vec]
        for i in range(len(row)):
            n = row[i]
            if not n:
                continue
            if i not in basis:
                inv = pow(n, -1, mod)
                basis[i] = [inv * v % mod for v in row]
                break
            row = [(x - n * y) % mod for x, y in zip(row, basis[i], strict=True)]
    return len(basis)


def moments(words, alphabet, values, mod, *, second=True):
    """Total weight, counts of letters, and counts of *ordered* pairs in each word."""
    n = len(alphabet)
    index = {v: i for i, v in enumerate(alphabet)}
    mass = 0
    body = [0] * n
    pairs = [[0] * n for _ in range(n)] if second else []
    for word in words:
        indices = [index[v] for v in word]
        weight = prod(values[i] for i in indices) % mod
        if weight:
            mass += weight
            for j, col in enumerate(indices):
                body[col] += weight
                if second:
                    for row in indices[:j]:
                        pairs[row][col] += weight
    return mass % mod, [x % mod for x in body], pairs


def swaps(q, poly):
    """A multiplication swap changes the matrix of ordered pairs by rank <= 2.

    In context the update is a scalar multiple of u v^T - v u^T. Every other
    rule preserves the multiset of ordered product words. On a square in
    characteristic two, both unknown copies' internal terms cancel. When
    proving divisibility, evaluate where the weight of the divisor is zero,
    which similarly eliminates unknown internal order in the quotient.
    """
    alphabet = sorted(set(q.start) - set("+*"))
    n = len(alphabet)
    ones = (1,) * n
    if q.kind == "equal":
        settings = [(65537, ones), (65537, tuple(range(2, n + 2)))]
    else:
        settings = [(2, ones)]
        if q.kind == "divides":
            settings.extend((2, tuple(int(i != j) for i in range(n))) for j in range(n))
    best = 0
    for p, values in settings:
        if q.kind == "divides":
            mass, a, target = moments(ordered(q.target), alphabet, values, p)
            if mass:
                continue
            scalar, b, _ = moments(poly, alphabet, values, p, second=False)
        elif q.kind == "square":
            scalar = 0
            _, a, _ = moments(poly, alphabet, values, p, second=False)
            b = a
            target = [[0] * n for _ in range(n)]
        elif q.kind == "even":
            scalar = 0
            a = b = [0] * n
            target = [[0] * n for _ in range(n)]
        else:
            scalar = 1
            a = b = [0] * n
            _, _, target = moments(ordered(q.target), alphabet, values, p)
        _, _, start = moments(ordered(q.start), alphabet, values, p)
        diff = [
            [start[i][j] - scalar * target[i][j] - a[i] * b[j] for j in range(n)]
            for i in range(n)
        ]
        dimension = rank(diff, p)
        if dimension % 2:
            raise ValueError("not an alternating difference")
        best = max(best, dimension // 2)
    return best


def joined(a, b):
    word = a[0] + b[0]
    return word, tuple(sorted((*a[1], *b[1], "".join(sorted(word)))))


@lru_cache(maxsize=16384)
def products(t):
    """Project every expanded monomial to its ordered multiplicative tree."""
    if len(t) == 1:
        return ((t, ()),)
    a, b = map(products, parts(t))
    if t[0] == "+":
        return a + b
    return tuple(joined(x, y) for x, y in product(a, b))


def projection(t):
    """Erase all products and unary nodes, retaining the tree of linear summands."""
    if len(t) == 1:
        return t, ()
    if t[0] == "*":
        return "", ()
    a, b = map(projection, parts(t))
    if not a[0] or not b[0]:
        return a if a[0] else b
    return joined(a, b)


def edges(word):
    return Counter(zip("^" + word, word + "$", strict=True))


def distance(a, b):
    """A rotation changes one cluster. An adjacent block swap cuts at most three edges."""
    rotations = (Counter(a[1]) - Counter(b[1])).total()
    broken = (edges(a[0]) - edges(b[0])).total()
    return rotations, (broken + 2) // 3


def product_distance(a, b):
    # Any path gives a bijection between the expanded occurrences. Minimize
    # for each occurrence separately, relaxing the requirement of a bijection.
    def group(rows):
        d = defaultdict(set)
        for row in rows:
            d["".join(sorted(row[0]))].add(row)
        return d

    x, y = group(products(a)), group(products(b))
    bound = [0, 0]
    if x.keys() != y.keys():
        raise ValueError("different polynomials")
    for word in x:
        for left, right in ((x[word], y[word]), (y[word], x[word])):
            for source in left - right:
                for i, costs in enumerate(
                    zip(*(distance(source, t) for t in right), strict=True)
                ):
                    bound[i] = max(bound[i], min(costs))
    return bound


def even_pair(t):
    """Copies of one witness give identical pairs of projected product trees."""
    per_term = defaultdict(list)
    for row in products(t):
        per_term["".join(sorted(row[0]))].append(row)
    rotations = swaps = 0
    for rows in per_term.values():
        if len(rows) % 2:
            raise ValueError("odd multiplicity")
        for i, source in enumerate(rows):
            # Two occurrences may be changed by the same rewrite. Hence a
            # proof of cost k can pay at most 2k along the two projections.
            others = [distance(source, row) for j, row in enumerate(rows) if i != j]
            rotations = max(rotations, (min(r for r, _ in others) + 1) // 2)
            swaps = max(swaps, (min(c for _, c in others) + 1) // 2)
    return rotations, swaps


def required_clusters(word):
    return (word,) if len(word) > 1 else ()


def product_split(q, poly):
    """Project every monomial to the required factor/quotient split.

    For a square the two factors have the same polynomial. For divisibility
    one entire factor is public, including the order of its products.
    """
    right = set(poly)
    fixed = q.kind == "divides"
    if fixed:
        left = [("".join(sorted(word)), word, cs) for word, cs in products(q.target)]
    else:
        left = [(w, None, required_clusters(w)) for w in right]
    options = defaultdict(list)
    for x, prefix, clusters in left:
        for y in right:
            word = "".join(sorted(x + y))
            needed = Counter((*clusters, *required_clusters(y), word))
            options[word].append((x, prefix, needed))
    rot = swap = 0
    for word, cs in set(products(q.start)):
        choices = options["".join(sorted(word))]
        if not choices:
            raise ValueError("unknown factorization")
        before = Counter(cs)
        rot = max(rot, min((need - before).total() for _, _, need in choices))
        if not any(
            (
                word.startswith(prefix)
                if prefix is not None
                else "".join(sorted(word[: len(x)])) == x
            )
            for x, prefix, _ in choices
        ):
            swap = 1
    return rot, swap


def lower(q):
    poly = witness(q)
    forward, backward = distributions(q, poly)
    comm = swaps(q, poly)
    add_rot = add_swap = mul_rot = 0
    if q.kind == "equal":
        mul_rot, edge = product_distance(q.start, q.target)
        add_rot, add_swap = distance(projection(q.start), projection(q.target))
    elif q.kind == "even":
        mul_rot, edge = even_pair(q.start)
    else:
        mul_rot, edge = product_split(q, poly)
    comm = max(comm, edge)
    return dict(
        add_swap=add_swap,
        add_rotation=add_rot,
        mul_swap=comm,
        mul_rotation=mul_rot,
        expand=forward,
        factor=backward,
    )


def counts(path):
    stats = Counter(x % 10 for x in path)
    return dict(
        add_swap=stats[0],
        add_rotation=stats[2] + stats[3],
        mul_swap=stats[1],
        mul_rotation=stats[4] + stats[5],
        expand=stats[6] + stats[8],
        factor=stats[7] + stats[9],
    )


def validate(required, path):
    actual = counts(path)
    if any(v > actual[k] for k, v in required.items()):
        raise ValueError("witness contradicts a claimed bound")
    return sum(required.values())


def strengthened(q):
    """Every nonempty proof starts with one of these moves, even without a size cap."""
    if q.done(q.start):
        return 0
    original = sum(lower(q).values())
    candidates = moves(q.start, 2 * len(q.start) + 3)
    best = None
    for _, t in candidates:
        r = Question(q.kind, t, q.target)
        bound = 0 if r.done(t) else max(1, sum(lower(r).values()))
        if 1 + bound <= original:
            return original
        if best is None or bound < best:
            best = bound
    if best is None:
        raise ValueError("no moves for a nonterminal expression")
    return max(original, 1 + best)
