"""Typed anti-unification of two machine-derived rules.

Neither the proof programs nor their actions occur in the input. The
returned clause has the two originals as instances but need not be true.
"""

from collections import defaultdict

from .match import subsumes
from .mutation import change
from .terms import kind, leaves, normalize, terms


def separated(q, left, right):
    a, b = set(leaves(left)), set(leaves(right))
    if not a or not b:
        return False
    return all((min(x, y), max(x, y)) in q.dv for x in a for y in b)


def common(g, first, second):
    # Variables of the two inputs are local to their respective statements.
    # Their pair identifies a disagreement, never global variable identity.
    if len(first.premises) != len(second.premises):
        return None
    sorts = []
    addresses = {}

    def visit(x, y):
        if isinstance(x, tuple) and isinstance(y, tuple) and x[0] == y[0]:
            return (x[0], *(visit(a, b) for a, b in zip(x[1:], y[1:], strict=True)))
        pair = x, y
        if pair not in addresses:
            t = kind(x, first.sorts, g.outputs)
            if t != kind(y, second.sorts, g.outputs) or g.sorts[t] is None:
                raise TypeError("incompatible root sorts")
            addresses[pair] = len(sorts)
            sorts.append(t)
        return addresses[pair]

    try:
        terms = [visit(x, y) for x, y in zip(first.expressions, second.expressions, strict=True)]
    except TypeError:
        return None
    pairs = list(addresses)
    dv = set()
    if first.dv and second.dv:
        for j, (x, y) in enumerate(pairs):
            for i, (u, v) in enumerate(pairs[:j]):
                if separated(first, u, x) and separated(second, v, y):
                    dv.add((i, j))
    q, _ = normalize(terms[0], terms[1:], sorts, dv)
    if q.goal in q.premises:
        return None
    if any(subsumes(q, t, g.outputs) is None for t in (first, second)):
        raise ValueError("lost generalization instance")
    if any(subsumes(t, q, g.outputs) is not None for t in (first, second)):
        return None
    return q


def shared(a, b):
    if isinstance(a, int) or isinstance(b, int) or a[0] != b[0]:
        return 0
    return 1 + sum(shared(x, y) for x, y in zip(a[1:], b[1:], strict=True))


def similarity(a, b):
    return sum(shared(x, y) for x, y in zip(a.expressions, b.expressions, strict=True))


def signature(g, q):
    return (
        q.goal[0] if isinstance(q.goal, tuple) else -1,
        tuple(kind(x, q.sorts, g.outputs) for x in q.expressions),
    )


def in_partition(q, part):
    """All variants of the same public anchor remain on one side."""
    if part is None:
        return True
    if part not in ("train", "test"):
        raise ValueError("unknown partition")
    return (int(q.tag()[:2], 16) % 4 == 0) == (part == "test")


def contractions(g, q):
    """Replace a subtree, everywhere, by one of its proper descendants of equal sort."""

    def eligible():
        for expr in q.expressions:
            for old in terms(expr):
                if isinstance(old, int) or g.forms[old[0]].label is None:
                    continue
                for new in terms(old):
                    if new != old and kind(new, q.sorts, g.outputs) == g.outputs[old[0]]:
                        yield old, new

    return tuple(dict.fromkeys(eligible()))


class Questions:
    def __init__(self, g, rows, partition=None):
        self.g = g
        self.rows = rows
        self.index = defaultdict(list)
        self.anchors = [i for i, q in enumerate(rows) if in_partition(q, partition)]
        for i in self.anchors:
            self.index[signature(g, rows[i])].append(i)

    def draw(self, i, mode, rng, neighbors=8):
        base = self.rows[i]
        if mode == "common":
            pool = self.index[signature(self.g, base)]
            if len(pool) < 2:
                return None
            sample = [j for j in rng.sample(pool, min(neighbors + 1, len(pool))) if j != i][:neighbors]
            j = max(sample, key=lambda k: similarity(base, self.rows[k]))
            guess = common(self.g, base, self.rows[j])
            if guess is None:
                return None
            return guess, dict(left=i, right=j)
        if mode == "erase":
            if not base.premises:
                return None
            j = rng.randrange(len(base.premises))
            guess, _ = normalize(
                base.goal, base.premises[:j] + base.premises[j + 1 :], base.sorts, base.dv
            )
            if guess.goal in guess.premises or subsumes(base, guess, self.g.outputs) is not None:
                return None
            return guess, dict(left=i, removed=j)
        if mode == "contract":
            options = contractions(self.g, base)
            if not options:
                return None
            j = rng.randrange(len(options))
            old, new = options[j]
            changed = [change(x, old, new) for x in base.expressions]
            guess, _ = normalize(changed[0], changed[1:], base.sorts, base.dv)
            if guess.goal in guess.premises or subsumes(base, guess, self.g.outputs) is not None:
                return None
            return guess, dict(left=i, contracted=j)
        if mode == "abstract":
            # The intervention is defined on a statement only. Keep no
            # trajectory here. Historical novelty is checked on all parents.
            options = list(
                dict.fromkeys(
                    t
                    for e in base.expressions
                    for t in terms(e)
                    if not isinstance(t, int) and t != base.goal and self.g.forms[t[0]].label is not None
                )
            )
            if not options:
                return None
            j = rng.randrange(len(options))
            old = options[j]
            replacements = [change(x, old, len(base.sorts)) for x in base.expressions]
            types = (*base.sorts, self.g.outputs[old[0]])
            guess, _ = normalize(replacements[0], replacements[1:], types, base.dv)
            if guess.goal in guess.premises or subsumes(base, guess, self.g.outputs) is not None:
                return None
            return guess, dict(left=i, replaced=j)
        raise ValueError(mode)


def replay_question(g, items, meta):
    how = meta["edit"]
    i = how["left"]
    mode = meta["mode"]
    if mode == "common":
        return common(g, items[i], items[how["right"]])

    class Fixed:
        def randrange(self, n):
            value = how.get("removed", how.get("replaced", how.get("contracted")))
            if not 0 <= value < n:
                raise ValueError("altered edit")
            return value

    # No pair sampling is needed during verification.
    sampler = object.__new__(Questions)
    sampler.rows = items
    sampler.g = g
    return sampler.draw(i, mode, Fixed())[0]
