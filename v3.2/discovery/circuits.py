"""Budgeted composition with all holes discharged by a shared substitution.

The proposals operate on formulas and types only. No interpretation of
mathematical operator names, particular axioms or tactics is used here.
"""

from collections import Counter, defaultdict
from math import log1p

from .core import Game, head
from .graph import Graph, Piece, height, plug
from .records import check_time


class Spent(Exception):
    pass


class Quota(Graph):
    """Same unit in all arms: a request to combine a pair at a chosen slot."""

    def join(self, *args):
        if self.stats["match_attempts"] >= self.quota:
            raise Spent
        return super().join(*args)

    def grow(self, attempts):
        self.quota = attempts
        last = 0
        try:
            while self.stats["match_attempts"] < attempts:
                if self.stats["match_attempts"] - last >= 512:
                    check_time()
                    last = self.stats["match_attempts"]
                self.stats["outer_draws"] += 1
                self.expand()
                if self.stats["outer_draws"] > attempts * 50:
                    raise ValueError("no productive producer-consumer pair")
        except Spent:
            pass
        self.stats["attempts"] = attempts
        for i, p in enumerate(self.stack[self.initial :], start=self.initial):
            q, steps = p.claim.shuffled(p.steps, self.rng)
            yield i, q, steps, p


def compatible_head(t):
    h = head(t)
    return None if isinstance(h, int) else h


