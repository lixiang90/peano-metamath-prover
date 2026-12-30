"""Finite-domain proof chart for obligations left after structural reduction.

A bounded vocabulary of subterms grows by unifying either operand of a proven
binary judgment with a current subterm. Deduction uses the same logic rules as
the rest of the prover. No constructor or proof label is built in.
"""

from collections import defaultdict

from .core import head, resolve, size, tokens
from .frame import applicable, leaf, subforms, type_of
from .interfaces import Focus
from .transport import Missing


def bind_fixed(game, pattern, term, env, fields):
    """Match a pattern against a fully ground, already type-checked term.

    Only one side has schematic variables. There is no unknown in the subject,
    so no occurs check or variable-to-variable binding can be needed.
    """
    if isinstance(pattern, int):
        if pattern in env:
            return env[pattern] == term
        if isinstance(term, int):
            raise ValueError("not a fixed term")
        kind = game.types[head(term)]
        if isinstance(term, tuple):
            kind = game.lib.outputs.get(kind, kind)
        if kind != fields[pattern] and (fields[pattern], kind) not in game.lib.casts:
            return False
        env[pattern] = term
        return True
    if isinstance(pattern, tuple):
        if not isinstance(term, tuple) or len(pattern) != len(term):
            return False
        for a, b in zip(pattern, term):
            if not bind_fixed(game, a, b, env, fields):
                return False
        return True
    return pattern == term


def ground_edges(focus, agenda, h, nodes, proofs):
    """Factor all pairs into two sets of matches and one keyed join."""
    lib = focus.lib
    game = focus.game
    table = set(nodes)
    pending = []
    for n in (*agenda.tools.closed[h], *agenda.concrete[h]):
        rule = lib.compile(n, 0)
        _, a, b = rule.conclusion
        left = []
        right = defaultdict(list)
        shared = tuple(sorted({k for k in tokens(a) if isinstance(k, int)} & set(tokens(b))))
        for u in nodes:
            env = {}
            if bind_fixed(game, a, u, env, rule.types):
                left.append((u, env))
        if not left:
            continue
        for v in nodes:
            env = {}
            if bind_fixed(game, b, v, env, rule.types):
                right[tuple(env[t] for t in shared)].append((v, env))
        for u, e in left:
            for v, f in right.get(tuple(e[x] for x in shared), ()):
                if (u, v) in proofs:
                    continue
                links = e | f
                if not game.legal(rule.distinct, links):
                    continue
                if not rule.hypotheses:
                    proofs[u, v] = n, ()
                elif isinstance(u, tuple) and isinstance(v, tuple):
                    inputs = tuple(resolve(t[1:], links) for t in rule.hypotheses)
                    if all(x in table and y in table for x, y in inputs):
                        pending.append(((u, v), n, inputs))
    order = {n: i for i, n in enumerate(agenda.concrete[h])}
    index = {x: j for j, x in enumerate(nodes)}
    pending.sort(key=lambda row: (index[row[0][0]], index[row[0][1]], order[row[1]]))
    return pending


class Agenda:
    """Index all homogeneous reflexive relations, and their available producers."""

    def __init__(self, tools):
        self.tools = tools
        lib = tools.lib
        self.relations = {}
        self.join = defaultdict(list)
        self.concrete = defaultdict(list)
        self.anchor = defaultdict(list)
        for h, labels in tools.classes.items():
            for name in labels:
                r = lib.compile(name, 0)
                _, u, v = r.conclusion
                if u == v and isinstance(u, int) and not r.distinct:
                    self.relations[h] = r.types[u]
        for n in sorted(lib.labels, key=lib.ref.get):
            r = lib.compile(n, 0)
            h = head(r.conclusion)
            if h not in self.relations or len(r.conclusion) != 3:
                continue
            if not r.hypotheses:
                for i in (1, 2):
                    u, v = r.conclusion[i], r.conclusion[3 - i]
                    if not isinstance(u, int) and set(r.types) <= set(tokens(u)) and u != v:
                        self.anchor[h].append((n, u, v, i == 1))
            elif all(head(t) == h for t in r.hypotheses):
                # Split by how many unknowns would remain after applying this rule.
                gap = set(r.types) - set(tokens(r.conclusion))
                if not gap and any(isinstance(e, tuple) for e in r.conclusion[1:]):
                    self.concrete[h].append(n)
                elif (
                    len(gap) <= 1
                    and all(
                        isinstance(t, int) for f in (*r.hypotheses, r.conclusion) for t in f[1:]
                    )
                    and not r.distinct
                ):
                    self.join[h].append(r)


def chain(rules, domain, proofs, goal):
    """Saturate anonymous variable-only rules by keyed joins."""
    while True:
        size0 = len(proofs)
        for rule in rules:
            found = {}

            def loop(i, env, parts):
                if i == len(rule.hypotheses):
                    out = tuple(env[k] for k in rule.conclusion[1:])
                    if out not in proofs and out not in found:
                        found[out] = (rule.label, parts)
                    return
                a, b = rule.hypotheses[i][1:]
                left = (env[a],) if a in env else domain
                right = (env[b],) if b in env else domain
                for x in left:
                    for y in right:
                        if a == b and x != y:
                            continue
                        match = proofs.get((x, y))
                        if match is not None:
                            loop(i + 1, env | {a: x, b: y}, (*parts, match))

            loop(0, {}, ())
            proofs.update(found)
            if goal in proofs:
                return proofs[goal]
        if len(proofs) == size0:
            return None


