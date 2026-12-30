"""Learn local discharge operators from verified, unary-hole proof maps.

Proof objects are immutable application trees in binding order. Every use
becomes a conventional flat action sequence and must be accepted by Game.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

from .contextual import contexts, embed, mapped
from .core import Claim, Game, head, resolve, size, tokens
from .transport import Transport, Missing


def leaf(formula):
    return (None, formula)


def flatten(tree, facts=()):
    out = []

    def visit(node):
        label, children = node
        if label is None:
            out.append(f"@{facts.index(children)}")
        else:
            out.append(label)
            for child in children:
                visit(child)

    visit(tree)
    return tuple(out)


def build(body, children):
    if isinstance(body, int):
        return children[body]
    n, ch = body
    return n, tuple(build(p, children) for p in ch)


def apply_steps(pattern, children):
    """Replace parameter leaves in a prefix program by whole proofs."""
    out = []
    for part in reversed(pattern):
        if isinstance(part, int):
            out.append(children[part])
        else:
            label, arity = part
            out.append((label, tuple(out.pop() for _ in range(arity))))
    if len(out) != 1:
        raise ValueError("proof expression not complete")
    return out[0]


def subforms(t):
    yield t
    if isinstance(t, tuple):
        for item in t[1:]:
            yield from subforms(item)


def constructors(lib):
    for name, r in sorted(lib.forms.items()):
        op = r.pattern[0]
        args = tuple(r.variable_types[v] for v in r.pattern[1:])
        if op in r.variable_types:
            choices = lib.atoms[r.variable_types[op]]
        else:
            choices = (name,)
        for h in choices:
            yield h, r.output_type, args


class Discharge:
    """One C(u,-) preserving the library's inference; infer all labels."""

    def __init__(self, lib, ctx, lookup, trees):
        op, args, at = ctx
        self.op = op
        self.body = 1 + at
        self.condition = 2 - at
        self.lib = lib
        self.embed = lookup[embed(ctx)]
        ident = Claim((op, "X", "X"), (), (("X", "wff"),)).canonical()[0]
        self.same = lookup[ident]
        self.projection = trees.proofs
        self.bridge = {}
        # Only use a map if its own order can be recovered exactly.
        for name, c in lib.rules_as_claims.items():
            if c.facts:
                lifted = lookup.get(mapped(ctx, c))
                if lifted:
                    self.bridge[name] = lifted
        if not self.bridge:
            raise Missing
        self.transformed = lru_cache(8192)(self._transform)
        self.inline = lru_cache(8192)(self._inline)

    def _inline(self, tree):
        """Expand hidden, verified compilation nodes even below a visible parent."""
        n, ch = tree
        if n is None:
            return tree
        if n not in self.lib.rules:
            if n not in self.projection:
                raise Missing
            return self.inline(build(self.projection[n], ch))
        return n, tuple(self.inline(x) for x in ch)

    def _transform(self, tree, fact):
        """Reuse an independent whole subtree even if its last rule is opaque."""
        n, ch = tree
        if n is None:
            return ((self.same, ()), True) if ch == fact else ((self.embed, (tree,)), False)
        if n not in self.lib.rules:
            if n not in self.projection:
                raise Missing
            return self.transformed(build(self.projection[n], ch), fact)
        children = [self.transformed(node, fact) for node in ch]
        if not any(d for _, d in children):
            return (self.embed, (tree,)), False
        if n in self.bridge:
            label = self.bridge[n]
            return (label, tuple(children[j][0] for j in self.lib.order[label])), True
        if n not in self.projection:
            raise Missing
        return self.transformed(build(self.projection[n], ch), fact)

    def apply(self, tree, fact):
        return self.inline(self.transformed(tree, fact)[0])


def infer(lib):
    terms = {q: n for n, q in lib.rules_as_claims.items()}
    trees = Transport(lib, lib, {})
    discharge = {}
    for ctx in contexts(lib):
        op, args, at = ctx
        if args != ("wff", "wff"):
            continue
        try:
            method = Discharge(lib, ctx, terms, trees)
        except (KeyError, Missing):
            continue
        discharge[op] = method
    return discharge


def type_of(lib, public, x):
    h = head(x)
    typ = public[h] if h in public else lib.types[h]
    if isinstance(x, tuple):
        typ = lib.outputs.get(typ, typ)
    return typ


