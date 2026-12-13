"""Recover actual stack inputs and expand generated lemmas for measurement."""

from dataclasses import dataclass
from hashlib import sha256
from random import Random

from metamath_generator.generic import MatchBudget, SamplingFailure, match_tokens
from metamath_generator.token_mm import substitute


def digest(value):
    return sha256(repr(value).encode()).hexdigest()[:32]


def apply_shape(tree, args):
    if tree is None:
        return None
    if isinstance(tree, int):
        return args[tree]
    return tree[0], tuple(apply_shape(t, args) for t in tree[1])


def profile(tree):
    """Preserve ordered $e dependencies; erase $f, generated IDs and public premise order."""
    names, rules, edges = {}, [], []
    def visit(node):
        if node is None:
            return 0, "floating", "floating"
        if isinstance(node, int):
            return 0, names.setdefault(node, len(names)), "open"
        label, children = node
        rules.append(label)
        if not children:
            return 1, (label,), "leaf"
        for sub in children:
            if isinstance(sub, tuple):
                edges.append((label, sub[0]))
        rows = [visit(t) for t in children]
        return (1+max(r[0] for r in rows), (label, tuple(r[1] for r in rows)),
                (label, tuple(r[2] for r in rows)))
    depth, precise, coarse = visit(tree)
    return {"depth": depth, "root": tree[0], "proof": digest(precise),
            "shape": digest(coarse), "rules": sorted(set(rules)), "edges": sorted(set(edges))}


@dataclass(frozen=True)
class Part:
    expr: tuple
    tree: object
    start: int
    end: int


def trace(g, statement, proof, templates):
    """Each new $p's proof is uncompressed. Source assertions are indivisible operations."""
    local = {h.label: (i, h.expression) for i, h in enumerate(statement.essential)}
    stack = []
    for end, label in enumerate(proof, 1):
        if label in g.floating:
            stack.append(Part(g.floating[label].expression, None, end-1, end))
        elif label in local:
            i, expr = local[label]
            stack.append(Part(expr, i, end-1, end))
        else:
            rule = g.assertions[label]
            n = len(rule.hypotheses)
            parts = stack[-n:] if n else []
            if n:
                del stack[-n:]
            bindings, parents = {}, []
            for h, value in zip(rule.hypotheses, parts, strict=True):
                if h.kind == "$f":
                    bindings[h.expression[1]] = value.expr[1:]
                else:
                    parents.append(value)
            args = tuple(p.tree for p in parents)
            tree = apply_shape(templates[label], args) if label in templates else (label, args)
            stack.append(Part(substitute(rule.expression, bindings), tree,
                              parts[0].start if parts else end-1, end))
    if len(stack) != 1 or stack[0].expr != statement.expression:
        raise ValueError("inconsistent trace")
    return stack[0].tree, parents, bindings


def may_fit(pattern, word, variables):
    """Necessary constant subsequence and endpoint tests, allowing empty substitutions."""
    if pattern[0] != word[0] or (pattern[-1] not in variables and pattern[-1] != word[-1]):
        return False
    iterator = iter(word)
    return all(token in variables or token in iterator for token in pattern)


class Direct:
    """An over-approximation: one source assertion, any word bindings, ignore typing and $d.

    Only an exhausted search with NO solution certifies the one-step exclusion.
    In particular, a timeout is never treated as a difficult example.
    """
    def __init__(self, database, head):
        self.rules = [(r, set(r.variable_types)) for r in database.assertions.values() if r.expression[0] == head]

    def check(self, goal, premises, limit=8000):
        if goal in premises:
            return "public"
        budget, rng = MatchBudget(limit), Random(0)
        try:
            for rule, vs in self.rules:
                if not may_fit(rule.expression, goal, vs):
                    continue
                choices = [(h.expression, [t for t in premises if may_fit(h.expression, t, vs)])
                           for h in rule.essential]
                if any(not options for _, options in choices):
                    continue
                plan = [(rule.expression, [goal])] + sorted(choices, key=lambda x: len(x[1]))
                stack = [(0, {})]
                while stack:
                    index, bound = stack.pop()
                    pattern, options = plan[index]
                    for target in options:
                        for update in match_tokens(pattern, target, vs, bound, budget, rng):
                            if index+1 == len(plan):
                                return "possible"
                            stack.append((index+1, update))
        except SamplingFailure:
            return "unknown"
        return "excluded"


def public_key(a):
    """A conservative role fingerprint; variable renaming, $e order and $d order are immaterial."""
    types = a.variable_types
    words = [a.expression, *(h.expression for h in a.essential)]
    colors = {v: (t, 0) for v, t in types.items()}
    def encode(w):
        return tuple(("v", colors[t]) if t in colors else ("c", t) for t in w)
    for _ in range(len(types)):
        roles = {v: [] for v in types}
        for i, word in enumerate(words):
            value = encode(word)
            for pos, t in enumerate(word):
                if t in types:
                    roles[t].append((i == 0, pos, value))
        neighborhood = {v: [] for v in types}
        for a1, a2 in a.disjoints:
            neighborhood[a1].append(colors[a2])
            neighborhood[a2].append(colors[a1])
        keys = {v: (colors[v], tuple(sorted(roles[v])), tuple(sorted(neighborhood[v]))) for v in types}
        palette = {p: i for i, p in enumerate(sorted(set(keys.values())))}
        updated = {v: (types[v], palette[k]) for v, k in keys.items()}
        if updated == colors:
            break
        colors = updated
    return digest((len(colors), encode(words[0]), sorted(map(encode, words[1:])),
                   sorted(sorted((colors[x], colors[y])) for x, y in a.disjoints)))


def hidden_bindings(assertion, rule, bindings):
    words = [assertion.expression, *(h.expression for h in assertion.essential)]
    result = []
    for v, word in bindings.items():
        if v in rule.expression or not word:
            continue
        if not any(w[i:i+len(word)] == word for w in words for i in range(len(w)-len(word)+1)):
            result.append(v)
    return result
