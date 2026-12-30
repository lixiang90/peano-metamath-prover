"""Public, label-free formula and library features, all available before search.

No rule names, seed, position, proof, generator mode or accept/reject outcome.
A possible syntactic match is only a feature. It makes no logical assertion.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from math import log1p

import numpy as np

from .core import Claim, head, rename, size, tokens
from .records import key


def subtrees(t):
    yield t
    if isinstance(t, tuple):
        for child in t[1:]:
            yield from subtrees(child)


def fit(pattern, tree, fields, substitutions):
    if isinstance(pattern, tuple):
        if not isinstance(tree, tuple) or len(pattern) != len(tree):
            return False
        return all(fit(a, b, fields, substitutions) for a, b in zip(pattern, tree))
    if pattern in fields:
        return substitutions.setdefault(pattern, tree) == tree
    return pattern == tree


def height(t):
    return 0 if not isinstance(t, tuple) else 1 + max(map(height, t[1:]), default=-1)


def anonymous(q):
    """Hash an operator- and variable-renaming invariant syntax tree."""
    kinds = dict(q.types)
    ids = defaultdict(dict)

    def visit(t):
        h = head(t)
        k = ("v", kinds[h]) if h in kinds else ("o", len(t) - 1 if isinstance(t, tuple) else 0)
        marker = (k, ids[k].setdefault(h, len(ids[k])))
        if not isinstance(t, tuple):
            return marker
        return marker, tuple(visit(x) for x in t[1:])

    return key([visit(t) for t in (q.goal, *q.facts)])


def undirected(q):
    """Conservative split key. Never use this weaker relation for proof replay."""
    if q.facts or not isinstance(q.goal, tuple) or len(q.goal) != 3:
        return q.identity()
    h, a, b = q.goal
    return min(q.identity(), Claim((h, b, a), (), q.types, q.distinct).canonical()[0].identity())


def sides(q):
    if isinstance(q.goal, tuple) and len(q.goal) == 3:
        return q.goal[1:]
    return q.goal, q.goal


class Surface:
    """Incidence of candidate patterns in this pool and in active anchors."""

    def __init__(self, anchors, pool):
        self.claims = [Claim.read(row["q"]) for row in pool]
        self.observations = defaultdict(int)
        self.roots = defaultdict(list)
        self.terms = Counter()
        self.freq = Counter()
        self.left = Counter()
        self.right = Counter()
        self.anchors = defaultdict(list)
        self.root_forms = Counter()
        for q in anchors:
            for v in tokens(q.goal):
                if v not in dict(q.types):
                    self.freq[v] += 1
            for x, y in (sides(q), sides(q)[::-1]):
                if head(x) not in dict(q.types) and set(dict(q.types)) <= set(tokens(x)):
                    self.anchors[head(x)].append((q, x, y))
                    self.root_forms[head(x)] += 1
        self.rules = len(anchors)
        for j, q in enumerate(self.claims):
            left, right = sides(q)
            self.left.update(tokens(left))
            self.right.update(tokens(right))
            for t in (*subtrees(left), *subtrees(right)):
                self.terms[t] += 1
                self.observations[t] |= 1 << j
        for term in self.terms:
            self.roots[head(term)].append(term)
        self.count = len(pool)
        self.volume = sum(self.terms.values())
        self.reach = lru_cache(maxsize=2048)(self._reach)
        self.existing = lru_cache(maxsize=2048)(self._existing)

    @classmethod
    def public(cls, agenda, pool):
        labels = {row[0] for rows in agenda.anchor.values() for row in rows}
        return cls([agenda.tools.lib.rules_as_claims[n] for n in sorted(labels)], pool)

    def _existing(self, t):
        edges = set()
        for q, x, y in self.anchors.get(head(t), ()):
            env = {}
            if fit(x, t, dict(q.types), env):
                edges.add(rename(y, env))
        return frozenset(edges)

    def _reach(self, x, y, types):
        fields = dict(types)
        unique = 0
        total = 0
        novel = 0
        both = 0
        links = 0
        grow = 0
        shrink = 0
        destinations = set()
        mask = 0
        usable = head(x) not in fields and set(fields) <= set(tokens(x))
        if usable:
            for t in self.roots.get(head(x), ()):
                env = {}
                if not fit(x, t, fields, env):
                    continue
                target = rename(y, env)
                if t == target:
                    continue
                destinations.add(target)
                unique += 1
                total += self.terms[t]
                mask |= self.observations[t]
                novel += int(target not in self.existing(t))
                if target in self.terms:
                    both += 1
                    links += (self.observations[t] & self.observations[target]).bit_count()
                grow += int(size(t) < size(target))
                shrink += int(size(t) > size(target))
        n = max(1, unique)
        return (
            int(usable),
            log1p(unique),
            log1p(len(destinations)),
            log1p(total),
            unique / max(1, len(self.terms)),
            total / max(1, self.volume),
            log1p(mask.bit_count()),
            mask.bit_count() / max(1, self.count),
            novel / n,
            both / n,
            log1p(links),
            shrink / n,
            grow / n,
            len(destinations) / n,
        ), mask

    def branch(self, x, y, q):
        atoms = Counter(tokens(x))
        public = set(dict(q.types))
        vars_here = public & atoms.keys()
        other = set(tokens(y))
        repeats = sum(k - 1 for s, k in atoms.items() if s in public)
        incoming = self.existing(x)
        metrics, mask = self.reach(x, y, q.types)
        local = (
            size(x),
            height(x),
            len(vars_here),
            len(atoms),
            repeats,
            len(public - vars_here),
            len(vars_here - other),
            int(head(x) in public),
            int(head(x) == head(y)),
            int(x in set(subtrees(y))),
            int(y in incoming),
            log1p(len(incoming)),
            log1p(self.root_forms[head(x)]),
            log1p(self.freq[head(x)]),
            log1p(self.terms[x]),
            int(set(atoms) <= other),
            sum(v not in public for v in atoms),
        )
        return (*local, *metrics), mask

    def feature(self, q):
        a, b = sides(q)
        fa, ma = self.branch(a, b, q)
        fb, mb = self.branch(b, a, q)
        symbols = Counter(tokens(q.goal))
        types = dict(q.types)
        var = set(types)
        nodes = []
        vocab = {}
        at = 0

        def visit(t, side, depth, slot, parent):
            nonlocal at
            at += 1
            h = head(t)
            children = t[1:] if isinstance(t, tuple) else ()
            family = ("v", types[h]) if h in var else ("o", len(children))
            found = vocab.setdefault(family, {})
            rank = found.setdefault(h, len(found))
            nodes.append(
                (
                    int(h in var),
                    len(children),
                    rank,
                    side,
                    depth,
                    slot,
                    at / q.words(),
                    size(t),
                    height(t),
                    symbols[h],
                    int(h == parent),
                    log1p(self.freq[h]),
                    log1p(self.root_forms[h]),
                    log1p(self.left[h]),
                    log1p(self.right[h]),
                    log1p(self.terms[t]),
                    log1p(len(self.existing(t))),
                    int(t in ta),
                    int(t in tb),
                )
            )
            for j, c in enumerate(children, 1):
                visit(c, side, depth + 1, j, h)

        ta, tb = set(subtrees(a)), set(subtrees(b))
        visit(a, -1, 0, 0, None)
        visit(b, 1, 0, 0, None)
        count = max(1, self.count)
        meta = (
            q.words(),
            len(types),
            len(q.distinct),
            len(q.facts),
            len(symbols),
            len(ta & tb),
            len(ta | tb),
            abs(size(a) - size(b)),
            abs(height(a) - height(b)),
            int(Counter(tokens(a)) == Counter(tokens(b))),
            int(set(tokens(a)) & var == set(tokens(b)) & var),
            (ma | mb).bit_count() / count,
            (ma & mb).bit_count() / count,
            log1p(self.rules),
        )
        # Explicit invariant summaries plus orientation-sensitive features.
        union = tuple(max(x, y) for x, y in zip(fa, fb))
        return (*meta, *fa, *fb, *union), nodes

    def matrix(self):
        if not self.claims:
            raise ValueError("empty candidate pool")
        try:
            vectors, trees = zip(*(self.feature(q) for q in self.claims))
        finally:
            self.existing.cache_clear()
            self.reach.cache_clear()
        x = np.asarray(vectors, dtype=np.float32)
        z = np.zeros((len(vectors), max(map(len, trees)), len(trees[0][0])), dtype=np.float32)
        mask = np.zeros(z.shape[:2], dtype=bool)
        for j, t in enumerate(trees):
            z[j, : len(t)] = t
            mask[j, : len(t)] = True
        return x, z, mask
