"""One proof prefix per expansion. Only the ordering and selection of legal moves vary."""

from dataclasses import dataclass
from heapq import heappush, heappop
from math import exp, log
from .calculus import resolve, symbols


@dataclass(frozen=True)
class Strategy:
    kind: str
    width: int = 10
    action_cost: float = 0.08
    pending: float = 0.0
    mask: float = 0.0
    length: float = 0.0
    feasible: bool = False
    commit_facts: bool = False
    discrepancy: float = 0.0
    reserve: float = 0.0


STRATEGIES = {
    "reserve4": Strategy("neural", feasible=True, reserve=4),
    "reserve7": Strategy("neural", feasible=True, reserve=7),
    "reserve10": Strategy("neural", feasible=True, reserve=10),
    "greedy": Strategy("neural", width=1),
    "policy": Strategy("neural"),
    "legal": Strategy("neural", mask=1.0),
    "hybrid": Strategy("neural", mask=0.55, length=0.3),
    "depth": Strategy("neural", mask=0.5, length=0.8, action_cost=0.03),
    "narrow": Strategy("neural", width=4, mask=0.7, length=0.6, action_cost=0.08),
    "finish": Strategy("neural", width=8, mask=0.8, length=0.65, pending=0.25),
    "first": Strategy("neural", width=6, action_cost=0, feasible=True, discrepancy=1),
    "follow": Strategy(
        "neural",
        width=6,
        action_cost=0,
        feasible=True,
        commit_facts=True,
        discrepancy=1,
    ),
    "pair": Strategy(
        "neural",
        width=2,
        action_cost=0,
        feasible=True,
        commit_facts=True,
        discrepancy=1,
    ),
    "pivot": Strategy(
        "neural",
        width=3,
        mask=0.76,
        action_cost=0.025,
        feasible=True,
        commit_facts=True,
        length=0.75,
        pending=0.18,
    ),
    "prefer": Strategy(
        "neural",
        width=4,
        mask=0.80,
        action_cost=0.02,
        feasible=True,
        commit_facts=True,
        length=0.68,
        pending=0.14,
        discrepancy=0.47,
    ),
    "margin": Strategy(
        "neural",
        width=6,
        mask=0.85,
        action_cost=0.012,
        length=0.5,
        pending=0.12,
        feasible=True,
        commit_facts=True,
        discrepancy=0.84,
    ),
    "feasible": Strategy(
        "neural", width=8, mask=0.8, length=0.65, pending=0.25, feasible=True
    ),
    "tight": Strategy(
        "neural",
        width=5,
        action_cost=0.035,
        mask=0.85,
        length=0.82,
        pending=0.65,
        feasible=True,
        commit_facts=True,
    ),
    "guided": Strategy(
        "neural",
        width=8,
        action_cost=0.04,
        mask=0.75,
        length=0.7,
        pending=0.25,
        feasible=True,
        commit_facts=True,
    ),
    "breadth": Strategy("neural", width=16, mask=0.2, length=0.6),
    "short": Strategy("short", width=16),
    "match": Strategy("match", width=16),
}


class Limit(Exception):
    pass


def head(t):
    return t[0] if isinstance(t, tuple) else t


def estimate(problem, state, kind):
    """Training-free estimate of remaining obligations.

    A rigid head with matching facts is cheaper than an unrelated head. Exact
    hypotheses cost less still. A completely unspecified goal is penalized.
    """
    total = 0.0
    for goal in state.goals:
        expr = resolve(goal, state.env)
        if expr in problem.fact_set:
            total += 0.1
            continue
        root = head(expr)
        size = sum(1 for _ in symbols(expr, {}))
        if kind == "short":
            total += 1.0 + 0.02 * size
        elif isinstance(expr, int):
            total += 1.7
        else:
            matched = any(head(f) == root for f in problem.facts)
            free = sum(isinstance(a, int) for a in symbols(expr, {}))
            total += (0.8 if matched else 1.45) + 0.05 * size + 0.08 * free
    return total


