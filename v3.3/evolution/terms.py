"""Typed first-order terms. Variables are integers. Symbols have no semantics.

An application (k, x, y, ...) has constructor index k. Negative integers
are rigid variables of the theorem being proved. Nonnegative integers are
fresh schematic variables of the rules, never target parameters.
"""

from dataclasses import dataclass
from functools import lru_cache
from itertools import product

from .ledger import freeze, key


def terms(t):
    yield t
    if isinstance(t, tuple):
        for u in t[1:]:
            yield from terms(u)


def leaves(t):
    if isinstance(t, int):
        yield t
    else:
        for u in t[1:]:
            yield from leaves(u)


def size(t):
    if isinstance(t, int):
        return 1
    return 1 + sum(map(size, t[1:]))


def depth(t):
    if isinstance(t, int):
        return 0
    return 1 + max((depth(x) for x in t[1:]), default=0)


def shift(t, n):
    if isinstance(t, int):
        return t + n
    if not n or len(t) == 1:
        return t
    return (t[0], *(shift(x, n) for x in t[1:]))


def replace(t, ids):
    if isinstance(t, int):
        return ids[t]
    if len(t) == 1:
        return t
    return (t[0], *(replace(x, ids) for x in t[1:]))


def rigid(t):
    if isinstance(t, int):
        return -1 - t
    return (t[0], *map(rigid, t[1:]))


def deref(t, env):
    while isinstance(t, int) and t >= 0 and t in env:
        t = env[t]
    return t


def subst(t, env):
    t = deref(t, env)
    if isinstance(t, int) or len(t) == 1:
        return t
    return (t[0], *(subst(x, env) for x in t[1:]))


def occurs(i, t, env):
    t = deref(t, env)
    if isinstance(t, int):
        return i == t
    return any(occurs(i, u, env) for u in t[1:])


def kind(t, types, outputs, public=()):
    if isinstance(t, tuple):
        return outputs[t[0]]
    return types[t] if t >= 0 else public[-1 - t]


def unify(a, b, env, types, outputs, public=()):
    """Mutates env. Failed results must be discarded."""
    stack = [(a, b)]
    while stack:
        x, y = stack.pop()
        x = deref(x, env)
        y = deref(y, env)
        if x == y:
            continue
        if isinstance(x, tuple) and isinstance(y, tuple):
            if x[0] != y[0] or len(x) != len(y):
                return False
            stack.extend(zip(x[1:], y[1:]))
            continue
        if not isinstance(x, int) or x < 0:
            x, y = y, x
        if not isinstance(x, int) or x < 0:
            return False
        if types[x] != kind(y, types, outputs, public):
            return False
        if isinstance(y, tuple) and occurs(x, y, env):
            return False
        env[x] = y
    return True


def distinct(pairs, env, allowed=None):
    """Return all required pairs, or None on a clash.

    In backward mode only already rigid pairs need to belong to the target.
    A still schematic variable can be realized by a fresh local dummy.
    """
    required = set()
    if not pairs:
        return required
    cache = {}
    for x, y in pairs:
        for v in (x, y):
            if v not in cache:
                cache[v] = set(leaves(subst(v, env)))
        left, right = cache[x], cache[y]
        if left & right:
            return None
        for a, b in product(left, right):
            k = (a, b) if a < b else (b, a)
            if allowed is not None and k[1] < 0 and k not in allowed:
                return None
            required.add(k)
    return required


@dataclass(frozen=True, slots=True)
class Clause:
    goal: object
    premises: tuple
    sorts: tuple
    dv: tuple = ()

    @property
    def expressions(self):
        return (self.goal, *self.premises)

    def public(self):
        return self.goal, self.premises, self.sorts, self.dv

    @classmethod
    def read(cls, row):
        if len(row) != 4:
            raise ValueError("a public clause has exactly four fields")
        return cls(*freeze(row))

    def words(self):
        return sum(map(size, self.expressions))

    def tag(self):
        # Clauses in the public pools have already been normalized. Group
        # variants with stronger distinctness for conservative deduplication.
        return key((self.goal, self.premises, self.sorts))

    def exact(self):
        return key(self.public())

    def as_goal(self):
        return Clause(
            rigid(self.goal),
            tuple(map(rigid, self.premises)),
            self.sorts,
            tuple(sorted((-1 - b, -1 - a) for a, b in self.dv)),
        )

    def shifted(self, n):
        if not n:
            return self
        return Clause(
            shift(self.goal, n),
            tuple(shift(t, n) for t in self.premises),
            self.sorts,
            tuple((x + n, y + n) for x, y in self.dv),
        )


def pattern(t, ids, sorts):
    """An orderable code independent of the names of local parameters."""
    if isinstance(t, int):
        return (-1, ids.setdefault(t, len(ids)), sorts[t])
    return (t[0], *(pattern(x, ids, sorts) for x in t[1:]))


def normalize(goal, premises, sorts, pairs=()):
    """Canonicalize even if two premises introduce interchangeable variables.

    Return the public rule and the index map for the original premises.
    Ties are explored, so a permutation does not change a public problem.
    The generator limits the number of open slots before calling this.
    """
    unique = tuple(dict.fromkeys(premises))
    ids = {}
    for x in leaves(goal):
        ids.setdefault(x, len(ids))

    def walk(rem, idx):
        if not rem:
            needed = tuple(
                sorted({tuple(sorted((idx[a], idx[b]))) for a, b in pairs if a in idx and b in idx})
            )
            return ((), needed), idx, ()
        best = None
        items = []
        for i, t in enumerate(rem):
            new = idx.copy()
            code = pattern(t, new, sorts)
            if best is None or code < best:
                items.clear()
                best = code
            if code == best:
                items.append((i, new))
        chosen = None
        for i, new in items:
            (tail, dv), mapped, order = walk(rem[:i] + rem[i + 1 :], new)
            result = (((best, *tail), dv), mapped, (rem[i], *order))
            if chosen is None or result[0] < chosen[0]:
                chosen = result
        return chosen

    (_, needed), indices, order = walk(unique, ids)
    public = Clause(
        replace(goal, indices),
        tuple(replace(x, indices) for x in order),
        tuple(sorts[v] for v in indices),
        needed,
    )
    where = {p: i for i, p in enumerate(order)}
    return public, tuple(where[p] for p in premises)


@lru_cache(maxsize=16384)
def normalize_clause(q):
    return normalize(*q.public())[0]


def alpha_shape(q, outputs):
    """Diagnostic only. Replace symbols and sorts with local first-use IDs."""
    symbols = {}
    sorts = {}

    def visit(t):
        if isinstance(t, int):
            return (-1, t, sorts.setdefault(q.sorts[t], len(sorts)))
        op = t[0]
        return (
            symbols.setdefault(op, len(symbols)),
            sorts.setdefault(outputs[op], len(sorts)),
            *(visit(x) for x in t[1:]),
        )

    return key(tuple(visit(t) for t in q.expressions))
