"""Search accounting shared by every arm, separate from wall and CPU time."""

from collections import Counter


class Exhausted(Exception):
    """Abort the current incomplete attempt without accepting a partial proof."""


class Meter(Counter):
    """One search unit is a recursive query, queue pop or chart node.

    A zero limit leaves the reference prover unchanged. An atomic charge is
    rejected in full if it would exceed the limit. These are work proxies,
    not CPU instructions. The independent verifier is never truncated.
    """

    def __init__(self, limit=0):
        if limit < 0:
            raise ValueError("negative budget")
        super().__init__()
        self.limit = limit
        self.work = 0
        self.closed = False

    def __setitem__(self, key, value):
        delta = value - self[key]
        if delta < 0 or key not in {"queries", "pops", "finite_nodes"}:
            raise ValueError("invalid meter update")
        if self.closed or (self.limit and self.work + delta > self.limit):
            self.closed = True
            raise Exhausted()
        self.work += delta
        super().__setitem__(key, value)