class Circuit(Quota):
    """Sample a consumer. Fill all its current inputs from earlier closed nodes.

    The order and the ingredients are random. Constraint propagation is shared
    across slots, so matching one input can drastically change another.
    """

    def __init__(self, lib, seed, weights=None, mode="closed"):
        super().__init__(lib, seed, weights=weights, mode=mode)
        self.by_head = defaultdict(list)
        self.known = []
        self.fresh = defaultdict(list)
        self.new = []
        self.wild = []
        self.qscore = {}
        self.active = []
        self.consuming = [i for i in range(self.initial) if self.stack[i].claim.facts]
        self.calls = Counter()
        self.roots = Counter()
        self.density = Counter()
        self.groups = {}
        self.recalculate = False
        for i in range(self.initial):
            if not self.stack[i].claim.facts:
                self.remember(i)
        self.recalculate = True

    def remember(self, i):
        p = self.stack[i]
        q = p.claim
        h = compatible_head(q.goal)
        if not self.by_head[h]:
            self.recalculate = True
        self.known.append(i)
        self.by_head[h].append(i)
        if i >= self.initial:
            self.new.append(i)
            self.fresh[h].append(i)
        if h is None:
            self.wild.append(i)
        # Short statements with nontrivial proofs can be useful as inputs.
        # The score is only a sampling prior. It does not validate discoveries.
        self.qscore[i] = log1p(len(set(p.steps))) + 0.3 * log1p(p.depth) - 1.05 * log1p(q.words())
        self.groups[i] = (h, p.steps[0], min(8, (q.words() - 1) // 5))
        self.density[self.groups[i]] += 1

    def available(self, term):
        h = compatible_head(term)
        return h is None or self.by_head.get(h) or self.wild

    def select_rule(self):
        if self.recalculate:
            self.active = [
                i
                for i in self.consuming
                if all(self.available(x) for x in self.stack[i].claim.facts)
            ]
            self.recalculate = False
        rng = self.rng
        if not self.active:
            raise ValueError("no active inference")
        if self.weights is not None:
            return rng.choices(self.active, [self.weights[x] for x in self.active])[0]
        if self.mode == "closed" or rng.random() < 0.35:
            return rng.choice(self.active)
        options = rng.choices(self.active, k=4)
        # Prefer consumers with sparse successful offspring, but stop
        # overpaying for an input that repeatedly failed unification.
        return min(options, key=lambda i: self.roots[i] + self.calls[i] * 0.04 + rng.random())

    def pick(self, h, drawn):
        rng = self.rng
        local = self.known if h is None else self.by_head.get(h, ())
        if h is not None and self.wild and (not local or rng.random() < 0.12):
            local = self.wild
        recent = self.new if h is None else self.fresh.get(h, ())
        if not local:
            return
        if recent and rng.random() < 0.6:
            local = recent
        choices = []
        for _ in range(6):
            i = rng.choice(local)
            if i in drawn:
                continue
            if self.mode == "closed" or rng.random() < 0.07:
                return i
            choices.append(i)
        if not choices:
            return
        return max(
            choices,
            key=lambda i: self.qscore[i]
            - 0.38 * log1p(self.density[self.groups[i]])
            + rng.random(),
        )

    def combine(self, i):
        x = self.stack[i]
        refs = []
        rng = self.rng
        while x.claim.facts:
            # Random slot, with an occasional smallest-domain first choice.
            holes = x.claim.facts
            j = rng.randrange(len(holes))
            if len(holes) > 1 and rng.random() < 0.55:
                j = min(
                    range(len(holes)),
                    key=lambda k: len(self.by_head.get(compatible_head(holes[k]), ()))
                    if compatible_head(holes[k]) is not None
                    else len(self.known),
                )
            h = compatible_head(holes[j])
            used = set()
            for _ in range(9):
                if self.stats["match_attempts"] >= self.quota:
                    raise Spent
                k = self.pick(h, used)
                if k is None:
                    if not used:
                        return
                    continue
                used.add(k)
                self.stats["match_attempts"] += 1
                y = self.stack[k]
                z = plug(self.game, x, j, y, limit=6)
                if z is None:
                    continue
                q, steps = z
                if q.words() > 148 or len(steps) > 54:
                    continue
                used_piece = Piece(q, steps, max(x.depth, 1 + y.depth))
                if not q.facts and q.canonical()[0].identity() in self.live:
                    self.stats["repeat_pairs"] += 1
                    continue
                x = used_piece
                refs.append((j, k))
                break
            else:
                return
        if x.depth > 27:
            return
        q = x.claim.canonical()[0]
        if not Game(self.lib, q).complete(x.steps):
            self.stats["unrecoverable"] += 1
            return
        return q.identity(), Piece(x.claim, x.steps, height(x.steps, self.lib.arities), (i, *refs))

    def expand(self):
        i = self.select_rule()
        self.calls[i] += 1
        self.draws[self.base[i]] += 1
        branch = self.combine(i)
        if branch is None:
            self.stats["no_join"] += 1
            return
        sig, new = branch
        self.roots[i] += 1
        self.live.add(sig)
        self.push(new)
        self.remember(len(self.stack) - 1)
        self.uses[self.base[i]] += 1
        self.stats["joined"] += 1


def build(lib, seed, weights, mode):
    if mode == "diverse":
        return Diverse(lib, seed, weights=weights)
    if mode == "reference":
        return Quota(lib, seed, weights=weights, mode="uniform")
    if mode in ("closed", "frontier"):
        return Circuit(lib, seed, weights=weights, mode=mode)
    return Graph(lib, seed, weights=weights, mode=mode)


class Diverse(Circuit):
    """Frequency-dependent survival after a proposed join, before reproduction.

    Count expanded proof shapes within one graph, including macro internals.
    An unfavored proof always has a nonzero probability of surviving.
    """

    def __init__(self, lib, seed, weights=None, mode="diverse"):
        from .memory import lineage

        super().__init__(lib, seed, weights=weights, mode="closed")
        self.motifs = Counter()
        self.clusters = Counter()
        self.ledger = lineage(lib)

    def combine(self, i):
        from .memory import unfold

        result = super().combine(i)
        if result is None:
            return None
        sig, piece = result
        expanded = unfold(self.lib, piece.steps, self.ledger)
        shape = tuple(self.lib.arities[a] for a in expanded)
        tip = (shape[:5], min(10, len(shape) // 3))
        n = self.motifs[shape]
        group = self.clusters[tip]
        prob = 0.025 + 0.975 / ((1 + n) ** 1.35 * (1 + group * 0.07))
        if n + group and self.rng.random() > prob:
            self.stats["crowded"] += 1
            return None
        self.motifs[shape] += 1
        self.clusters[tip] += 1
        return result
