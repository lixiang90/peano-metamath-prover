"""Binary terms in Polish notation. A move records its node and an oriented law."""

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256

SYMBOLS = "abcdefghijklmnop"
KINDS = ("equal", "divides", "even", "square")
LAWS = (
    "add_comm",
    "mul_comm",
    "add_assoc",
    "add_assoc_rev",
    "mul_assoc",
    "mul_assoc_rev",
    "distribute",
    "factor",
    "distribute_right",
    "factor_right",
)


@lru_cache(maxsize=65536)
def ends(term):
    """The interval [i, ends(term)[i]) is a complete subtree."""
    n = len(term)
    stop = [0] * n
    try:
        for i in range(n - 1, -1, -1):
            if term[i] in "+*":
                stop[i] = stop[stop[i + 1]]
            elif term[i] in SYMBOLS:
                stop[i] = i + 1
            else:
                raise ValueError("invalid token")
        if stop[0] != n:
            raise ValueError("excess tokens")
    except IndexError:
        raise ValueError("incomplete term") from None
    return tuple(stop)


def parts(term):
    if term[0] not in "+*":
        raise ValueError("expected two operands")
    k = ends(term)[1]
    return term[1:k], term[k:]


def pretty(term):
    if len(term) == 1:
        return term
    a, b = parts(term)
    return "(" + pretty(a) + term[0] + pretty(b) + ")"


def inverse(action):
    return action if action % 10 < 2 else action ^ 1


def moves(term, limit=95):
    """All legal single-site rewrites except vacuous commutations."""
    stop = ends(term)
    n = len(term)
    for i, op in enumerate(term):
        if op not in "+*":
            continue
        j = stop[i + 1]
        k = stop[j]
        a = term[i + 1 : j]
        b = term[j:k]
        u, v = term[:i], term[k:]
        ix = 10 * i
        if a != b:
            yield ix + int(op == "*"), term[: i + 1] + b + a + v
        if op == a[0]:
            t = stop[i + 2]
            yield (
                ix + (2 if op == "+" else 4),
                term[: i + 1] + term[i + 2 : t] + op + term[t:],
            )
        if op == b[0]:
            t = stop[j + 1]
            yield ix + (3 if op == "+" else 5), term[: i + 1] + op + a + term[j + 1 :]
        if op == "*":
            if b[0] == "+" and n + len(a) + 1 <= limit:
                t = stop[j + 1]
                yield ix + 6, u + "+*" + a + term[j + 1 : t] + "*" + a + term[t:]
            if a[0] == "+" and n + len(b) + 1 <= limit:
                t = stop[i + 2]
                yield ix + 8, u + "+*" + term[i + 2 : t] + b + "*" + term[t:]
        elif a[0] == b[0] == "*":
            p, q = stop[i + 2], stop[j + 1]
            l1, l2 = term[i + 2 : p], term[j + 1 : q]
            r1, r2 = term[p:j], term[q:k]
            if l1 == l2:
                yield ix + 7, u + "*" + l1 + "+" + r1 + r2 + v
            if r1 == r2:
                yield ix + 9, u + "*+" + l1 + l2 + r1 + v


def advance(term, action, limit=95):
    for code, result in moves(term, limit):
        if code == action:
            return result
    raise ValueError(f"illegal rewrite {action} in {term}")


@dataclass(frozen=True, slots=True)
class Question:
    kind: str
    start: str
    target: str = ""

    def __post_init__(self):
        if self.kind not in KINDS or bool(self.target) != (self.kind in KINDS[:2]):
            raise ValueError("wrong goal or arity")
        ends(self.start)
        if self.target:
            ends(self.target)

    def done(self, term):
        if self.kind == "equal":
            return term == self.target
        if term[0] != ("+" if self.kind == "even" else "*"):
            return False
        a, b = parts(term)
        return a == (self.target if self.kind == "divides" else b)

    def replay(self, path, limit=95):
        t = self.start
        for code in path:
            t = advance(t, code, limit)
        if not self.done(t):
            raise ValueError("goal still open")
        return t

    def key(self):
        # Rename all variables by order of appearance. Equalities with the sides
        # interchanged are also duplicates.
        def ordered(x, y):
            names = {}
            return "".join(
                names.setdefault(c, SYMBOLS[len(names)])
                if c in SYMBOLS and c not in names
                else names.get(c, c)
                for c in x + "|" + y
            )

        u = ordered(self.start, self.target)
        if self.kind == "equal":
            u = min(u, ordered(self.target, self.start))
        return sha256((self.kind + u).encode()).hexdigest()[:32]


def polynomial(term, limit=512):
    """Unordered list of sorted monomials, keeping repetitions."""
    if len(term) == 1:
        return [term]
    x, y = parts(term)
    a, b = polynomial(x, limit), polynomial(y, limit)
    n = len(a) + len(b) if term[0] == "+" else len(a) * len(b)
    if n > limit:
        raise OverflowError("expansion too large")
    if term[0] == "+":
        return a + b
    return ["".join(sorted(i + j)) for i in a for j in b]


def group(term):
    """Coarser than polynomial equality up to arbitrary variable renaming.

    Give each variable the multiset of its occurrences, annotated with the
    multiplicities of the other factors of that monomial. Sort the signatures.
    Any rewrite of any subtree, or variable renaming, preserves this key. A
    collision only blocks more training data. Do not expose these tags to solvers.
    """
    slots = {}
    for monomial in polynomial(term):
        counts = Counter(monomial)
        powers = sorted(counts.values())
        for letter, power in counts.items():
            slots.setdefault(letter, []).append((power, powers))
    return sha256(
        repr(sorted(sorted(xs) for xs in slots.values())).encode()
    ).hexdigest()[:32]
