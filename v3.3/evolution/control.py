"""Score only distinct, legal post-unification choices in a live search."""

from collections import Counter
from math import log
from random import Random
from time import process_time

import numpy as np

from .board import Board
from .branching import action, attributes, state_view, surroundings
from .decks import compact_order
from .features import jaccard, relation
from .harness import Library, float_array
from .ledger import seed_of


def empirical(table):
    chosen = sum(t["chosen"] for t in table.values())
    n = sum(t["options"] for t in table.values())
    p = chosen / n
    origin = log(p / (1 - p))
    return {
        k: log((t["chosen"] + 2 * p) / (t["options"] - t["chosen"] + 2 * (1 - p))) - origin
        for k, t in table.items()
    }


class Guidance:
    def __init__(self, library, query, spec, kind):
        self.library = library
        self.spec = spec
        self.mode = kind
        if kind == "shuffle":
            self.rng = Random(seed_of(query.tag(), "permutation"))

    def __call__(self, problem, turn, moves):
        controller = self.library
        mode = self.mode
        cfg = self.spec
        counts = controller.stats
        counts.update(opportunities=1)
        if mode == "initial" and turn.address:
            return {}
        limit = cfg.rank_cap
        if len(moves) > limit or mode in ("selective", "close"):
            moves = sorted(moves, key=lambda m: (m.rank, m.idx))[:limit]
        if mode in ("selective", "close") and moves[1].rank - moves[0].rank > (
            1.0 if mode == "selective" else 0.32
        ):
            return {}
        ids = [m.idx for m in moves]
        space = controller.space
        model = controller.model
        if mode in ("early", "cascade", "rootfull"):
            if not hasattr(controller, "exit"):
                from .rapid import Exit

                controller.exit = Exit(controller)
            local = controller.exit.scores(problem, turn, moves)
            mean = sum(local) / len(moves)
            delta = {i: cfg.agenda * max(-4.0, min(4.0, v - mean)) for i, v in zip(ids, local)}
            use = mode == "early" or (mode == "rootfull" and turn.address)
            if mode == "cascade":
                leaders = sorted(m.rank - delta[m.idx] for m in moves)
                use = leaders[1] - leaders[0] >= 0.7
            counts.update(early_calls=1)
            if use:
                counts.update(decisions=1, scored=len(moves))
                return delta
            mode = "fork"
        if mode == "frequency":
            scores = np.array([controller.frequency(i) for i in ids], dtype=np.float32)
        else:
            curr = space.inspect(state_view(problem, turn))
            views = [controller.choice(problem.query, i) for i in ids]
            if mode == "overlap":
                scores = np.array([jaccard(curr.tokens, v.tokens) for v in views], dtype=np.float32)
            else:
                if mode not in ("legal", "fork", "selective", "close", "initial", "shuffle"):
                    raise KeyError(mode)
                rows = float_array([relation(curr, v) for v in views])
                if mode == "legal":
                    features = None
                else:
                    existing = surroundings(problem, turn)
                    features = float_array([attributes(existing, turn, m) for m in moves])
                candidates = controller.vectors(views)
                x = model.encode(float_array(curr.vector))
                scores = model.relevance(x, candidates, rows, features)[:, 3]
                counts.update(calls=1)
                if mode == "shuffle":
                    self.rng.shuffle(scores)
        counts.update(decisions=1, scored=len(moves))
        adjusted = cfg.agenda * np.clip(scores - scores.mean(), -4.0, 4.0)
        return dict(zip(ids, adjusted.tolist()))


class Controller(Library):
    def __init__(self, space, model, history, rigid=True):
        self.pointwise = False
        self.space = space
        self.model = model
        self.history = history
        self.solver = Board(space.g, [x.q for x in history], rigid=rigid)
        self.cache = {}
        self.counts = {}
        self.order = compact_order(history)
        self.views = None
        self.encoded = None
        self.stats = Counter()

    def frequency(self, i):
        if i not in self.counts:
            key = "@" if i < 0 else self.solver.table.clauses[i].tag()
            self.counts[i] = self.model.empirical.get(key, 0.0)
        return self.counts[i]

    def choice(self, q, idx):
        return self.space.inspect(action(q, self.solver.table.clauses, idx))

    def vectors(self, views):
        need = [v for v in views if v.q not in self.cache]
        if need:
            if self.pointwise:
                # During subset interventions, a cache miss must not change
                # floating-point rounding through a different batch size.
                values = [self.model.encode(float_array(v.vector)) for v in need]
            else:
                values = self.model.encode(float_array([v.vector for v in need]))
            for v, x in zip(need, values, strict=True):
                self.cache[v.q] = x
        return float_array([self.cache[v.q] for v in views])

    def solve(self, q, budget, settings, *, retrieve="full", guide="none"):
        start = process_time()
        mask = self.retrieve(q, retrieve, settings)
        agent = None if guide == "none" else Guidance(self, q, settings, guide)
        result = self.solver.solve(q, budget, mask, guide=agent)
        self.stats.update(
            solved=int(bool(result.path)),
            queries=1,
            expanded=result.expanded,
            tested=result.tested,
            cpu=process_time() - start,
        )
        if mask is not None and any(
            i >= self.solver.n and not mask & (1 << (i - self.solver.n)) for i in result.path
        ):
            raise ValueError("proof crossed retrieval boundary")
        return result, mask
