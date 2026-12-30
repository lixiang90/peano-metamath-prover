"""Ask genuinely unwitnessed questions by generically altering a theorem's interface.

Removing a fact or abstracting a typed subtree is only a proposal. No claim
of truth follows. A saved source proof certifies only the original theorem.
"""

from collections import Counter
from random import Random

from .ledger import key, seed_of, stop
from .match import Table, subsumes
from .proof import Derivation, replay
from .synthesis import Frontier, Limits, action_count, height
from .terms import alpha_shape, normalize, terms


def change(t, selected, symbol):
    if t == selected:
        return symbol
    if isinstance(t, int):
        return t
    return (t[0], *(change(child, selected, symbol) for child in t[1:]))


def propose(g, item, mode, rng):
    old = item.q
    if mode == "erase":
        if not old.premises:
            return None
        i = rng.randrange(len(old.premises))
        # The old proof really used this fact. There is no legal way to
        # retain the very same reference after removing the premise.
        if -1 - i not in item.path:
            return None
        q, _ = normalize(old.goal, old.premises[:i] + old.premises[i + 1 :], old.sorts, old.dv)
        detail = dict(removed=i)
    elif mode == "abstract":
        options = list(
            dict.fromkeys(
                t
                for e in old.expressions
                for t in terms(e)
                if not isinstance(t, int) and t != old.goal and g.forms[t[0]].label is not None
            )
        )
        if not options:
            return None
        k = rng.randrange(len(options))
        selected = options[k]
        mapped = [change(t, selected, len(old.sorts)) for t in old.expressions]
        q, where = normalize(mapped[0], mapped[1:], (*old.sorts, g.outputs[selected[0]]), old.dv)
        path = tuple(step if step >= 0 else -1 - where[-1 - step] for step in item.path)
        try:
            replay(g, g.blueprints, Derivation(q, path))
        except ValueError:
            pass
        else:
            return None
        detail = dict(replaced=k)
    else:
        raise ValueError("unknown source")
    g.validate(q)
    if q.goal in q.premises or q.tag() == old.tag() or subsumes(old, q, g.outputs) is not None:
        return None
    return q, detail


def candidates(g, seed, mode, spec, excluded, shapes):
    library = [r.statement for r in g.blueprints]
    rng = Random(seed_of(seed, "mutation"))
    seen = set()
    attempts = Counter()
    results = []
    limits = Limits(spec.open, spec.scale, spec.actions)
    base = Table(g)
    front = Frontier(g, library, seed, limits, rng.choice(("pool", "walk", "branch")))
    for j in range(spec.draws):
        if j % 32 == 0:
            stop()
        item = front.advance()
        if item is None:
            continue
        length = action_count(item.path)
        if length < spec.min_steps:
            continue
        if item.q.tag() in seen:
            continue
        seen.add(item.q.tag())
        attempts["sources"] += 1
        candidate = propose(g, item, mode, rng)
        if candidate is None:
            attempts["no_change"] += 1
            continue
        q, edit = candidate
        tag = q.tag()
        if tag in excluded or tag in seen:
            attempts["blocked"] += 1
            continue
        if base.direct(q) is not None:
            attempts["direct"] += 1
            continue
        excluded.add(tag)
        seen.add(tag)
        form = alpha_shape(q, g.outputs)
        detail = dict(
            mode=mode,
            steps=None,
            height=0,
            source_steps=length,
            source_height=height(item.path, library),
            tag=tag,
            shape=form,
            newshape=form not in shapes,
            premises=len(q.premises),
            pattern=key(tuple(i for i in item.path if i >= 0)),
            edit=edit,
            candidate=q.public(),
        )
        results.append((item, detail))
        if len(results) == spec.per_mode:
            break
    return results, dict(events=front.stats, filter=attempts, n=len(results), deep=0)
