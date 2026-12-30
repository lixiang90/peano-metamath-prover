"""Task-independent, rigid public statements over the PA+ prefix grammar.

Integers are temporary unification variables. Public variables are strings.
References @i point to local premises. No rule label has mathematical meaning
to the search policy or the data generator.
"""

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

from metamath_generator.parser import MetamathParser
from metamath_generator.token_mm import TokenDatabase
from v3.generic.trace import public_key
from v3.scale.calculus import Library, Problem, State, resolve, chase, symbols

from .official import confirmed
from .records import read, checksum, key


def freeze(t):
    return tuple(freeze(x) for x in t) if isinstance(t, (list, tuple)) else t


def tokens(t):
    if isinstance(t, tuple):
        for a in t:
            yield from tokens(a)
    else:
        yield t


def size(t):
    return sum(map(size, t)) if isinstance(t, tuple) else 1


def rename(t, subs):
    return tuple(rename(x, subs) for x in t) if isinstance(t, tuple) else subs.get(t, t)


def head(t):
    return t[0] if isinstance(t, tuple) else t


def show(t):
    return " ".join(map(str, tokens(t)))


def root(t, env):
    v = chase(t, env)
    return chase(v[0], env) if isinstance(v, tuple) else v


@dataclass(frozen=True, slots=True)
class Claim:
    goal: object
    facts: tuple
    types: tuple
    distinct: tuple = ()

    @classmethod
    def read(cls, fields):
        if len(fields) != 4:
            raise ValueError("public observation must have exactly four fields")
        return cls(*freeze(fields))

    def public(self):
        return self.goal, self.facts, self.types, self.distinct

    def describe(self):
        return ", ".join(map(show, self.facts)) + " |- " + show(self.goal)

    def words(self):
        return size(self.facts) + size(self.goal)

    def identity(self, with_d=False):
        # Conservative grouping ignores extra distinct-variable conditions.
        # Replay always uses the original, complete constraints.
        return public_key(
            SimpleNamespace(
                expression=("|-", *tokens(self.goal)),
                essential=[SimpleNamespace(expression=("|-", *tokens(x))) for x in self.facts],
                variable_types=dict(self.types),
                disjoints=self.distinct if with_d else (),
            )
        )

    def canonical(self, rng=None):
        # Canonical local names carry no hint about the parent graph.
        # Return permutation mapping old premise positions to new ones.
        indices = list(range(len(self.facts)))
        if rng is not None:
            rng.shuffle(indices)
        ordered = tuple(self.facts[i] for i in indices)
        vs = dict(self.types)
        ids = {}
        for t in (self.goal, *ordered):
            for v in tokens(t):
                if v in vs:
                    ids.setdefault(v, f"lv{len(ids)}")
        ds = tuple(
            sorted(
                {tuple(sorted((ids[a], ids[b]))) for a, b in self.distinct if a in ids and b in ids}
            )
        )
        return Claim(
            rename(self.goal, ids),
            tuple(rename(h, ids) for h in ordered),
            tuple((label, vs[v]) for v, label in ids.items()),
            ds,
        ), {f"@{x}": f"@{i}" for i, x in enumerate(indices)}

    def shuffled(self, steps, rng):
        claim, mapping = self.canonical(rng)
        return claim, tuple(mapping.get(a, a) for a in steps)


