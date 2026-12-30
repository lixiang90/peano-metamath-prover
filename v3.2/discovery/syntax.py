"""Random typed syntax and conservative diagnostics. No named target construction."""

from collections import defaultdict

from .core import Claim


class Grammar:
    def __init__(self, lib):
        self.lib = lib
        self.productions = defaultdict(list)
        for a, choices in lib.atoms.items():
            for symbol in choices:
                if a in lib.operators:
                    out, types = lib.operators[a]
                    self.productions[out].append((symbol, types))
                else:
                    r = lib.forms[symbol]
                    self.productions[a].append(
                        (symbol, tuple(r.variable_types[x] for x in r.pattern[1:]))
                    )
        self.productions["var"] = []

    def random(self, typ, depth, names, rng, root=False):
        if typ in self.lib.operators:
            return rng.choice(self.lib.atoms[typ])
        choices = self.productions[typ]
        if typ == "var" or (not root and (depth <= 0 or rng.random() < 0.36)):
            if typ == "term" and rng.random() < 0.35:
                return rng.choice([k for k, v in choices if not v])
            # Term metavariables and object variables have different sorts.
            if typ == "term" and rng.random() < 0.35:
                typ = "var"
            pool = [x for x, t in names.items() if t == typ]
            if pool and rng.random() < 0.60:
                return rng.choice(pool)
            x = f"u{len(names)}"
            names[x] = typ
            return x
        op, children = rng.choice(choices)
        if not children:
            return op
        return (op, *(self.random(t, depth - 1, names, rng) for t in children))

    def fresh(self, rng):
        names = {}
        g = self.random("wff", rng.randint(1, 4), names, rng, True)
        h = tuple(
            self.random("wff", rng.randint(1, 3), names, rng, True)
            for _ in range(rng.randint(0, 2))
        )
        return Claim(g, tuple(dict.fromkeys(h)), tuple(names.items())).canonical(rng)[0]

    def mutate(self, q, rng):
        # A change invalidates the derivation even when it survives a small test.
        names = dict(q.types)
        terms = [q.goal, *q.facts]
        if len(terms) > 1 and rng.random() < 0.4:
            terms.pop(rng.randrange(1, len(terms)))
        else:
            j = rng.randrange(len(terms))
            options = []

            def visit(t, typ, addr):
                options.append((addr, typ))
                if not isinstance(t, tuple):
                    return
                op = t[0]
                source = names.get(op, self.lib.types.get(op))
                if source in self.lib.operators:
                    children = self.lib.operators[source][1]
                else:
                    r = self.lib.forms[op]
                    children = tuple(r.variable_types[x] for x in r.pattern[1:])
                for i, (arg, sort) in enumerate(zip(t[1:], children, strict=True), 1):
                    visit(arg, sort, addr + (i,))

            visit(terms[j], "wff", ())
            address, typ = rng.choice(options)
            v = self.random(typ, rng.randrange(3), names, rng)

            def replace(t, path):
                if not path:
                    return v
                i = path[0]
                return t[:i] + (replace(t[i], path[1:]),) + t[i + 1 :]

            terms[j] = replace(terms[j], address)
        return Claim(
            terms[0], tuple(dict.fromkeys(terms[1:])), tuple(names.items()), q.distinct
        ).canonical(rng)[0]


def evaluate(t, values, bound=3):
    """Partial standard-natural semantics. Unknown stays unknown under negation."""
    if not isinstance(t, tuple):
        return 0 if t == "0" else values.get(t)
    op = values.get(t[0], t[0])
    if op in ("forall", "exists"):
        if bound == 0:
            return None
        hit = op == "exists"
        for i in range(bound):
            if evaluate(t[2], values | {t[1]: i}, bound - 1) is hit:
                return hit
        return None
    if op not in ("S", "+", "*", "=", "<", "implies", "iff", "and", "or", "not"):
        return None
    x = evaluate(t[1], values, bound)
    if op == "not":
        return None if x is None else not x
    if op == "S":
        return None if x is None else x + 1
    y = evaluate(t[2], values, bound)
    if op == "implies":
        if x is False or y is True:
            return True
        return False if x is True and y is False else None
    if op == "and" and (x is False or y is False):
        return False
    if op == "or" and (x is True or y is True):
        return True
    if x is None or y is None:
        return None
    if op == "=" or op == "iff":
        return x == y
    if op == "<":
        return x < y
    if op == "+":
        return x + y
    if op == "*":
        return x * y
    return x if op == "and" else y


def diagnose(q, lib, rng, *, conjecture=False, trials=8):
    """Assignments are diagnostic only. No finite enumeration asserts a theorem."""
    facts = set(q.facts)
    if any(("not", t) in facts for t in facts):
        return "conflict", None
    if not facts and not conjecture:
        return "closed", None
    witnessed = False
    for i in range(trials):
        m = {}
        for v, t in q.types:
            if t in lib.operators:
                m[v] = rng.choice(lib.atoms[t])
            elif t == "wff":
                m[v] = bool(rng.getrandbits(1))
            else:
                m[v] = i if i < 2 else rng.randrange(5)
        if not all(evaluate(f, m) is True for f in facts):
            continue
        witnessed = True
        if not conjecture:
            break
        if evaluate(q.goal, m) is False:
            return "counterexample", m
    return ("closed" if not facts else "witness" if witnessed else "unknown"), None
