"""Bit masks for necessary variable-sharing conditions, without naming any operator."""

from collections import defaultdict

from evolution.terms import leaves, terms


def locations(tree, at=(), depth=4):
    yield at, tree
    if depth and not isinstance(tree, int):
        for k, u in enumerate(tree[1:]):
            yield from locations(u, (*at, k), depth - 1)


class Shared:
    """Necessary, never sufficient, conditions for closing a hole from visible facts.

    A rigid subterm bound to a rule variable appearing in some premise must
    be a subterm of a given fact. Two rigid subterms bound to the same rule
    variable must coincide. Flexible or deeper positions are left untouched.
    """

    def __init__(self, entries):
        need = defaultdict(int)
        same = defaultdict(int)
        for j, d in enumerate(entries):
            exposed = {i for p in d.q.premises for i in leaves(p)}
            ids = {}
            bit = 1 << j
            for path, t in locations(d.q.goal):
                if not isinstance(t, int):
                    continue
                if t in exposed:
                    need[path] |= bit
                if t in ids:
                    same[ids[t], path] |= bit
                else:
                    ids[t] = path
        self.need = dict(need)
        self.same = dict(same)
        self.paths = {path for two in same for path in two} | set(need)

    def visible(self, rule):
        return frozenset(t for p in rule.premises for t in terms(p))

    def allow(self, term, facts, candidates):
        if not candidates:
            return 0
        values = {}
        for path, t in locations(term):
            if path not in self.paths:
                continue
            if any(x >= 0 for x in leaves(t)):
                continue
            values[path] = t
            if t not in facts:
                candidates &= ~self.need.get(path, 0)
                if not candidates:
                    return 0
        for (left, right), mask in self.same.items():
            if (
                candidates & mask
                and left in values
                and right in values
                and values[left] != values[right]
            ):
                candidates &= ~mask
        return candidates
