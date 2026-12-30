"""Random proof growth by typed composition and stochastic hypothesis sharing.

Neither the names nor the intended mathematical meanings of operators
participate. Every sentence comes with an independently replayable trace.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from random import Random
from time import perf_counter

from .grammar import Grammar
from .ledger import EXE, guard, stop, write
from .match import Heads, Table, choose
from .proof import Derivation, Packet
from .terms import alpha_shape, distinct, normalize, size, subst, unify


@dataclass(frozen=True, slots=True)
class Limits:
    open: int = 4
    scale: int = 80
    actions: int = 14
    coalesce: float = 0.32


def atom(q, idx):
    return Derivation(q, (idx, *(-1 - i for i in range(len(q.premises)))))


def action_count(path):
    return sum(i >= 0 for i in path)


def height(path, clauses):
    stack = []
    for i in reversed(path):
        n = len(clauses[i].premises) if i >= 0 else 0
        h = 0 if i < 0 else 1
        if n:
            h += max(stack[-n:])
            del stack[-n:]
        stack.append(h)
    if len(stack) != 1:
        raise ValueError("bad witness")
    return stack[0]


def connect(outputs, left, slot, right, rng, limits):
    """Plug right into one hole of left. Share facts only via true unification."""
    a = left.q
    b = right.q.shifted(len(a.sorts))
    if len(left.path) + len(right.path) > 6 * limits.actions + 2:
        return None
    sorts = a.sorts + b.sorts
    env = {}
    if not unify(a.premises[slot], b.goal, env, sorts, outputs):
        return None
    facts = (*a.premises[:slot], *a.premises[slot + 1 :], *b.premises)
    if len(facts) > 1 and rng.random() < limits.coalesce:
        # Merging two outstanding premises is a legitimate specialization.
        # Even two different formulas may share an instance. No extra axiom.
        for _ in range(min(3, len(facts))):
            i, j = rng.sample(range(len(facts)), 2)
            if facts[i] == facts[j]:
                continue
            other = env.copy()
            if unify(facts[i], facts[j], other, sorts, outputs):
                env = other
                break
    target = subst(a.goal, env)
    cleaned = tuple(subst(x, env) for x in facts)
    unique = set(cleaned)
    if (
        len(unique) > limits.open
        or target in unique
        or size(target) + sum(map(size, unique)) > limits.scale
    ):
        return None
    dv = distinct(a.dv + b.dv, env)
    if dv is None:
        return None
    # Keep a prefix proof tree. When two leaves were merged in a previous
    # composition they both use the new proof of their common premise.
    q, where = normalize(target, cleaned, sorts, dv)
    cut = len(a.premises) - 1
    inner = tuple(i if i >= 0 else -1 - where[cut - 1 - i] for i in right.path)
    path = []
    for i in left.path:
        if i >= 0:
            path.append(i)
        elif -1 - i == slot:
            path.extend(inner)
        else:
            j = -1 - i
            path.append(-1 - where[j - int(j > slot)])
    if action_count(path) > limits.actions:
        return None
    return Derivation(q, tuple(path))


class Frontier:
    def __init__(self, g, available, seed, limits, mode):
        if mode not in ("pool", "walk", "branch", "raw"):
            raise ValueError("unknown growth")
        self.g = g
        self.limits = limits
        self.mode = mode
        self.rng = Random(seed)
        self.edges = Heads(g.outputs)
        self.inputs = []
        self.products = Heads(g.outputs)
        self.pieces = []
        self.cost = []
        self.active = 0
        self.closed = 0
        self.typed = 0
        self.focus = None
        self.prior = Table(g, available)
        self.seen = set()
        self.stats = Counter()
        self.uses = Counter()
        for i, q in enumerate(available):
            self.add(atom(q, i))
        self.start = len(self.pieces)
        self.slots = len(self.inputs)
        if not self.slots:
            raise ValueError("no rules with premises")
        self.old_products = (1 << self.start) - 1
        self.old_edges = (1 << self.slots) - 1
        self.flexible = 0
        for j, q in enumerate(available):
            if isinstance(q.goal, int):
                self.flexible |= 1 << j

    def add(self, item):
        idx = len(self.pieces)
        q = item.q
        self.pieces.append(item)
        self.products.add(idx, q.goal, q.sorts)
        self.cost.append(action_count(item.path))
        if not q.premises:
            self.closed |= 1 << idx
        else:
            self.active |= 1 << idx
        for slot, t in enumerate(q.premises):
            n = len(self.inputs)
            self.inputs.append((idx, slot))
            self.edges.add(n, t, q.sorts)
            if isinstance(t, tuple):
                self.typed |= 1 << n

    def take(self, mask, preferred, p):
        if not mask:
            return None
        if mask & preferred and self.rng.random() < p:
            mask &= preferred
        return choose(self.rng, mask)

    def draw(self):
        rng = self.rng
        topdown = self.mode in ("walk", "branch")
        chain = topdown and self.focus is not None and rng.random() < 0.8
        if chain:
            f = self.focus
            item = self.pieces[f]
            chain = self.cost[f] < self.limits.actions
        if chain and (not item.q.premises or (self.mode == "walk" and rng.random() < 0.33)):
            mask = self.edges.mask(item.q.goal, item.q.sorts) & self.old_edges
            n = self.take(mask, self.typed, 0.71)
            if n is None:
                return None
            outer, slot = self.inputs[n]
            return outer, slot, f
        if chain:
            outer = f
            slot = rng.randrange(len(item.q.premises))
        elif self.mode == "pool" and len(self.pieces) > self.start and rng.random() < 0.42:
            f = rng.randrange(self.start, len(self.pieces))
            item = self.pieces[f]
            mask = self.edges.mask(item.q.goal, item.q.sorts)
            n = self.take(mask, self.typed, 0.65)
            if n is None:
                return None
            outer, slot = self.inputs[n]
            return outer, slot, f
        else:
            n = self.slots if topdown else len(self.inputs)
            choices = (1 << n) - 1
            selected = self.take(choices, self.typed, 0 if self.mode == "raw" else 0.54)
            outer, slot = self.inputs[selected]
        rule = self.pieces[outer].q
        t = rule.premises[slot]
        candidates = self.products.mask(t, rule.sorts)
        if topdown:
            candidates &= self.old_products
        if not candidates:
            return None
        if self.mode != "raw":
            # Fully generic conclusions and long sequences of independent
            # holes can flood an otherwise sparse graph. Bias, never exclude.
            if len(rule.premises) >= self.limits.open or (self.mode == "branch" and rng.random() < 0.42):
                candidates_choice = candidates & self.closed
                if candidates_choice and rng.random() < 0.78:
                    candidates = candidates_choice
            elif isinstance(t, tuple) and candidates & ~self.flexible and rng.random() < 0.72:
                candidates &= ~self.flexible
        return outer, slot, choose(rng, candidates)

    def advance(self):
        self.stats["draws"] += 1
        entry = self.draw()
        if entry is None:
            self.stats["unavailable"] += 1
            self.focus = None
            return None
        i, s, j = entry
        if self.cost[i] + self.cost[j] > self.limits.actions:
            self.stats["depth_cap"] += 1
            self.focus = None
            return None
        self.stats["joins"] += 1
        result = connect(self.g.outputs, self.pieces[i], s, self.pieces[j], self.rng, self.limits)
        if result is None:
            self.stats["incompatible"] += 1
            if self.rng.random() < 0.35:
                self.focus = None
            return None
        q = result.q
        if q in self.seen:
            self.stats["duplicate"] += 1
            if self.rng.random() < 0.42:
                self.focus = None
            return None
        self.seen.add(q)
        if self.prior.direct(q) is not None:
            self.stats["direct"] += 1
            return None
        self.add(result)
        self.focus = len(self.pieces) - 1
        self.stats["created"] += 1
        self.uses.update(set(i for i in result.path if i >= 0))
        return result

    def run(self, draws, limit=None):
        out = []
        for i in range(draws):
            if not i % 64:
                stop()
            row = self.advance()
            if row is not None:
                out.append(row)
                if limit and len(out) >= limit:
                    break
        return out


def stats(g, items, clauses):
    return dict(
        n=len(items),
        shapes=len({alpha_shape(x.q, g.outputs) for x in items}),
        words=sum(x.q.words() for x in items),
        per_height=Counter(height(x.path, clauses) for x in items),
        premises=Counter(len(x.q.premises) for x in items),
        rule_count=len({r for x in items for r in x.path if r >= 0}),
        pattern_count=len({tuple(k for k in x.path if k >= 0) for x in items}),
        dv=sum(bool(x.q.dv) for x in items),
    )


def generate(base, out, mode, seed, draws, limits, official):
    g = Grammar.load(base)
    available = [b.statement for b in g.blueprints]
    start = perf_counter()
    f = Frontier(g, available, seed, limits, mode)
    items = f.run(draws)
    sec = perf_counter() - start
    pack = Packet(base, g)
    for item in items:
        pack.append(item)
    check = pack.certify(out / "proofs.mm", official)
    write(out / "witnesses.json.gz", [item.public() for item in items])
    meta = dict(
        origin=g.info["sha"],
        seed=seed,
        mode=mode,
        draws=draws,
        events=f.stats,
        items=stats(g, items, available),
        checks=check,
        seconds=sec,
    )
    write(out / "stats.json", meta)
    print(base.name, mode, round(sec, 3), dict(f.stats), meta["items"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bases", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--draws", type=int, default=600)
    p.add_argument("--seed", type=int, default=410001)
    p.add_argument("--mode", choices=("pool", "walk", "branch", "raw"), default="pool")
    p.add_argument("--official", action="store_true")
    a = p.parse_args()
    guard(a.bases, a.out, EXE)
    for n in a.names:
        generate(a.bases / n, a.out / n, a.mode, a.seed, a.draws, Limits(), a.official)
