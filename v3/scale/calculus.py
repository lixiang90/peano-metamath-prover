"""Typed proof-tree construction with deferred instantiation.

Statements are prefix trees. Atoms are strings, metavariables are integers
fresh for each rule application, applications are tuples (operator, *arguments).
A public variable, including a public operator variable, is always rigid.
"""

from dataclasses import dataclass, replace
from functools import lru_cache

from metamath_generator.model import Node
from neural_prover.environment import Tactic
from .ordering import binding_order, rearrange


def encode(node, names):
    head = names.get(node.op, node.op)
    return (head, *(encode(c, names) for c in node.args)) if node.args else head


def chase(t, env):
    while isinstance(t, int) and t in env:
        t = env[t]
    return t


def occurs(v, t, env):
    t = chase(t, env)
    if isinstance(t, tuple):
        return any(occurs(v, a, env) for a in t)
    return v == t


def resolve(t, env):
    t = chase(t, env)
    return tuple(resolve(a, env) for a in t) if isinstance(t, tuple) else t


def node(t):
    if isinstance(t, tuple):
        return Node(t[0], tuple(node(a) for a in t[1:]))
    if not isinstance(t, str):
        raise ValueError("unresolved substitution")
    return Node(t)


def symbols(t, env):
    t = chase(t, env)
    if isinstance(t, tuple):
        for a in t:
            yield from symbols(a, env)
    else:
        yield t


@dataclass(frozen=True, slots=True)
class Rule:
    label: str
    variables: dict
    types: dict
    conclusion: object
    hypotheses: tuple
    distinct: tuple


class Library:
    def __init__(self, index, major=False):
        self.rules = {r.name: r for rs in index.rules.values() for r in rs}
        self.types = {h: t for h, (t, _) in index.syntax.items()}
        self.outputs = {t: u for t, (u, _) in index.operators.items()}
        self.labels = tuple(sorted(self.rules))
        self.arities = {n: len(r.hypotheses) for n, r in self.rules.items()}
        self.major = major
        self.order = {
            n: (binding_order(r) if major else tuple(range(len(r.hypotheses))))
            for n, r in self.rules.items()
        }

    def original(self, path):
        return rearrange(path, self.order, inverse=True) if self.major else list(path)

    @lru_cache(maxsize=32768)
    def compile(self, label, position):
        r = self.rules[label]
        # Use a stride larger than any rule's mandatory variable count.
        names = {n: 256 * position + i for i, n in enumerate(sorted(r.variable_types))}
        if len(names) > 256:
            raise ValueError("too many variables")
        return Rule(
            label,
            names,
            {v: r.variable_types[n] for n, v in names.items()},
            encode(r.conclusion.args[0], names),
            tuple(
                encode(r.hypotheses[i].expr.args[0], names) for i in self.order[label]
            ),
            tuple((names[x], names[y]) for x, y in sorted(r.d_constraints)),
        )


@dataclass(frozen=True, slots=True)
class State:
    goals: tuple
    env: dict
    types: dict
    constraints: tuple
    path: tuple


DEFAULTS = {
    "term": "0",
    "wff": ("=", "0", "0"),
    "QUANT": "forall",
    "LOGBINOP": "implies",
    "BINOP": "+",
    "BINPRED": "=",
}


def with_dummies(target, actions):
    """Declare local $f variables only in the proof scope.

    A variable omitted from both the target and the public $e's is optional in
    Metamath. No new constraint between mandatory variables is permitted.
    """
    extra = {
        n.op
        for t in actions
        for _, x in t.substitution
        for n in x.walk()
        if n.op.startswith("scale-dummy-") and n.op not in target.variable_types
    }
    if not extra:
        return target
    types = {**target.variable_types, **dict.fromkeys(sorted(extra), "var")}
    pairs = {tuple(sorted((a, b))) for a in extra for b in types if a != b}
    return replace(
        target, variable_types=types, d_constraints=target.d_constraints | pairs
    )


