"""Bidirectional exploration of certified binary relations in the current library.

A relation is usable only when its actual, currently visible judgments provide
all the operations needed to turn a path into a proof. No relation or operator
is identified by spelling. A replacement inside a larger expression requires
a new instantiation of a visible congruence rule, including all its premises.
"""

from collections import defaultdict
from functools import lru_cache
from heapq import heappop, heappush
from itertools import count
from .core import head, size, resolve
from .frame import applicable, subforms
from .finite import bind_fixed


class Renderer:
    def __init__(self, agenda, h):
        self.operators = []
        lib = agenda.tools.lib
        self.reflect = None
        self.compose = None
        self.turn = None
        for n in agenda.tools.closed[h]:
            r = lib.compile(n, 0)
            _, a, b = r.conclusion
            if a == b and isinstance(a, int) and not r.distinct:
                self.reflect = (n, ())
        for r in agenda.join[h]:
            _, a, b = r.conclusion
            if a == b:
                continue
            edges = tuple(k[1:] for k in r.hypotheses)
            if edges == ((b, a),):
                self.turn = r.label
            if len(edges) == 2:
                for j in range(2):
                    x, y = edges[j]
                    z, w = edges[1 - j]
                    if x == a and w == b and y == z and y not in {a, b}:
                        self.compose = (r.label, j)
        self.ready = bool(self.turn and self.reflect and self.compose)
        self.generic = []
        self.specific = defaultdict(list)
        self.parents = defaultdict(list)
        for n, a, b, direct in agenda.anchor[h]:
            entry = (lib.compile(n, 0), a, b, direct)
            (self.generic if isinstance(head(a), int) else self.specific[head(a)]).append(entry)
        for n in agenda.concrete[h]:
            r = lib.compile(n, 0)
            left = r.conclusion[1]
            right = r.conclusion[2]
            if (
                isinstance(left, tuple)
                and isinstance(right, tuple)
                and head(left) == head(right)
                and len(left) == len(right)
            ):
                self.parents[None if isinstance(head(left), int) else head(left)].append(n)

    def reverse(self, p):
        if p is None:
            return None
        if p[0] == self.turn:
            return p[1][0]
        return self.turn, (p,)

    def concat(self, first, second):
        if not first:
            return second
        if not second:
            return first
        n, i = self.compose
        return n, ((first, second) if i == 0 else (second, first))

    def lift(self, game, rel, g1, g2, x, y, tr):
        if head(g1) != head(g2):
            return None
        names = (*self.parents[head(g1)], *self.parents[None])
        for n, goals in applicable(game, (rel, g1, g2), names):
            pieces = []
            for _, a, b in goals:
                if a == b:
                    pieces.append(self.reflect)
                elif a == x and b == y:
                    pieces.append(tr)
                elif a == y and b == x:
                    pieces.append(self.reverse(tr))
                else:
                    break
            else:
                return n, tuple(pieces)
        return None


def walk(focus, agenda, goal, active, cap, margin):
    h = head(goal)
    if h not in agenda.relations:
        return None
    if not hasattr(agenda, "render"):
        agenda.render = {k: Renderer(agenda, k) for k in agenda.relations}
    rel = agenda.render[h]
    if not rel.ready:
        return None
    game = focus.game
    _, left, right = goal
    if left == right:
        return rel.reflect
    local = defaultdict(dict)
    for fact, tr in active.items():
        if head(fact) != h:
            continue
        x, y = fact[1:]
        local[x][y] = tr
        local[y][x] = rel.reverse(tr)
    bound = max(size(left), size(right)) + margin

    @lru_cache(None)
    def edges(t):
        out = dict(local[t])
        for rule, a, b, direct in (*rel.specific[head(t)], *rel.generic):
            env = {}
            if not bind_fixed(game, a, t, env, rule.types) or not game.legal(rule.distinct, env):
                continue
            u = resolve(b, env)
            if t != u and size(u) <= bound:
                p = (rule.label, ())
                out.setdefault(u, p if direct else rel.reverse(p))
        if isinstance(t, tuple):
            for i, x in enumerate(t[1:], start=1):
                for y, tree in edges(x).items():
                    u = (*t[:i], y, *t[i + 1 :])
                    if u in out or size(u) > bound:
                        continue
                    proof = rel.lift(game, h, t, u, x, y, tree)
                    if proof:
                        out[u] = proof
        return out

    visited = [{left: None}, {right: None}]
    front = [[(0, 0, 0, left)], [(0, 0, 0, right)]]
    profiles = [set(subforms(left)), set(subforms(right))]
    serial = count(1)
    for i in range(cap):
        j = i % 2
        if not front[j]:
            j = 1 - j
        if not front[j]:
            break
        _, _, depth, t = heappop(front[j])
        focus.stats["pops"] += 1
        if hasattr(agenda, "meter"):
            agenda.meter["pops"] += 1
        for u, proof in edges(t).items():
            if u in visited[j]:
                continue
            p = rel.concat(visited[j][t], proof)
            visited[j][u] = p
            if u in visited[1 - j]:
                return rel.concat(visited[0][u], rel.reverse(visited[1][u]))
            penalty = sum(x not in profiles[1 - j] for x in subforms(u))
            score = depth + 1 + 0.52 * penalty + 0.08 * size(u)
            heappush(front[j], (score, next(serial), depth + 1, u))
    return None
