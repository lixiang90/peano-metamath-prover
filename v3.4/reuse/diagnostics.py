"""Check actual proof use after expansion, including contexts and route overlap."""

from dataclasses import dataclass
from itertools import combinations

from evolution.proof import Derivation, replay
from evolution.terms import normalize, replace, subst

from .cuts import tree
from .evidence import unrelated
from .tail import flatten


def embeds(needle, tree_):
    """Deliberately conservative program overlap: each open leaf is a wildcard."""

    def fits(a, b):
        if a[0] < 0:
            return True
        return a[0] == b[0] and all(fits(x, y) for x, y in zip(a[1], b[1], strict=True))

    return fits(needle, tree_) or any(embeds(needle, t) for t in tree_[1])


def ancestor_repeat(g, flat, record=None):
    """Detect a proof branch re-proving its own conclusion after substitution."""
    sorts, env, actions, dv = record if record is not None else replay(g, g.blueprints, flat)
    active = []
    todo = [0]
    for i, gap in actions:
        d = todo.pop()
        if i < 0:
            continue
        del active[d:]
        r = g.blueprints[i].statement.shifted(gap)
        goal = subst(r.goal, env)
        if goal in active:
            return True
        active.append(goal)
        todo.extend([d + 1] * len(r.premises))
    return False


def outer(g, prior, path, marker):
    """Open the historical macros but leave a hole for the tested rule.

    Every reference to a local hypothesis is -1, and every residual gap is -2.
    Multiple uses of an old macro parameter are expanded with multiplicity.
    """
    first = len(g.blueprints)
    stack = []
    for v in reversed(path):
        if v < 0:
            stack.append((-1,))
        elif v < first:
            children = [stack.pop() for _ in g.blueprints[v].statement.premises]
            stack.append((v, *(x for seq in children for x in seq)))
        elif v < first + len(prior):
            d = prior[v - first]
            children = [stack.pop() for _ in d.q.premises]
            stack.append(tuple(x for t in d.path for x in ((t,) if t >= 0 else children[-1 - t])))
        else:
            idx, arity = marker
            if v != idx:
                raise ValueError("unrecognized extra rule")
            children = [stack.pop() for _ in range(arity)]
            if any(seq != (-1,) for seq in children):
                raise ValueError("nonterminal intervention")
            stack.append((-2,))
    if len(stack) != 1:
        raise ValueError("unbalanced context")
    return stack[0]


def atom_instance(q, d, idx, reconstruction):
    """Canonical actual application, not the rule's generic schema or target tag."""
    types, env, actions, _ = reconstruction
    gaps = [gap for j, gap in actions if j == idx]
    if len(gaps) != 1:
        raise ValueError("ambiguous use")
    r = d.q.shifted(gaps[0])
    n = len(q.sorts)
    ids = {-i - 1: i for i in range(n)}
    ids.update({j: n + j for j in range(len(types))})
    terms = [replace(subst(t, env), ids) for t in r.expressions]
    return normalize(terms[0], tuple(terms[1:]), q.sorts + tuple(types))[0].tag()


@dataclass(frozen=True)
class Event:
    target: int
    batch: int
    mode: str
    context: tuple
    instance: str
    overlap: bool
    cycle: bool
    prior: bool
    new_shape: bool

    @property
    def external(self):
        return sum(k >= 0 for k in self.context)

    def public(self):
        return (
            self.target,
            self.batch,
            self.mode,
            self.context,
            self.instance,
            self.overlap,
            self.cycle,
            self.prior,
            self.new_shape,
        )


def inspect(
    g, db, prior, entries, arity, problem, witness, source, index, path, k, q_old=False, new_shape=False
):
    d = entries[index]
    book = [*prior, *entries]
    offset = len(g.blueprints) + len(prior)
    derivation = Derivation(problem, path)
    proof = replay(g, db, derivation)
    applied = atom_instance(problem, d, offset + index, proof)
    outside = outer(g, prior, path, (offset + index, len(d.q.premises)))
    full = flatten(g, book, problem, path)
    rec = replay(g, g.blueprints, full)
    if -2 not in outside or any(-1 - j not in full.path for j in range(len(problem.premises))):
        return None
    cycle = ancestor_repeat(g, full, rec)
    overlap = embeds(tree(arity, d.path), tree(arity, witness))
    return Event(k, *source, outside, applied, overlap, cycle, q_old, new_shape)


def classify(g, qs, events, half):
    """Existential criteria are tested on a common pair, never on unrelated flags."""
    out = {}
    for a, b in combinations(events, 2):
        if not unrelated(g, qs, a, b):
            continue
        pair = [a.target, b.target]
        cross = a.mode != b.mode
        repeat = (a.batch < half) != (b.batch < half)
        substitution = a.instance != b.instance
        fresh = not a.prior and not b.prior
        clean = not (a.cycle or b.cycle)
        route = not (a.overlap or b.overlap)
        nontrivial = min(a.external, b.external) >= 2
        distinct_head = a.context[0] != b.context[0]
        for field, passes in (
            ("independent", True),
            ("replicated", repeat),
            ("different", substitution),
            ("cross", cross),
            ("untaught", fresh),
            ("changed_route", route),
            ("acyclic", clean),
            ("depth", nontrivial),
            ("root", distinct_head),
            ("diverse", cross and substitution and repeat),
            ("strong", cross and substitution and repeat and fresh and nontrivial and clean),
            ("detour", cross and substitution and repeat and fresh and nontrivial and clean and route),
            (
                "disparate",
                cross
                and substitution
                and repeat
                and fresh
                and nontrivial
                and clean
                and route
                and distinct_head,
            ),
        ):
            if passes:
                out.setdefault(field, pair)
        if "disparate" in out:
            break
    return out