class Problem:
    def __init__(self, lib, target):
        self.lib = lib
        self.target = target
        self.public = target.variable_types
        self.facts = tuple(encode(h.expr.args[0], {}) for h in target.hypotheses)
        self.fact_set = set(self.facts)
        self.types = {**lib.types, **self.public}
        self.distinct = target.d_constraints
        self.root = State((encode(target.conclusion.args[0], {}),), {}, {}, (), ())
        self.hyp = tuple(f"@{j}" for j in range(len(self.facts)))

    def unify(self, a, b, env, types):
        """In-place on a fresh branch. Meet term with var at var, also for meta/meta."""
        todo = [(a, b)]
        while todo:
            left, right = todo.pop()
            left, right = chase(left, env), chase(right, env)
            if left == right:
                continue
            if isinstance(right, int) and not isinstance(left, int):
                left, right = right, left
            if isinstance(left, int):
                lhs = types[left]
                if isinstance(right, int):
                    rhs = types[right]
                    if lhs == "var" and rhs == "term":
                        env[right] = left
                        continue
                elif isinstance(right, tuple):
                    op = chase(right[0], env)
                    top = types[op] if isinstance(op, int) else self.types[op]
                    rhs = self.lib.outputs.get(top, top)
                    if occurs(left, right, env):
                        return False
                else:
                    rhs = self.types[right]
                if lhs != rhs and not (lhs == "term" and rhs == "var"):
                    return False
                env[left] = right
            elif (
                isinstance(left, tuple)
                and isinstance(right, tuple)
                and len(left) == len(right)
            ):
                todo.extend(zip(reversed(left), reversed(right)))
            else:
                return False
        return True

    def legal(self, pairs, env):
        """Check all currently fixed public symbols; unknowns will be checked again."""
        for x, y in pairs:
            left = [t for t in symbols(x, env) if t in self.public]
            if not left:
                continue
            for b in symbols(y, env):
                if b in self.public and any(
                    (a, b) not in self.distinct and (b, a) not in self.distinct
                    for a in left
                ):
                    return False
        return True

    def apply(self, state, label):
        goal = state.goals[0]
        env = state.env.copy()
        types = state.types
        pairs = state.constraints
        if label.startswith("@"):
            if label not in self.hyp:
                return None
            conclusion = self.facts[int(label[1:])]
            children = ()
        elif label in self.lib.rules:
            rule = self.lib.compile(label, len(state.path))
            types = types | rule.types
            conclusion = rule.conclusion
            children = rule.hypotheses
            pairs += rule.distinct
        else:
            return None
        if not self.unify(goal, conclusion, env, types) or not self.legal(pairs, env):
            return None
        return State(
            children + state.goals[1:], env, types, pairs, state.path + (label,)
        )

    def fill(self, state, spend):
        # A still-unconstrained variable of sort var can use an optional floating
        # hypothesis. The proof scope is discarded when exporting a theorem.
        env = dict(state.env)
        unknown = [v for v in state.types if v not in env]
        for v in unknown:
            typ = state.types[v]
            if typ != "var":
                env[v] = DEFAULTS[typ]
        binders = [v for v in unknown if v not in env]
        for i, v in enumerate(binders):
            spend()
            name = f"scale-dummy-{i}"
            if name in self.types:
                raise ValueError("name collision")
            env[v] = name
        if not self.legal(state.constraints, env):
            return None
        for a, b in state.constraints:
            if any(
                t.startswith("scale-dummy-")
                for t in set(symbols(a, env)).intersection(symbols(b, env))
            ):
                return None
        return env

    def materialize(self, state, spend=lambda: None):
        """Resolve substitutions and prune derivations of already available facts.

        Remaining actions are in exactly the order the repository's unmodified
        BackwardEnvironment uses for the final replay.
        """
        if state.goals:
            return None
        env = self.fill(state, spend)
        if env is None:
            return None
        actions, intermediates = [], []
        path = iter(enumerate(state.path))

        def visit(skip=False, depth=1, location=()):
            i, label = next(path)
            if label.startswith("@"):
                return 0
            r = self.lib.compile(label, i)
            goal = resolve(r.conclusion, env)
            skip = skip or goal in self.fact_set
            if not skip:
                mapping = {n: node(resolve(v, env)) for n, v in r.variables.items()}
                actions.append((location, Tactic.create(label, mapping)))
                if depth > 1 and r.hypotheses:
                    intermediates.append(str(node(goal)))
            values = [
                visit(skip, depth + 1, location + (j,)) for j in self.lib.order[label]
            ]
            return 0 if skip else 1 + max(values, default=0)

        height = visit()
        if next(path, None) is not None or not actions:
            raise ValueError("malformed closed proof tree")
        return tuple(t for _, t in sorted(actions)), height, intermediates

    def replay(self, program):
        state = self.root
        for step in program:
            if not state.goals:
                return None
            state = self.apply(state, step)
            if state is None:
                return None
        return self.materialize(state)
