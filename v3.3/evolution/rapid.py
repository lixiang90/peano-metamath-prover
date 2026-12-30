"""Low-latency exit from the shared clause encoder.

A trained readout converts one rule's embedding into a small vector of
coefficients. The search only computes summary statistics of each actual
successor and takes a dot product. Coefficients are cached by the controller.
No training data or estimated occurrence counts are read by this exit.
"""

from functools import lru_cache
from math import log1p
from operator import mul

from .predict import act
from .terms import terms

# Indices in branching.attributes. The tests check numerical equality of
# these columns for real choices with all the possible legal alternatives.
COLUMNS = (*range(16), 20, 21, 22, 23, 24, 25, 29, 30, 31, 35)


def coefficients(model, encoded):
    import numpy as np

    x = act(model.layer("early", encoded))
    y = model.layer("coeff", x)
    h = y[..., :-1] / model.w["cheap_sd"]
    c = y[..., -1] - (h * model.w["cheap_avg"]).sum(-1)
    return np.concatenate((h, c[..., None]), axis=-1)


@lru_cache(maxsize=16384)
def counts(t):
    if isinstance(t, int):
        return (1, int(t >= 0), int(t < 0))
    size = 1
    free = rigid = 0
    for x in t[1:]:
        c, f, r = counts(x)
        size += c
        free += f
        rigid += r
    return size, free, rigid


@lru_cache(maxsize=4096)
def contents(t):
    return frozenset(terms(t))


def lightweight(visible, turn, m):
    goals, facts, now = visible
    total = peak = partial = top = free = rigid = anchors = attached = same = smaller = 0
    nxt = m.node
    pending = nxt.pending
    for i, (_, t) in enumerate(pending):
        n, a, b = counts(t)
        total += n
        if not i:
            first = n
        peak = max(peak, n)
        partial += a > 0
        top += isinstance(t, int)
        free += a
        rigid += b
        anchors += t in goals
        attached += t in facts
        if t in now:
            same += 1
            smaller += t != turn.term
    p = turn.state
    return (
        float(m.idx < 0),
        m.rank,
        log1p(len(p.pending)),
        log1p(len(pending)),
        log1p(len(turn.address)),
        log1p(len(p.steps)),
        log1p(len(p.types)),
        log1p(len(nxt.env) - len(p.env)),
        log1p(len(nxt.dv)),
        log1p(m.generated),
        log1p(m.satisfied),
        log1p(total),
        log1p(first),
        log1p(peak),
        log1p(free),
        log1p(rigid),
        log1p(partial),
        log1p(top),
        log1p(anchors),
        log1p(attached),
        log1p(same),
        log1p(smaller),
        free / total,
        rigid / total,
        partial / len(pending),
        float(not free),
        1.0,
    )


class Exit:
    def __init__(self, controller):
        self.controller = controller
        self.cache = {}

    def weights(self, idx):
        key = max(-1, idx)
        if key not in self.cache:
            import numpy as np

            net = self.controller.model
            if key < 0:
                code = np.zeros(net.w["enc2.bias"].shape, dtype=np.float32)
            else:
                q = self.controller.solver.table.clauses[idx]
                data = self.controller.space.inspect(q)
                code = net.encode(np.asarray(data.vector, dtype=np.float32))
            self.cache[key] = tuple(coefficients(net, code).tolist())
            self.controller.stats["encoded_rules"] += 1
        return self.cache[key]

    def scores(self, problem, turn, moves):
        if not hasattr(problem, "quick_goals"):
            q = problem.rigid
            problem.quick_goals = contents(q.goal), frozenset(t for p in q.premises for t in contents(p))
        vis = (*problem.quick_goals, contents(turn.term))
        return [sum(map(mul, self.weights(m.idx), lightweight(vis, turn, m))) for m in moves]
