"""An optional library access rule for a proved, possibly very large, shelf.

Select the next unresolved goal using only the original rules. Extra rules
remain indexed, but are not allowed to dominate the priority of a subgoal
merely by being available. Every attempted unification is still charged.
"""

from .terms import leaves, size


class Access:
    def __init__(self, kind):
        if kind not in ("finish", "rigid", "smaller", "local", "index"):
            raise ValueError("bad access policy")
        self.kind = kind

    def candidates(self, term, mask):
        # Exactly grounded relative to the problem parameters. A new rule
        # cannot change old variable assignments on this branch.
        if self.kind in ("rigid", "smaller") and any(x >= 0 for x in leaves(term)):
            return 0
        if self.kind == "local" and isinstance(term, int):
            return 0
        return mask

    def admit(self, turn, pending):
        kind = self.kind
        if kind == "index":
            return True
        depth = len(turn.address)
        added = [t for pos, t in pending if pos[:depth] == turn.address]
        if not added:
            return True
        if kind in ("finish", "rigid"):
            return False
        before = {x for x in leaves(turn.term) if x >= 0}
        if any(x >= 0 and x not in before for t in added for x in leaves(t)):
            return False
        if kind == "local":
            return len(added) <= 1
        return sum(map(size, added)) < size(turn.term)
