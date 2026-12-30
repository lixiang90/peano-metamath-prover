"""Public features for ranking real successors of a search state."""

from collections import Counter
from functools import lru_cache
from math import log1p

from .features import goal_view, relation
from .terms import normalize, terms


def normalized(x):
    return log1p(min(1e6, x))


@lru_cache(maxsize=8192)
def hypothesis(t, sorts):
    return normalize(t, (), sorts)[0]


def action(q, rules, idx):
    if idx >= 0:
        return rules[idx]
    return hypothesis(q.premises[-1 - idx], q.sorts)


def state_view(problem, turn):
    if not turn.address:
        return problem.query
    return goal_view(problem.query, turn.term, turn.state.types)


def surroundings(problem, turn):
    if not hasattr(problem, "visible"):
        q = problem.rigid
        problem.visible = (set(terms(q.goal)), {t for p in q.premises for t in terms(p)})
    return (*problem.visible, set(terms(turn.term)))


def attributes(visible, turn, move):
    """Properties observable immediately after one legal action. No search inside."""
    goals, facts, current = visible
    state = move.node
    total = rigid = free = links = partial = anchors = same = shrinking = attached = 0
    hit1 = hit2 = hit3 = top = peak = first = 0
    flexible = Counter()
    variables = set()
    rest = set()
    for j, (address, t) in enumerate(state.pending):
        here = 0
        holes = set()
        if isinstance(t, int):
            top += 1
        for u in terms(t):
            here += 1
            if isinstance(u, int):
                if u >= 0:
                    flexible[u] += 1
                    free += 1
                    holes.add(u)
                else:
                    variables.add(u)
                    rigid += 1
            else:
                hit1 += int(u in goals)
                hit2 += int(u in facts)
                hit3 += int(u in current)
        if j == 0:
            first = here
        peak = max(peak, here)
        links += len(rest & holes)
        rest.update(holes)
        partial += int(bool(holes))
        total += here
        anchors += int(t in goals)
        attached += int(t in facts)
        same += int(t in current)
        shrinking += int(t != turn.term and t in current)
    counts = [
        len(turn.state.pending),
        len(state.pending),
        len(turn.address),
        len(turn.state.steps),
        len(turn.state.types),
        len(state.env) - len(turn.state.env),
        len(state.dv),
        move.generated,
        move.satisfied,
        total,
        first,
        peak,
        free,
        rigid,
        len(flexible),
        len(variables),
        max(flexible.values(), default=0),
        links,
        partial,
        top,
        anchors,
        attached,
        same,
        shrinking,
        hit1,
        hit2,
        hit3,
    ]
    return [
        float(move.idx < 0),
        float(move.rank),
        *map(normalized, counts),
        free / total,
        rigid / total,
        partial / len(state.pending),
        hit1 / total,
        hit2 / total,
        hit3 / total,
        float(not flexible),
    ]


def decision_rows(space, problem, turn, moves):
    visible = surroundings(problem, turn)
    view = space.inspect(state_view(problem, turn))
    actions = []
    relation_rows = []
    features = []
    for move in moves:
        a = action(problem.query, problem.solver.table.clauses, move.idx)
        b = space.inspect(a)
        actions.append(b)
        relation_rows.append(relation(view, b))
        features.append(attributes(visible, turn, move))
    return view, actions, relation_rows, features
