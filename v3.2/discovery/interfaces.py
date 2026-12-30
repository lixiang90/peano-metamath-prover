"""Mine reversible interfaces and learn how a general expression can be exposed.

The constructor, the side obligations, both directions, the detach rule and
all candidate parent rules come from the currently verified library.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache

from .core import Claim, Game, head, tokens, resolve, rename, size, accepts
from .frame import applicable, infer, subforms


@dataclass(frozen=True)
class Pair:
    op: str
    source: str
    reverse: str
    lhs: tuple
    rhs: int
    fields: tuple
    detach: str
    major: int

    def use(self, proof, arg):
        return self.detach, ((proof, arg) if self.major == 0 else (arg, proof))


def detect(lib, maps):
    defined = {x: n for n, x in lib.rules_as_claims.items()}
    for op, m in maps.items():
        # Determine the detachment operation for this constructor.
        detachment = None
        for n in lib.labels:
            r = lib.compile(n, 0)
            if len(r.hypotheses) != 2 or r.distinct:
                continue
            for j, g in enumerate(r.hypotheses):
                u = r.hypotheses[1 - j]
                if (
                    head(g) == op
                    and g[m.body] == r.conclusion
                    and g[m.condition] == u
                    and all(isinstance(v, int) for v in (u, r.conclusion))
                    and u != r.conclusion
                ):
                    detachment = n, j
        if detachment is None:
            continue
        for n, q in lib.rules_as_claims.items():
            if not q.facts or head(q.goal) != op:
                continue
            other = Claim((op, q.goal[2], q.goal[1]), q.facts, q.types, q.distinct).canonical()[0]
            y = defined.get(other)
            if not y:
                continue
            r = lib.compile(n, 0)
            a = r.conclusion[m.condition]
            b = r.conclusion[m.body]
            if (
                not isinstance(b, int)
                or not isinstance(a, tuple)
                or b in set(tokens(a))
                or set(r.types) - {b} - set(tokens(a))
            ):
                continue
            # Candidate residues are *all* fields of the output sort.
            fields = tuple(x for x, s in r.types.items() if x != b and s == r.types[b])
            if fields:
                yield Pair(op, n, y, a, b, fields, *detachment)


def ports(lib, pairs):
    """Enumerate all parent rules reusing a hidden field across inputs."""
    for n in sorted(lib.labels, key=lib.ref.get):
        q = lib.rules_as_claims[n]
        if len(q.facts) < 2:
            continue
        game = Game(lib, q)
        for p in pairs:
            r = lib.compile(p.source, 0)
            tracks = defaultdict(set)
            for j, h in enumerate(q.facts):
                for u in subforms(h):
                    env = {}
                    if game.unify(p.lhs, u, env, r.types):
                        for x in p.fields:
                            v = env.get(x)
                            if v in dict(q.types):
                                tracks[v].add(j)
            for v, js in tracks.items():
                if len(js) > 1 and v in set(tokens(q.goal)):
                    yield n, v, p


class Tools:
    def __init__(self, lib, *, maps=None):
        self.lib = lib
        self.maps = infer(lib) if maps is None else maps
        self.pairs = tuple(detect(lib, self.maps))
        self.jobs = list(ports(lib, self.pairs))
        self.direct = defaultdict(list)
        self.inserts = defaultdict(list)
        self.openings = defaultdict(list)
        self.classes = defaultdict(list)
        self.closed = defaultdict(list)
        for n in sorted(lib.labels, key=lib.ref.get):
            r = lib.compile(n, 0)
            h = head(r.conclusion)
            if set(r.types) <= set(tokens(r.conclusion)):
                if not r.hypotheses:
                    self.closed[h].append(n)
                else:
                    self.direct[h].append(n)
            if len(r.hypotheses) == 1:
                x = r.hypotheses[0]
                if isinstance(x, int) and x in set(tokens(r.conclusion)) and size(r.conclusion) > 1:
                    self.inserts[h].append(n)
                if not isinstance(x, int):
                    fresh = set(r.types) - set(tokens(x))
                    if len(fresh) == 1 and isinstance(r.conclusion, tuple):
                        self.openings[head(x)].append((n, next(iter(fresh))))
            if not r.hypotheses and isinstance(r.conclusion, tuple) and len(r.conclusion) == 3:
                self.classes[h].append(n)


class Focus:
    """Small cut-free side obligations in the inert part of a problem."""

    def __init__(self, tools, context):
        self.tools = tools
        self.game = Game(tools.lib, context)
        self.lib = tools.lib
        self.cache = {}
        self.side = lru_cache(256)(self._side)
        self.reduce = lru_cache(128)(self._reduce)
        self.stats = Counter()

    def _side(self, g):
        if g in self.cache:
            return None
        if len(self.cache) > 60 or size(g) > 200:
            return None
        h = head(g)
        self.stats["side"] += 1
        for n, _ in applicable(self.game, g, self.tools.closed[h]):
            return n, ()
        self.cache[g] = True
        try:
            rules = list(applicable(self.game, g, self.tools.direct[h]))
            rules.sort(key=lambda row: (sum(map(size, row[1])), self.lib.ref[row[0]]))
            for label, sub in rules:
                if any(t == g or size(t) > size(g) for t in sub):
                    continue
                out = []
                for t in sub:
                    z = self.side(t)
                    if not z:
                        break
                    out.append(z)
                else:
                    return label, tuple(out)
        finally:
            del self.cache[g]
        return None

    def _reduce(self, g):
        for p in self.tools.pairs:
            r = self.lib.compile(p.source, 0)
            env = {}
            if not self.game.unify(p.lhs, g, env, r.types):
                continue
            # Try all syntactically allowed casts among the matched fields.
            pairs = [
                (env[v], env[w])
                for v, t in r.types.items()
                if v in env
                for w, s in r.types.items()
                if w in env and (s, t) in self.lib.casts
            ]
            for x in p.fields:
                terms = [rename(env[x], {v: w}) for v, w in pairs] + [env[x]]
                for y in dict.fromkeys(terms):
                    if not accepts(self.lib, self.game.public, y, r.types[p.rhs]):
                        self.stats["type_rejected"] += 1
                        continue
                    binding = env | {p.rhs: y}
                    if not self.game.legal(r.distinct, binding):
                        continue
                    obligations = tuple(resolve(k, binding) for k in r.hypotheses)
                    proof = tuple(self.side(k) for k in obligations)
                    if not all(proof):
                        continue
                    # The reverse theorem might consume its facts in a different order.
                    back = self.lib.compile(p.reverse, 0)
                    rev = {}
                    c = resolve(r.conclusion, binding)
                    if not self.game.unify(back.conclusion, (c[0], c[2], c[1]), rev, back.types):
                        continue
                    if not self.game.legal(back.distinct, rev):
                        continue
                    look = dict(zip(obligations, proof, strict=True))
                    bs = tuple(look.get(resolve(k, rev)) for k in back.hypotheses)
                    if all(bs):
                        return y, p, (p.source, proof), (p.reverse, bs)
        return None

    def reveal(self, g, tree, inputs):
        """Try all unary openings leading to a strictly smaller expression."""
        reached = []
        direct = self.reduce(g)
        if direct:
            y, p, forward, _ = direct
            reached.append((y, p.use(forward, tree)))
        for n, v in self.tools.openings[head(g)]:
            r = self.lib.compile(n, 0)
            for w, s in inputs:
                if s != r.types[v]:
                    continue
                env = {v: w}
                if not self.game.unify(r.hypotheses[0], g, env, r.types) or not self.game.legal(
                    r.distinct, env
                ):
                    continue
                z = resolve(r.conclusion, env)
                reduced = self.reduce(z)
                if not reduced:
                    continue
                y, p, forward, _ = reduced
                reached.append((y, p.use(forward, (n, (tree,)))))
        seen = {g}
        while reached:
            y, proof = reached.pop(0)
            if y in seen or size(y) >= size(g):
                continue
            seen.add(y)
            yield y, proof
            t = self.reduce(y)
            if t:
                h, p, forward, _ = t
                reached.append((h, p.use(forward, proof)))