class Arena(Library):
    """Fixed logical and syntactic interface, optionally extended by machine lemmas."""

    def __init__(self, folder, extra=None, *, strict=True):
        folder = Path(folder)
        source = folder / "base.mm"
        manifest = read(folder / "base.json")
        if checksum(source) != manifest["base"]:
            raise ValueError("base digest mismatch")
        if strict:
            confirmed(source)
        self.text = source.read_text(encoding="utf8")
        self.manifest = manifest
        self.lemmas = ()
        self.base = manifest["base"]
        self.raw = TokenDatabase.from_text(self.text)
        if extra is not None:
            extra = Path(extra)
            if strict:
                confirmed(extra)
            extended = extra.read_text(encoding="utf8")
            if not extended.startswith(self.text):
                raise ValueError("new library is not an extension")
            amended = TokenDatabase.from_text(extended)
            self.lemmas = tuple(n for n in amended.assertions if n not in self.raw.assertions)
            if any(
                amended.assertions[n].kind != "$p" or amended.assertions[n].expression[0] != "|-"
                for n in self.lemmas
            ):
                raise ValueError("additions must be proved logical judgments")
            self.raw = amended
            self.text = extended
            self.base = checksum(extra)
        db = MetamathParser().parse_text(self.text)
        if "statement" in db.syntax_rules:
            raise ValueError("named problems present")
        self.db = db
        self.forms = {}
        self.atoms = defaultdict(list)
        self.casts = {}
        operators = {}
        for out, rules in db.syntax_rules.items():
            for r in rules:
                symbol = r.pattern[0]
                types = r.variable_types
                if symbol in types and len(r.pattern) == 1:
                    self.casts[(out, types[symbol])] = r.label
                elif symbol in types:
                    operators[types[symbol]] = (out, tuple(types[v] for v in r.pattern[1:]))
                    self.forms[types[symbol]] = r
                else:
                    self.forms[symbol] = r
                    self.atoms[out].append(symbol)
        syntax = {h: (r.output_type, ()) for h, r in self.forms.items() if h not in operators}
        visible = [r for n, r in db.logical_assertions.items() if n not in manifest["ignored"]]
        super().__init__(
            SimpleNamespace(syntax=syntax, operators=operators, rules={None: visible}), major=True
        )
        self.operators = operators
        self.prefix = defaultdict(list)
        self.rules_as_claims = {}
        for label in self.labels:
            r = self.compile(label, 0)
            h = head(r.conclusion)
            self.prefix[None if isinstance(h, int) else h].append(label)
            self.rules_as_claims[label] = Claim(
                r.conclusion, r.hypotheses, tuple(r.types.items()), r.distinct
            ).canonical()[0]
        self.ref = {n: key(c.public()) for n, c in self.rules_as_claims.items()}
        self.direct_keys = {c.identity() for c in self.rules_as_claims.values()}

    def eligible(self, obj):
        return (
            self.labels if isinstance(obj, int) else (*self.prefix.get(obj, ()), *self.prefix[None])
        )


def accepts(lib, public, term, expected):
    """Check the whole tree, including rigid interiors skipped by unification."""
    h = head(term)
    kind = public.get(h, lib.types.get(h))
    if kind is None:
        return False
    if isinstance(term, tuple):
        if kind in lib.operators:
            actual, args = lib.operators[kind]
        elif h in lib.forms:
            rule = lib.forms[h]
            actual = rule.output_type
            args = tuple(rule.variable_types[x] for x in rule.pattern[1:])
        else:
            return False
        if len(args) != len(term) - 1 or not all(
            accepts(lib, public, item, t) for item, t in zip(term[1:], args, strict=True)
        ):
            return False
    else:
        if h not in public and (h not in lib.forms or len(lib.forms[h].pattern) > 1):
            return False
        actual = kind
    return actual == expected or (expected, actual) in lib.casts


def well_typed(lib, q):
    public = dict(q.types)
    return (
        len(public) == len(q.types)
        and not (public.keys() & lib.types.keys())
        and all(x != y and x in public and y in public for x, y in q.distinct)
        and all(accepts(lib, public, e, "wff") for e in (q.goal, *q.facts))
    )


class Game(Problem):
    def __init__(self, lib, claim):
        self.lib = lib
        self.target = claim
        self.public = dict(claim.types)
        self.facts = claim.facts
        self.fact_set = set(self.facts)
        self.types = lib.types | self.public
        self.distinct = frozenset(claim.distinct)
        self.root = State((claim.goal,), {}, {}, (), ())
        self.hyp = tuple(f"@{j}" for j in range(len(self.facts)))

    def play(self, steps, state=None):
        state = state or self.root
        for a in steps:
            if not state.goals:
                return None
            state = self.apply(state, a)
            if state is None:
                return None
        return state

    def closed(self, state):
        return state is not None and not state.goals and self.fill(state, lambda: None) is not None

    def complete(self, steps):
        return well_typed(self.lib, self.target) and self.closed(self.play(steps))

    def actions(self, s):
        h = root(s.goals[0], s.env)
        return (*self.hyp, *self.lib.eligible(h))


def resolved_goals(state):
    return tuple(resolve(t, state.env) for t in state.goals)


def signature(state):
    """Canonicalize unbound variables in obligations, keeping types and $d."""
    ids = {}

    def rec(t):
        t = chase(t, state.env)
        if isinstance(t, tuple):
            return tuple(rec(x) for x in t)
        if isinstance(t, int):
            return ids.setdefault(t, (len(ids), state.types[t]))
        return t

    goals = tuple(rec(x) for x in state.goals)
    pairs = []
    for x, y in state.constraints:
        for a in symbols(x, state.env):
            for b in symbols(y, state.env):
                if (isinstance(a, int) and a in ids) or (isinstance(b, int) and b in ids):
                    pairs.append((rec(a), rec(b)))
    return goals, frozenset(pairs)