class Frontier:
    def __init__(self, problem, config, cap):
        self.p = problem
        self.config = config
        self.cap = cap
        self.queue = [(0.0, 0, 0.0, problem.root)]
        self.counter = 0
        self.expanded = self.checks = self.instances = 0
        self.solution = None
        self.limited = False
        self.choice = None

    @property
    def work(self):
        return self.checks + self.instances

    @property
    def live(self):
        # Every pending leaf consumes at least one more expansion, even if
        # it is a hypothesis. Discard a prefix once it cannot fit any more.
        if self.config.feasible:
            while (
                self.queue
                and self.expanded + len(self.queue[0][-1].goals) > self.cap[0]
            ):
                heappop(self.queue)
        return (
            bool(self.queue)
            and self.solution is None
            and not self.limited
            and self.expanded < self.cap[0]
            and self.work < self.cap[1]
        )

    def spend(self, inst=True):
        if self.work >= self.cap[1]:
            raise Limit
        if inst:
            self.instances += 1
        else:
            self.checks += 1

    def expand(self, ranking=None, remaining=None):
        if not self.live:
            raise ValueError("closed search")
        if self.config.reserve:
            if remaining is None or self.expanded:
                raise ValueError("an initial length estimate is required")
            # Commit to the most likely continuation when few extra steps
            # are available. This choice is made exactly once, at the root.
            name = "pair" if remaining + self.config.reserve >= self.cap[0] else "pivot"
            self.choice = {"branch": name, "estimated": round(remaining, 4)}
            self.config = STRATEGIES[name]
        self.expanded += 1
        _, _, cost, state = heappop(self.queue)
        c = self.config
        neural = c.kind == "neural"
        if neural != (ranking is not None):
            raise ValueError("missing or extraneous policy")
        if not neural:
            ranking = ((label, 0.0) for label in (*self.p.hyp, *self.p.lib.labels))
        elif c.commit_facts:
            goal = resolve(state.goals[0], state.env)
            if goal in self.p.fact_set:
                ranking = [(self.p.hyp[self.p.facts.index(goal)], 0.0)]
        proposals = []
        try:
            for label, score in ranking:
                self.spend(False)
                child = self.p.apply(state, label)
                if child is None:
                    continue
                self.spend()
                if not child.goals:
                    if self.p.materialize(child, self.spend):
                        self.solution = child
                        return
                    continue
                used = self.expanded if c.feasible else len(child.path)
                if used + len(child.goals) > self.cap[0]:
                    continue
                if not neural:
                    score = -(
                        estimate(self.p, child, c.kind) + 0.15 * label.startswith("@")
                    )
                proposals.append((child, score))
                if neural and len(proposals) >= c.width:
                    break
        except Limit:
            self.limited = True
            return
        if not proposals:
            return
        if neural:
            # If mask > 0, discount probability placed on an impossible continuation.
            z = proposals[0][1] + log(
                sum(exp(x - proposals[0][1]) for _, x in proposals)
            )
        else:
            proposals.sort(key=lambda x: -x[1])
        for rank, (child, score) in enumerate(proposals[: c.width]):
            if neural:
                g = cost - score + c.mask * z + c.action_cost
                if c.discrepancy:
                    # Charge departures from the first legal prediction. When
                    # the weight is one, the preferred continuation is free.
                    gap = proposals[0][1] - score + 0.05 * rank
                    g = (1 - c.discrepancy) * g + c.discrepancy * (cost + gap)
                priority = (g + c.pending * len(child.goals)) / (
                    len(child.path) ** c.length
                )
            else:
                g = cost + (0.06 if child.path[-1].startswith("@") else 0.38)
                priority = g - score
            self.counter += 1
            heappush(self.queue, (priority, self.counter, g, child))

    def result(self):
        if self.live or self.expanded > self.cap[0] or self.work > self.cap[1]:
            raise ValueError("invalid or unfinished search")
        return {
            **(self.choice or {}),
            "won": self.solution is not None,
            "program": self.p.lib.original(self.solution.path) if self.solution else [],
            "expanded": self.expanded,
            "checks": self.checks,
            "instances": self.instances,
            "work": self.work,
            "limited": self.limited,
        }
