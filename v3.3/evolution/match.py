"""Directional subsumption and a lossless typed index for rule applications."""

from collections import defaultdict

from .terms import kind, leaves


def shape(t):
    return t[0] if isinstance(t, tuple) else None


def path_symbols(t, depth=2, prefix=()):
    if isinstance(t, int):
        return
    yield prefix, t[0]
    if depth:
        for i, s in enumerate(t[1:]):
            yield from path_symbols(s, depth - 1, (*prefix, i))


class Heads:
    """Bit-set discrimination net over rigid constructors below a typed root."""

    def __init__(self, outputs, depth=2):
        self.outputs = outputs
        self.depth = depth
        self.types = defaultdict(int)
        self.known = defaultdict(int)
        self.feature = defaultdict(int)

    def add(self, i, t, sorts):
        mask = 1 << i
        self.types[kind(t, sorts, self.outputs)] |= mask
        for path, node in path_symbols(t, self.depth):
            self.known[path] |= mask
            self.feature[path, node] |= mask

    def mask(self, t, sorts, public=()):
        possible = self.types.get(kind(t, sorts, self.outputs, public), 0)
        if isinstance(t, int):
            return possible
        for path, node in path_symbols(t, self.depth):
            possible &= ~self.known.get(path, 0) | self.feature.get((path, node), 0)
            if not possible:
                break
        return possible


def bits(x):
    while x:
        bit = x & -x
        yield bit.bit_length() - 1
        x -= bit


def choose(rng, x):
    """An unbiased bit even for large sparse rule libraries."""
    n = x.bit_count()
    if not n:
        raise ValueError("no candidate")
    if n == 1:
        return x.bit_length() - 1
    want = rng.randrange(n)
    if n > 40:
        base = 0
        while x.bit_length() > 32:
            step = x.bit_length() // 2
            low = x & ((1 << step) - 1)
            count = low.bit_count()
            if want < count:
                x = low
            else:
                want -= count
                x >>= step
                base += step
    else:
        base = 0
    for _ in range(want):
        x &= x - 1
    return base + (x & -x).bit_length() - 1


def match(src, dst, env, sorts, public, outputs):
    """Match one pattern to an already rigid tree. Discard env on failure."""
    if isinstance(src, int):
        if src in env:
            return env[src] == dst
        if sorts[src] != kind(dst, public, outputs):
            return False
        env[src] = dst
        return True
    if not isinstance(dst, tuple) or src[0] != dst[0] or len(src) != len(dst):
        return False
    for i in range(1, len(src)):
        if not match(src[i], dst[i], env, sorts, public, outputs):
            return False
    return True


def disjoint(rule, env, target):
    for i, j in rule.dv:
        if i not in env or j not in env:
            continue
        for x in leaves(env[i]):
            for y in leaves(env[j]):
                if x == y or (min(x, y), max(x, y)) not in target.dv:
                    return False
    return True


def subsumes(rule, target, outputs):
    """Return one map from all premises to given facts, or None."""
    if rule.premises and not target.premises:
        return None
    env = {}
    if not match(rule.goal, target.goal, env, rule.sorts, target.sorts, outputs):
        return None

    def go(i, e):
        if i == len(rule.premises):
            return () if disjoint(rule, e, target) else None
        src = rule.premises[i]
        for k, t in enumerate(target.premises):
            nxt = e.copy()
            if match(src, t, nxt, rule.sorts, target.sorts, outputs):
                rest = go(i + 1, nxt)
                if rest is not None:
                    return (-1 - k, *rest)
        return None

    return go(0, env)


class Table:
    def __init__(self, g, clauses=None):
        self.outputs = g.outputs
        self.clauses = []
        self.index = Heads(g.outputs)
        if clauses is None:
            clauses = [r.statement for r in g.blueprints]
        for q in clauses:
            self.add(q)

    def add(self, q):
        self.index.add(len(self.clauses), q.goal, q.sorts)
        self.clauses.append(q)

    def direct(self, q, allowed=-1):
        group = allowed & self.index.mask(q.goal, q.sorts)
        for idx in bits(group):
            path = subsumes(self.clauses[idx], q, self.outputs)
            if path is not None:
                return (idx, *path)
        return None
