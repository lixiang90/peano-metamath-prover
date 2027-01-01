"""Test-only crossover of two random proof trees with renamed local assumptions.

Both streams grow independently from the primitive rules. No theorem learned by the
model is accessible to this generator. Rebuild all type constraints from scratch.
"""

from collections import Counter
from random import Random
from evolution.ledger import seed_of
from evolution.synthesis import Frontier, action_count
from .cuts import abstract


def cut_end(path, arities, slot):
    if not 0 <= slot < len(path):
        raise IndexError(slot)
    current = slot
    wanted = 1
    while wanted:
        if current >= len(path):
            raise ValueError("truncated program")
        index = path[current]
        wanted += -1 if index < 0 else arities[index] - 1
        current += 1
    return current


def cross(left, right, arities, slot):
    if not 0 < slot < len(left) or not right or right[0] < 0:
        raise ValueError("a proper edge and a proved branch are required")
    end = cut_end(left, arities, slot)
    rest = left[:slot] + left[end:]
    start = min(0, min(rest))
    branch = tuple(k if k >= 0 else k + start for k in right)
    return (*left[:slot], *branch, *left[end:])


class Graft:
    def __init__(self, g, clauses, seed, limits):
        self.g = g
        self.clauses = clauses
        self.arities = [len(q.premises) for q in clauses]
        self.limits = limits
        self.left = Frontier(g, clauses, seed_of("left", seed), limits, "raw")
        self.right = Frontier(g, clauses, seed_of("right", seed), limits, "raw")
        self.rng = Random(seed)
        self.seen = set()
        self.stats = Counter()

    def advance(self):
        self.stats["draws"] += 1
        self.left.advance()
        self.right.advance()
        if len(self.left.pieces) == self.left.start or len(self.right.pieces) == self.right.start:
            return None
        one = self.rng.randrange(self.left.start, len(self.left.pieces))
        two = self.rng.randrange(self.right.start, len(self.right.pieces))
        a = self.left.pieces[one]
        b = self.right.pieces[two]
        # Replace a proper proved subtree; grafting into an open leaf would
        # reduce the test to ordinary forward chaining.
        possible = [k for k in range(1, len(a.path)) if a.path[k] >= 0]
        if not possible:
            return None
        path = cross(a.path, b.path, self.arities, self.rng.choice(possible))
        if action_count(path) > self.limits.actions:
            self.stats["depth_cap"] += 1
            return None
        d = abstract(self.g, self.clauses, path, self.limits.open, self.limits.scale)
        if d is None or d.q in (a.q, b.q):
            self.stats["incompatible"] += 1
            return None
        if d.q in self.seen or self.left.prior.direct(d.q) is not None:
            self.stats["known"] += 1
            return None
        self.stats["created"] += 1
        self.seen.add(d.q)
        return d