def applicable(game, goal, names):
    """Yield every fully determined backward edge of this particular goal."""
    if hasattr(names, "transitions"):
        yield from names.transitions(game, goal)
        return
    for n in names:
        r = game.lib.compile(n, 0)
        env = {}
        if (
            game.unify(r.conclusion, goal, env, r.types)
            and len(env) == len(r.types)
            and game.legal(r.distinct, env)
        ):
            yield n, tuple(resolve(t, env) for t in r.hypotheses)


def forward_rules(lib):
    """Select by dependency properties and arity alone."""
    out = []
    for n in sorted(lib.labels, key=lib.ref.get):
        r = lib.compile(n, 0)
        if not 1 <= len(r.hypotheses) <= 3:
            continue
        if not set(r.types) <= set(tokens(r.hypotheses)):
            continue
        if size(r.conclusion) >= sum(map(size, r.hypotheses)):
            continue
        out.append(r)
    return out


def close(game, domain, active, rules):
    """Saturate a finite subformula domain, never guessing hidden terms."""
    pool = dict(active)
    while True:
        old = len(pool)
        for rule in rules:
            if len(pool) >= len(domain):
                break
            choices = [
                tuple(u for u in pool if isinstance(head(f), int) or head(f) == head(u))
                for f in rule.hypotheses
            ]
            if not all(choices):
                continue
            for combo in product(*choices):
                env = {}
                if not all(
                    game.unify(x, y, env, rule.types) for x, y in zip(rule.hypotheses, combo)
                ):
                    continue
                goal = resolve(rule.conclusion, env)
                if goal in domain and goal not in pool and game.legal(rule.distinct, env):
                    pool[goal] = (rule.label, tuple(pool[x] for x in combo))
        if len(pool) == old:
            return pool


class Local:
    """Finite subformula closure interleaved with deductive proof maps."""

    def __init__(self, lib, maps=None):
        self.lib = lib
        self.maps = infer(lib) if maps is None else maps
        self.forward = forward_rules(lib)
        direct = defaultdict(list)
        for n in sorted(lib.labels, key=lib.ref.get):
            r = lib.compile(n, 0)
            if set(r.types) <= set(tokens(r.conclusion)):
                direct[head(r.conclusion)].append(n)
        self.direct = direct
        self.stats = Counter()

    def attempt(self, q, *, limit=120, depth=6):
        game = Game(self.lib, q)
        work = 0

        @lru_cache(None)
        def prove(g, facts, left):
            nonlocal work
            if g in facts:
                return leaf(g)
            if left <= 0 or work >= limit:
                return None
            work += 1
            rules = list(applicable(game, g, self.direct[head(g)]))
            for label, sub in rules:
                if not sub:
                    return label, ()
            if facts:
                active = {t: leaf(t) for t in facts}
                domain = {
                    t
                    for e in (g, *facts)
                    for t in subforms(e)
                    if type_of(self.lib, game.public, t) == "wff"
                }
                closed = close(game, domain, active, self.forward)
                if g in closed:
                    return closed[g]
            # Try strictly decreasing natural subproblems first.
            seq = sorted(rules, key=lambda row: (sum(map(size, row[1])), self.lib.ref[row[0]]))

            def edges(smaller):
                for label, subs in seq:
                    if not subs or g in subs or max(map(size, subs)) > size(g):
                        continue
                    if all(size(t) < size(g) for t in subs) != smaller:
                        continue
                    children = []
                    for h in subs:
                        ans = prove(h, facts, left - 1)
                        if not ans:
                            break
                        children.append(ans)
                    else:
                        return label, tuple(children)
                return None

            result = edges(True)
            if result:
                return result
            method = self.maps.get(head(g))
            if method:
                h = g[method.condition]
                child = prove(g[method.body], tuple(dict.fromkeys((*facts, h))), left - 1)
                if child:
                    try:
                        return method.apply(child, h)
                    except Missing:
                        self.stats["opaque"] += 1
            return edges(False)

        result = prove(q.goal, q.facts, depth)
        self.stats["nodes"] += work
        self.stats["limit"] += work >= limit
        if result is not None:
            steps = flatten(result, q.facts)
            if game.complete(steps):
                return steps
            self.stats["rejected"] += 1
        return None
