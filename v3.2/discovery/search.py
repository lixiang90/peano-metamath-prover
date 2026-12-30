"""Shared finite-budget backward search over typed Metamath actions.

The frontier is a best-first queue. A generated, proved rule enters through
the same interface as a source rule. Outcomes require a fully closed state.
"""

from dataclasses import dataclass
import heapq
from math import log1p

from .core import State, head, resolve, resolved_goals, signature, size, tokens


@dataclass(slots=True)
class Option:
    step: str
    after: State
    goals: tuple
    sig: tuple
    cost: float
    attrs: tuple


@dataclass(slots=True)
class Outcome:
    won: bool
    path: tuple
    expanded: int
    work: int
    reason: str

    def row(self):
        return dict(
            won=self.won, path=self.path, expanded=self.expanded, work=self.work, reason=self.reason
        )


def initialize(game):
    game.fact_heads = {head(t) for t in game.facts}
    game.fact_tokens = set(tokens(game.facts))
    game.start_tokens = set(tokens(game.target.goal)) | game.fact_tokens
    return game


def legal(game, state, remaining=16000, *, shortcuts=False):
    """Enumerate independently of search scores. Return the exact rule work used."""
    before = resolve(state.goals[0], state.env)
    all_goals = resolved_goals(state)
    opts = []
    signatures = set()
    work = 0
    if not hasattr(game, "fact_heads"):
        initialize(game)
    if shortcuts and before in game.fact_set:
        labels = [game.hyp[game.facts.index(before)]]
    else:
        labels = game.actions(state)
    for step in labels:
        if work >= remaining:
            return opts, work, True
        work += 1
        new = game.apply(state, step)
        if new is None:
            continue
        arity = 0 if step.startswith("@") else game.lib.arities[step]
        goals = resolved_goals(new)
        if not goals:
            if not game.closed(new):
                continue
            if shortcuts:
                return [Option(step, new, goals, ((), frozenset()), 0, ())], work, False
        prefix = goals[:arity]
        # A rule that merely adds obligations without changing the leading
        # obligation or binding any older unknowns is a redundant detour.
        if before in prefix and not any(isinstance(v, int) for v in tokens(all_goals)):
            continue
        if len(goals) > 40 or size(prefix) > 320:
            continue
        sig = signature(new)
        if sig in signatures:
            continue
        signatures.add(sig)
        missing = [g for g in prefix if g not in game.fact_set]
        fresh = sum(1 for v in new.types if v not in new.env and v not in state.types)
        meta = sum(isinstance(t, int) for g in missing for t in tokens(g))
        present = sum(head(g) in game.fact_heads for g in missing)
        bare = sum(isinstance(g, int) for g in missing)
        known = len(prefix) - len(missing)
        clash = sum(
            not isinstance(w, int) and w not in game.start_tokens
            for g in missing
            for w in tokens(g)
        )
        symbols = sum(size(g) for g in missing)
        h = len(missing) * 1.7 + log1p(symbols) * 0.32 + 0.36 * fresh + 0.06 * meta + 0.28 * bare
        h += 0.12 * clash - 0.7 * present - 0.42 * known
        if not arity and goals:
            h -= 1.0
        if step.startswith("@"):
            h -= 1.0
        attrs = (arity, known, fresh, meta, present, bare, clash, symbols)
        opts.append(Option(step, new, goals, sig, h, attrs))
    return opts, work, False


def tie(game, opt):
    if opt.step.startswith("@"):
        return opt.step
    return game.lib.ref[opt.step]


def order(game, options, strategy="heuristic"):
    if strategy == "uniform":
        return [0.0] * len(options)
    if strategy == "short":
        return [-len(o.goals) - 0.015 * size(o.goals) for o in options]
    if strategy == "support":
        # Compare to a hand ordering with access to exactly the same
        # post-unification supports used by the neural decision head.
        from .features import relation, subterms

        pool = set()
        for term in (*game.facts, game.target.goal):
            subterms(term, pool)
        values = []
        for o in options:
            start = game._ranking_state
            before = resolve(start.goals[0], start.env)
            f = relation(game, start, before, o, pool, game.start_tokens)
            values.append(-o.cost + 2.0 * f[28] + 0.5 * f[31] - 0.8 * f[35])
        return values
    if strategy != "heuristic":
        raise ValueError(strategy)
    return [-o.cost for o in options]


def engine(
    game, start=None, limit=24, work=16000, *, width=16, mode="heuristic", trace=None, reserve=0.0
):
    """Yield true decisions. Send logits aligned to the public, legal options."""
    state = start if start is not None else game.root
    count = tries = seq = 0
    heap = [(0.0, 0, 0.0, state)]
    seen = {signature(state)}
    while heap:
        _, _, debt, state = heapq.heappop(heap)
        if not state.goals:
            if game.closed(state):
                return Outcome(True, state.path, count, tries, "closed")
            continue
        if count >= limit or tries >= work:
            return Outcome(False, (), count, tries, "budget")
        count += 1
        options, used, cut = legal(game, state, work - tries, shortcuts=True)
        tries += used
        options = [o for o in options if o.sig not in seen]
        for o in options:
            if not o.goals:
                return Outcome(True, o.after.path, count, tries, "closed")
        if cut:
            return Outcome(False, (), count, tries, "budget")
        if not options:
            continue
        if len(options) == 1:
            values = [0.0]
        elif mode == "policy":
            values = yield game, state, options
        else:
            game._ranking_state = state
            values = order(game, options, mode)
        ranking = sorted(zip(values, options, strict=True), key=lambda p: (-p[0], tie(game, p[1])))
        if trace is not None:
            trace.append((state.path, tuple((o.step, round(s, 4)) for s, o in ranking)))
        peak = float(ranking[0][0])
        for rank, (score, o) in enumerate(ranking[:width]):
            # Deferring an alternative costs a discrepancy. Descending along
            # the best prediction is cheap but bounded by the common budget.
            delta = (1.0 + 0.17 * rank + 0.35 * min(6, peak - float(score))) if rank else 0.0
            charge = debt + delta + 0.082
            penalty = 0.27 * len(o.goals) + 0.035 * min(12, max(0, o.cost))
            seen.add(o.sig)
            seq += 1
            heapq.heappush(heap, (charge + penalty, seq, charge, o.after))
    return Outcome(False, (), count, tries, "exhausted")


def run(game, start=None, limit=24, work=16000, mode="heuristic", **kwargs):
    if mode == "policy":
        raise ValueError("use a batched policy driver")
    iterator = engine(game, start, limit, work, mode=mode, **kwargs)
    try:
        next(iterator)
    except StopIteration as e:
        return e.value
    raise RuntimeError("unexpected model request")


def decision(game, rng, max_actions=4):
    """Probe the first unforced legal state. Charge each alternative equally."""
    s = game.root
    while s.goals and len(s.path) < 64:
        options, used, cut = legal(game, s)
        if cut or not options:
            return s, [], used
        if len(options) > 1:
            return s, rng.sample(options, min(max_actions, len(options))), used
        s = options[0].after
    return s, [], 0
