"""Make a coarser *observation* for the network, preserving all real obligations.

A self-contained expression is treated as opaque at every occurrence.  This is
only a hint.  Unification, distinct variables, and proof export still operate
on the original problem. There is no lookup of training or evaluation examples.
"""

from collections import Counter

from .calculus import symbols
from .permutation import permute


def subtrees(t):
    yield t
    if isinstance(t, tuple):
        for child in t[1:]:
            yield from subtrees(child)


def candidate(problem):
    goal = problem.root.goals[0]
    trees = (goal, *problem.facts)
    counts = Counter(t for tree in trees for t in subtrees(tree))
    whole = Counter(
        x for tree in trees for x in symbols(tree, {}) if x in problem.public
    )
    choices = []
    for part in dict.fromkeys(subtrees(goal)):
        if not isinstance(part, tuple):
            continue
        # Avoid erasing the goal's top operation, except for repeated formulas.
        repeats = counts[part]
        if part == goal and repeats < 2:
            continue
        top = problem.types[part[0]]
        kind = problem.lib.outputs.get(top, top)
        words = list(symbols(part, {}))
        if len(words) < 3 or kind not in ("term", "wff"):
            continue
        local = Counter(x for x in words if x in problem.public)
        if not local or any(whole[x] != repeats * n for x, n in local.items()):
            continue
        # Prefer an independent subtree which saves the most repeated material.
        choices.append(((len(words) - 1) * (repeats - 0.75), part, kind, set(local)))
    return max(choices, key=lambda x: x[0]) if choices else None


def abstract(item, problem):
    opt = candidate(problem)
    if not opt:
        return item
    _, part, kind, leaves = opt
    fresh = "opaque"
    if fresh in problem.types:
        raise ValueError("abstraction must use a fresh variable")

    def flatten(t):
        if t == part:
            yield fresh
        elif isinstance(t, tuple):
            yield t[0]
            for arg in t[1:]:
                yield from flatten(arg)
        else:
            yield t

    obs = item["observation"]
    types = {k: v for k, v in problem.public.items() if k not in leaves}
    types[fresh] = kind
    # Only keep pairs satisfied under the reverse substitution.
    pairs = {tuple(sorted((x, y))) for x, y in obs["disjoints"]}
    remaining = {pair for pair in pairs if leaves.isdisjoint(pair)}
    for x in types:
        if x != fresh and all(tuple(sorted((x, y))) in pairs for y in leaves):
            remaining.add(tuple(sorted((x, fresh))))
    view = dict(
        goal=" ".join(flatten(problem.root.goals[0])),
        premises=[" ".join(flatten(t)) for t in problem.facts],
        variable_types=types,
        disjoints=sorted(remaining),
        proved_intermediates=[],
    )
    return dict(item, observation=permute(view, range(len(problem.facts))))