def replace_one(t, x, y):
    if t == x:
        if x != y:
            yield y
    elif isinstance(t, tuple):
        for i, v in enumerate(t[1:], start=1):
            for u in replace_one(v, x, y):
                yield (*t[:i], u, *t[i + 1 :])


def complexity(t):
    """The preorder arities provide a name-independent structural tie-break."""

    def shape(x):
        if not isinstance(x, tuple):
            yield 0
        else:
            yield len(x) - 1
            for c in x[1:]:
                yield from shape(c)

    profile = tuple(shape(t))
    return len(profile), profile


def finite(focus, agenda, goal, active, cap=24, rounds=1):
    h = head(goal)
    if focus.preference == "walk" and h in agenda.relations:
        from .paths import walk

        answer = walk(focus, agenda, goal, active, cap, rounds)
        if agenda.render[h].ready:
            return answer
    if h not in agenda.relations:
        return None
    lib = focus.lib
    game = focus.game
    pair = goal[1:]
    domain = {}
    proofs = {}

    def add(t):
        for x in subforms(t):
            sort = type_of(lib, game.public, x)
            want = agenda.relations[h]
            if len(domain) < cap and (sort == want or (want, sort) in lib.casts):
                domain.setdefault(x, None)

    for t in pair:
        add(t)
    for f, tr in active.items():
        if head(f) == h:
            for t in f[1:]:
                add(t)
            proofs[f[1:]] = tr
    if any(t not in domain for t in pair):
        return None
    for _ in range(rounds):
        old = len(domain)
        generated = []
        for t in tuple(domain):
            for n, a, b, forward in agenda.anchor[h]:
                r = lib.compile(n, 0)
                env = {}
                if not game.unify(a, t, env, r.types) or not game.legal(r.distinct, env):
                    continue
                u = resolve(b, env)
                if size(u) > size(t) + 2 or u == t:
                    continue
                if focus.preference == "size" and size(u) > size(t):
                    continue
                if focus.preference == "shape" and complexity(u) > complexity(t):
                    continue
                if focus.preference == "strict" and complexity(u) >= complexity(t):
                    continue
                add(u)
                if u not in domain:
                    continue
                proofs[(t, u) if forward else (u, t)] = (n, ())
                if size(u) <= size(t):
                    generated.append((t, u))
        for t, u in generated:
            for v in tuple(domain):
                if len(domain) >= cap:
                    break
                if size(v) > size(t):
                    for w in replace_one(v, t, u):
                        add(w)
        if len(domain) == old:
            break
    if pair in proofs:
        return proofs[pair]
    # Complete every ground edge whose two ends are in this domain.
    nodes = tuple(domain)
    if hasattr(agenda, "meter"):
        agenda.meter["finite_nodes"] += len(nodes)
    pending = ground_edges(focus, agenda, h, nodes, proofs)
    focus.stats["finite_nodes"] += len(nodes)
    if pair in proofs:
        return proofs[pair]
    while True:
        solved = chain(agenda.join[h], nodes, proofs, pair)
        if solved:
            return solved
        old = len(proofs)
        for out, label, inputs in pending:
            if out not in proofs and all(e in proofs for e in inputs):
                proofs[out] = (label, tuple(proofs[e] for e in inputs))
        if pair in proofs:
            return proofs[pair]
        if len(proofs) == old:
            return None


class Solver(Focus):
    def __init__(self, agenda, context, cap=24, rounds=1, preference="all"):
        super().__init__(agenda.tools, context)
        self.preference = preference
        self.agenda = agenda
        self.cap = cap
        self.rounds = rounds
        self.calls = 0

    def solve(self, g, active=None):
        if active is None:
            active = {}
        if g in active:
            return active[g]
        self.calls += 1
        if hasattr(self.agenda, "meter"):
            self.agenda.meter["queries"] += 1
        if self.calls > 56:
            return None
        simple = self.side(g)
        if simple is not None:
            return simple
        reduced = self.reduce(g)
        if reduced:
            new, p, _, back = reduced
            if size(new) < size(g):
                step = self.solve(new, active)
                if step:
                    return p.use(back, step)
        for n, sub in applicable(self.game, g, self.tools.inserts[head(g)]):
            if len(sub) == 1 and size(sub[0]) < size(g):
                child = self.solve(sub[0], active)
                if child:
                    return n, (child,)
        method = self.tools.maps.get(head(g))
        if method:
            fact = g[method.condition]
            expanded = active | {fact: leaf(fact)}
            cut = self.reduce(fact)
            if cut:
                new, p, fwd, _ = cut
                expanded.setdefault(new, p.use(fwd, leaf(fact)))
            child = self.solve(g[method.body], expanded)
            if child:
                try:
                    return method.apply(child, fact)
                except Missing:
                    self.stats["opaque"] += 1
        return finite(self, self.agenda, g, active, self.cap, self.rounds)