def emit(arena, claim, sequence, label):
    """Recompile a successful public search into an isolated standard Metamath $p."""
    if not well_typed(arena, claim):
        raise ValueError("ill-typed public formula or variable conditions")
    game = Game(arena, claim)
    state = game.play(sequence)
    if state is None or state.goals:
        raise ValueError("cannot export incomplete proof")
    env = game.fill(state, lambda: None)
    if env is None:
        raise ValueError("incomplete disjoint-variable check")
    tv = dict(claim.types)
    for v in env.values():
        if isinstance(v, str) and v.startswith("scale-dummy-"):
            tv[v] = "var"
    f = {v: f"{label}.f{j}" for j, v in enumerate(tv)}
    h = [f"{label}.h{j}" for j in range(len(claim.facts))]
    type_of = arena.types | tv

    @lru_cache(None)
    def syntax(out, term):
        if isinstance(term, str) and term in tv:
            cast = () if out == tv[term] else (arena.casts[(out, tv[term])],)
            return (f[term], *cast)
        op = head(term)
        operator = type_of[op]
        children = term[1:] if isinstance(term, tuple) else ()
        if children and operator in arena.operators:
            r = arena.forms[operator]
            children = term
            args = r.pattern
        else:
            r = arena.forms[op]
            args = r.pattern[1:]
        if out != r.output_type or len(args) != len(children):
            raise ValueError("ill-typed syntax emission")
        ordered = dict(zip(args, children, strict=True))
        return (
            *[
                lab
                for hyp in arena.raw.assertions[r.label].floating
                for lab in syntax(hyp.expression[0], ordered[hyp.expression[1]])
            ],
            r.label,
        )

    it = iter(enumerate(sequence))

    def subtree():
        pos, token = next(it)
        if token.startswith("@"):
            return [h[int(token[1:])]]
        r = arena.compile(token, pos)
        pieces = {j: subtree() for j in arena.order[token]}
        proof = []
        j = 0
        for hyp in arena.raw.assertions[token].hypotheses:
            if hyp.kind == "$f":
                t = resolve(r.variables[hyp.expression[1]], env)
                proof.extend(syntax(hyp.expression[0], t))
            else:
                proof.extend(pieces[j])
                j += 1
        return [*proof, token]

    proof = subtree()
    if next(it, None) is not None:
        raise ValueError("trailing steps")
    lines = ["$" + "{"]
    lines += [f"$v {v} $. {f[v]} $f {t} {v} $." for v, t in tv.items()]
    d = set(claim.distinct)
    for v in tv.keys() - game.public.keys():
        d.update(tuple(sorted((v, b))) for b in tv if b != v)
    lines += [f"$d {x} {y} $." for x, y in sorted(d)]
    lines += [f"{k} $e |- {show(t)} $." for k, t in zip(h, claim.facts, strict=True)]
    lines += [f"{label} $p |- {show(claim.goal)} $= {' '.join(proof)} $.", "$}"]
    return "\n".join(lines) + "\n"


def check_target(raw, q):
    if (
        raw.kind != "$p"
        or raw.expression != ("|-", *tokens(q.goal))
        or tuple(h.expression[1:] for h in raw.essential)
        != tuple(tuple(tokens(t)) for t in q.facts)
        or any(h.expression[0] != "|-" for h in raw.essential)
        or raw.variable_types != dict(q.types)
        or set(raw.disjoints) != set(q.distinct)
    ):
        raise ValueError(f"changed target {raw.label}")


def export(arena, path, triples):
    """No references between siblings. Each proof built against the same snapshot."""
    targets = {}
    with Path(path).open("w", encoding="utf8", newline="\n") as f:
        f.write(arena.text)
        for label, q, path_steps in triples:
            if label in targets or label in arena.raw.assertions:
                raise ValueError("duplicate proof name")
            f.write(emit(arena, q, path_steps, label))
            targets[label] = q
    checked = TokenDatabase.from_file(path)
    if checked.verified_proofs != arena.raw.verified_proofs + len(targets):
        raise ValueError("missing certificate")
    for label, q in targets.items():
        check_target(checked.assertions[label], q)
    return dict(proofs=len(targets), library=arena.base, sha256=checksum(path))


def label_for(claim, steps):
    return "found." + key([claim.public(), steps])
