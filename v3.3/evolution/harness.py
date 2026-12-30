"""One model, three runtime decisions: admission, retrieval and agenda ordering."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from time import process_time

import numpy as np

from .decks import compact_order
from .estimate import choice_scores
from .features import context, goal_view, jaccard, relation
from .match import subsumes
from .search import Solver


@dataclass(frozen=True, slots=True)
class Decisions:
    extension: float = 0.5
    synergy: float = 1.0
    agenda: float = 0.55
    retrieve: int = 3
    rank_cap: int = 80

    def __post_init__(self):
        if (
            not 0 <= self.extension <= 1
            or self.synergy < 0
            or self.agenda < 0
            or self.retrieve < 1
            or self.rank_cap < 2
        ):
            raise ValueError("bad intervention")


def float_array(items):
    return np.asarray(items, dtype=np.float32)


def candidate_view(space, prior):
    return [space.derived(x, prior[:i]) for i, x in enumerate(prior)]


def priority(space, model, rates, history, pool, policy, settings, random_key=None, shrink=None):
    if len(pool) < 2:
        raise ValueError("need at least two options")
    members = np.array(list(combinations(range(len(pool)), 2)), dtype=np.int64)
    left, right = members.T
    short = np.argsort(compact_order(pool))
    tie = np.power(2.0, -short[left]) + np.power(2.0, -short[right])
    tag = np.array([x.q.tag() for x in pool])
    if policy == "uniform":
        if random_key is None:
            raise ValueError("missing random draw")
        from random import Random

        rng = Random(random_key)
        scores = np.array([rng.random() for _ in members])
    elif policy == "short":
        scores = tie
    else:
        prior = rates.lookup(tag)
        if policy in ("history", "table_mean"):
            mean = prior[:, 1] if policy == "table_mean" else prior[:, 0]
            other = prior[:, 4] if policy == "table_mean" else prior[:, 3]
            item = mean * (1 - settings.extension) + settings.extension * other
            scores = item[left] + item[right]
        else:
            views = [space.derived(x, history) for x in pool]
            ctx = context(views, candidate_view(space, history))
            single, h = model.items(float_array([v.vector for v in views]), float_array(ctx), prior)
            if shrink is not None:
                if shrink <= 0:
                    raise ValueError("positive smoothing weight required")
                strength = np.repeat(shrink / (prior[:, 6:] + shrink), 3, axis=-1)
                single = prior[:, :6] + strength * (single - prior[:, :6])
            y = single.reshape(len(views), 2, 3)
            output = 0 if policy in ("solo", "joint", "combined") else {"mean": 1, "last": 2}[policy]
            item = y[:, 0, output] * (1 - settings.extension) + y[:, 1, output] * settings.extension
            scores = item[left] + item[right]
            if policy in ("joint", "combined"):
                edges = float_array(
                    [[relation(views[i], views[j]), relation(views[j], views[i])] for i, j in members]
                )
                z = model.pairs(h, edges, (left, right))
                _, _, pair = choice_scores(prior, single, z, settings.extension, settings.synergy)
                scores += pair[:, 0] if policy == "joint" else pair.mean(axis=1)
    # Identical incremental redundancy screen for all policies. The chosen
    # pair is emitted in the order of the public heuristic, never by score.
    order = np.lexsort((-tie, -scores))
    checked = 0
    for n in order:
        a, b = map(int, members[n])
        if short[a] > short[b]:
            a, b = b, a
        checked += 1
        if subsumes(pool[a].q, pool[b].q, space.g.outputs) is None:
            return [a, b], dict(tested=checked, score=float(scores[n]))
    # If a pool has only equivalent outcomes, retain just its top first action.
    best = min(members[order[0]].tolist(), key=lambda x: short[x])
    return [best], dict(tested=checked, score=float(scores[order[0]]))


class Agenda:
    """Ephemeral search guide. A new instance (and a new root) for each goal."""

    def __init__(self, library, settings, mode):
        self.library = library
        self.settings = settings
        self.mode = mode
        self.root = True

    def __call__(self, query, current, types, allowed, available):
        at_root = self.root
        self.root = False
        if self.mode == "root" and not at_root:
            return {}
        if len(available) < 2:
            return {}
        lib = self.library
        # Keep the structural, symbol-agnostic index. Limit the number of
        # action representations scored if a metavariable matches many rules.
        cap = self.settings.rank_cap
        if len(available) > cap:
            known = [t for t in available if t >= lib.solver.n]
            selected = known[:cap] + available[: max(0, cap - len(known))]
        else:
            selected = available
        lib.stats.update(decisions=1, scored=len(selected))
        view = lib.space.inspect(query if at_root else goal_view(query, current, types))
        prepared = [lib.action(i) for i in selected]
        candidate = float_array([v[1] for v in prepared])
        features = float_array([relation(view, v[0]) for v in prepared])
        x = lib.model.encode(float_array(view.vector))
        pred = lib.model.relevance(x, candidate, features)[:, 3]
        z = self.settings.agenda * np.clip(pred - pred.mean(), -4.0, 4.0)
        return dict(zip(selected, z.tolist()))


class Library:
    def __init__(self, space, model, history):
        self.space = space
        self.model = model
        self.history = history
        self.solver = Solver(space.g, [x.q for x in history])
        self.actions = {}
        self.order = compact_order(history)
        self.views = None
        self.encoded = None
        self.stats = Counter()

    def action(self, idx):
        if idx not in self.actions:
            view = self.space.inspect(self.solver.table.clauses[idx])
            self.actions[idx] = (view, self.model.encode(float_array(view.vector)))
        return self.actions[idx]

    def retrieve(self, query, which, settings):
        if which == "full":
            return None
        k = settings.retrieve
        if len(self.history) <= k:
            return None
        if which == "short":
            selected = self.order[:k]
        else:
            if self.views is None:
                self.views = candidate_view(self.space, self.history)
            q = self.space.inspect(query)
            if which == "overlap":
                scores = np.asarray([jaccard(v.tokens, q.tokens) for v in self.views])
            elif which in ("effect", "gain", "safe", "cited"):
                if self.encoded is None:
                    self.encoded = self.model.encode(float_array([v.vector for v in self.views]))
                self.stats.update(retrievals=1, retrieved_candidates=len(self.views))
                rel = float_array([relation(q, v) for v in self.views])
                x = self.model.encode(float_array(q.vector))
                logits = self.model.relevance(x, self.encoded, rel)
                p = self.model.events(logits)
                scores = {
                    "effect": p[:, 0] - p[:, 1],
                    "gain": p[:, 0],
                    "safe": -p[:, 1],
                    "cited": p[:, 2],
                }[which]
            else:
                raise ValueError("unknown retrieval")
            rank = np.argsort(self.order)
            selected = np.lexsort((rank, -scores))[:k]
        return sum(1 << int(i) for i in selected)

    def solve(self, q, budget, settings, *, retrieve="full", guide="none"):
        if guide not in ("none", "root", "dynamic"):
            raise ValueError("unknown guide")
        start = process_time()
        mask = self.retrieve(q, retrieve, settings)
        agent = None if guide == "none" else Agenda(self, settings, guide)
        ans = self.solver.solve(q, budget, mask, guide=agent)
        self.stats.update(
            solved=int(bool(ans.path)),
            queries=1,
            expanded=ans.expanded,
            tested=ans.tested,
            cpu=process_time() - start,
        )
        if mask is not None and any(
            i >= self.solver.n and not mask & (1 << (i - self.solver.n)) for i in ans.path
        ):
            raise ValueError("proof used unselected rule")
        return ans, mask
