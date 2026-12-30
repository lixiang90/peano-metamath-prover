"""Random resolution of anonymous typed sequents. No problem schemas."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from random import Random

from .core import Claim, Game, head, key, rename, resolve, size, tokens


@dataclass(frozen=True, slots=True)
class Piece:
    claim: Claim  # local integer variables
    steps: tuple
    depth: int
    parents: tuple = ()


def as_pattern(q):
    ids = {v: i for i, (v, t) in enumerate(q.types)}
    return Claim(
        rename(q.goal, ids),
        rename(q.facts, ids),
        tuple((ids[v], t) for v, t in q.types),
        tuple((ids[a], ids[b]) for a, b in q.distinct),
    )


def atom(q, name):
    return Piece(as_pattern(q), (name, *(f"@{i}" for i in range(len(q.facts)))), 1)


def selected(rng, pool, index, generic, obj, *, count=10, skip=()):
    # Prefer matching rigid heads. Open heads remain possible on every draw.
    h = head(obj)
    local = index.get(h, ())
    for _ in range(count):
        group = (
            pool
            if isinstance(h, int)
            else (generic if generic and (not local or rng.random() < 0.12) else local)
        )
        if not group:
            return
        choice = rng.choice(group)
        if choice not in skip:
            yield choice


def plug(game, outer, index, inner, limit=6):
    """Compose two judgements via one shared, most general typed substitution."""
    u, v = outer.claim, inner.claim
    gap = len(u.types)
    ren = {x: x + gap for x, t in v.types}
    jump = rename(v.goal, ren)
    ts = dict(u.types) | {ren[x]: t for x, t in v.types}
    env = {}
    if not game.unify(u.facts[index], jump, env, ts):
        return None
    if len(outer.steps) + len(inner.steps) > 66:
        return None
    ds = (*u.distinct, *((ren[x], ren[y]) for x, y in v.distinct))
    pairs = set()
    for a, b in ds:
        xs = {x for x in tokens(resolve(a, env)) if isinstance(x, int)}
        ys = {x for x in tokens(resolve(b, env)) if isinstance(x, int)}
        if xs & ys:
            return None
        pairs.update(tuple(sorted((x, y))) for x in xs for y in ys)
    conclusion = resolve(u.goal, env)
    if size(conclusion) > 96:
        return None
    facts = {}
    take = {}
    for j, h in enumerate(u.facts):
        if j != index:
            fact = resolve(h, env)
            take[f"@{j}"] = (facts.setdefault(fact, f"@{len(facts)}"),)
    other = {}
    for j, h in enumerate(v.facts):
        fact = resolve(rename(h, ren), env)
        other[f"@{j}"] = facts.setdefault(fact, f"@{len(facts)}")
    if len(facts) > limit or conclusion in facts or size(tuple(facts)) + size(conclusion) > 176:
        return None
    take[f"@{index}"] = tuple(other.get(x, x) for x in inner.steps)
    steps = tuple(y for x in outer.steps for y in take.get(x, (x,)))
    if len(steps) > 64:
        return None
    claim = Claim(conclusion, tuple(facts), tuple(ts.items()), tuple(sorted(pairs)))
    claim = as_pattern(claim.canonical()[0])
    # Every remaining variable has a public name. Proof-only variables
    # are recovered by deferred instantiation at replay.
    return claim, steps


def height(steps, arity):
    stack = []
    for s in reversed(steps):
        k = 0 if s.startswith("@") else arity[s]
        if k:
            sub = stack[-k:]
            del stack[-k:]
        else:
            sub = []
        stack.append(0 if s.startswith("@") else 1 + max(sub, default=0))
    if len(stack) != 1:
        raise ValueError("malformed tree")
    return stack[0]


class Graph:
    def __init__(self, lib, seed, weights=None, mode="uniform"):
        self.lib = lib
        self.rng = Random(seed)
        self.seed = seed
        self.stack = []
        self.ids = []
        self.consumers = []
        self.produces = defaultdict(list)
        self.inputs = defaultdict(list)
        self.generic_in = []
        self.generic_out = []
        self.game = Game(lib, Claim(None, (), ()))
        self.stats = Counter()
        self.draws = Counter()
        self.uses = Counter()
        self.mode = mode
        self.live = set(lib.direct_keys)
        # Canonical ordering by schema rather than token label.
        order = sorted(lib.rules_as_claims, key=lambda n: key(lib.rules_as_claims[n].public()))
        self.base = order
        self.weights = None if weights is None else [weights.get(n, 1.0) for n in order]
        for n in order:
            self.push(atom(lib.rules_as_claims[n], n))
        self.initial = len(order)

    def push(self, item):
        i = len(self.stack)
        self.stack.append(item)
        self.ids.append(i)
        tip = head(item.claim.goal)
        (self.generic_out if isinstance(tip, int) else self.produces[tip]).append(i)
        for j, fact in enumerate(item.claim.facts):
            h = head(fact)
            (self.generic_in if isinstance(h, int) else self.inputs[h]).append((i, j))
            self.consumers.append((i, j))

    def draw(self):
        rng = self.rng
        if self.weights is not None:
            return rng.choices(range(self.initial), weights=self.weights)[0]
        return rng.randrange(self.initial)

    def join(self, i, j, k, limit):
        outer, inner = self.stack[i], self.stack[k]
        self.stats["match_attempts"] += 1
        if outer is inner or outer.depth + inner.depth > 30:
            return None
        result = plug(self.game, outer, j, inner, limit)
        if result is None:
            return None
        q, steps = result
        qc = q.canonical()[0]
        sig = qc.identity()
        if sig in self.live:
            self.stats["repeat_pairs"] += 1
            return None
        # Do not accept a generalisation if its replay no longer works.
        if not Game(self.lib, qc).complete(steps):
            self.stats["unrecoverable"] += 1
            return None
        return sig, Piece(q, steps, height(steps, self.lib.arities), (i, j, k))

    def expand(self):
        rng = self.rng
        i = self.draw()
        n = self.base[i]
        self.draws[n] += 1
        limit = rng.randint(1, 6)
        item = self.stack[i]
        if self.mode != "uniform" and len(self.stack) > self.initial and rng.random() < 0.5:
            # Still draw the source rule independently. Try it against a
            # generated node instead of repeatedly joining old axioms.
            limit = rng.choice((0, 1, 2, 3, 4, 6))
        directions = [0, 1] if item.claim.facts else [1]
        rng.shuffle(directions)
        found = []
        for forward in directions:
            if forward:
                candidates = (
                    (m, j, i)
                    for m, j in selected(
                        rng, self.consumers, self.inputs, self.generic_in, item.claim.goal
                    )
                )
            else:
                j = rng.randrange(len(item.claim.facts))
                candidates = (
                    (i, j, k)
                    for k in selected(
                        rng, self.ids, self.produces, self.generic_out, item.claim.facts[j]
                    )
                )
            for m, j, k in candidates:
                branch = self.join(m, j, k, limit)
                if branch is not None:
                    found.append(branch)
                    if self.mode == "uniform" or len(found) >= 3:
                        break
            if found:
                break
        if not found:
            self.stats["no_join"] += 1
            return
        sig, new = max(
            found, key=lambda row: (row[1].depth - len(row[1].claim.facts), -len(row[1].steps))
        )
        self.live.add(sig)
        self.push(new)
        self.uses[n] += 1
        self.stats["joined"] += 1

    def grow(self, attempts):
        for _ in range(attempts):
            self.expand()
        self.stats["attempts"] = attempts
        for i, piece in enumerate(self.stack[self.initial :], start=self.initial):
            q, steps = piece.claim.shuffled(piece.steps, self.rng)
            yield i, q, steps, piece
