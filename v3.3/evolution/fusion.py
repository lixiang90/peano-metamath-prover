"""Generic sampling of opportunities to use more than one discovery.

Track the ancestry of each generated fragment with one bit per proposed
lemma. Prefer joining fragments with different ancestors. All actual rule
selection, type checks, unification and proof production remain generic.
"""

from collections import Counter
from random import Random

from .ledger import seed_of, stop
from .match import choose
from .synthesis import Frontier, action_count


def ancestry(path, start, count):
    mask = 0
    for k in path:
        if k >= start:
            if k >= start + count:
                raise ValueError("unknown proposal")
            mask |= 1 << (k - start)
    return mask


class Fusion(Frontier):
    def __init__(self, g, current, candidates, seed, limits):
        self.base = len(current)
        self.width = len(candidates)
        self.colors = []
        self.heads = [0] * self.width
        self.ports = [0] * self.width
        self.tagged = 0
        self.single = 0
        super().__init__(g, [*current, *(item.q for item in candidates)], seed, limits, "walk")

    def add(self, item):
        n = len(self.pieces)
        first = len(self.inputs)
        super().add(item)
        group = ancestry(item.path, self.base, self.width)
        self.colors.append(group)
        if not group:
            return
        self.tagged |= 1 << n
        if group.bit_count() == 1:
            self.single |= 1 << n
        ports = ((1 << len(self.inputs)) - 1) ^ ((1 << first) - 1)
        for i in range(self.width):
            if (group >> i) & 1:
                self.heads[i] |= 1 << n
                self.ports[i] |= ports

    def cross(self, f):
        left = self.pieces[f].q
        group = self.colors[f]
        other_heads = other_ports = 0
        for i in range(self.width):
            if not group & (1 << i):
                other_heads |= self.heads[i]
                other_ports |= self.ports[i]
        if not other_heads:
            return None
        slots = list(range(-1, len(left.premises)))
        self.rng.shuffle(slots)
        for s in slots:
            if s == -1:
                ports = self.edges.mask(left.goal, left.sorts) & other_ports
                if ports:
                    outer, j = self.inputs[choose(self.rng, ports)]
                    return outer, j, f
            else:
                options = self.products.mask(left.premises[s], left.sorts) & other_heads
                if options:
                    return f, s, choose(self.rng, options)
        return None

    def draw(self):
        if self.focus is None or self.colors[self.focus] == 0 or self.rng.random() < 0.27:
            field = self.single if self.rng.random() < 0.78 else self.tagged
            self.focus = choose(self.rng, field)
        f = self.focus
        if self.cost[f] < self.limits.actions and self.rng.random() < 0.52:
            joint = self.cross(f)
            if joint is not None:
                self.stats["cross"] += 1
                return joint
        return super().draw()


def propose(g, current, candidates, limits, seed, banned, method, n, draws):
    """Return only public targets with available witnesses, never their credit."""
    library = [*current, *(p.q for p in candidates)]
    if method == "fusion":
        front = Fusion(g, current, candidates, seed, limits)
    elif method == "walk":
        front = Frontier(g, library, seed, limits, "walk")
    else:
        raise ValueError("unknown source")
    order = Random(seed_of(seed, "reset"))
    seen = set(banned)
    records = []
    numbers = Counter()
    for j in range(draws):
        if not j % 64:
            stop()
        if method == "walk" and (front.focus is None or order.random() < 0.37):
            front.focus = len(current) + order.randrange(len(candidates))
        item = front.advance()
        if item is None:
            continue
        mask = ancestry(item.path, len(current), len(candidates))
        if not mask or action_count(item.path) < 2:
            continue
        tag = item.q.tag()
        if tag in seen:
            continue
        seen.add(tag)
        numbers["eligible"] += 1
        numbers["all_multi"] += int(mask.bit_count() >= 2)
        if len(records) < n:
            records.append(item)
            numbers["multi"] += int(mask.bit_count() >= 2)
    numbers.update(front.stats)
    return records, numbers


def rebuild(g, turn, seed, options, method, draws):
    """Pair ordinary and mixed panels with identical history and background.

    The only changed observations are in the extension channel. Replacement
    depends on proof ancestry and a preassigned coin, never on outcomes.
    """
    base = [x.statement for x in g.blueprints] + [x.q for x in turn["history"]]
    candidates = [turn["pool"][k] for k in turn["chosen"]]
    banned = {x.q.tag() for x in turn["history"] + turn["pool"]}
    for w in turn["windows"]:
        banned.update(x.q.tag() for x in w["common"])
        banned.update(x.q.tag() for _, x in w["batch"])
    for w in turn["windows"]:
        side = base + [x.q for x in w["common"]]
        index = seed_of(seed, "mix", turn["generation"], w["lag"])
        count = sum(t == "extension" for t, _ in w["batch"])
        # A uniform random slot subset avoids linking source to target order.
        eligible = [i for i, (kind, _) in enumerate(w["batch"]) if kind == "extension"]
        if method == "half":
            count = (count + 1) // 2
        slots = Random(index).sample(eligible, count)
        fresh, stats = propose(
            g, side, candidates, options.limits(), index, banned, "fusion", count, draws
        )
        # Keep the original if no new question was available. Log the
        # resulting mixture rather than pretending every join succeeded.
        for i, x in zip(slots, fresh):
            w["batch"][i] = ("extension", x)
            banned.add(x.q.tag())
        w["draws"]["fusion"] = dict(stats, replaced=len(fresh), requested=count)
