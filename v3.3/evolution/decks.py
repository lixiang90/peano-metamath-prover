"""Make common future probes and randomized library histories.

The generator stores witnesses separately from the public query interface.
An extra rule's proof can refer only to actions earlier than the current
round. Extensions of a shared library cannot use any of the compared rules.
"""

from dataclasses import dataclass
from random import Random

from .ledger import seed_of
from .match import Table
from .proof import Derivation
from .synthesis import Frontier, Limits, action_count


@dataclass(frozen=True, slots=True)
class Design:
    size: int = 4
    rounds: int = 3
    future: int = 2
    background: int = 12
    extension: int = 8
    advance: int = 2
    keep: int = 2
    pool: int = 24
    draws: int = 120
    scale: int = 72
    open: int = 4
    actions: int = 11
    expansions: int = 9
    tests: int = 176
    width: int = 9

    def __post_init__(self):
        if not (
            2 <= self.size <= 6
            and self.keep <= self.size
            and self.size <= self.pool
            and 1 <= self.open <= 6
            and self.future >= 1
            and self.keep > 0
            and self.advance >= 0
            and self.background > 0
            and self.extension >= 0
            and self.rounds >= 1
        ):
            raise ValueError("invalid experimental design")

    def limits(self):
        return Limits(self.open, self.scale, self.actions)


def draw(g, library, mode, seed, draws, limits, exclude=(), limit=None):
    front = Frontier(g, library, seed, limits, mode)
    skip = set(exclude)
    accepted = []
    for item in front.run(draws):
        tag = item.q.tag()
        if tag in skip:
            continue
        skip.add(tag)
        accepted.append(item)
        if limit and len(accepted) >= limit:
            break
    return accepted, dict(front.stats)


def compact_order(items):
    return sorted(
        range(len(items)),
        key=lambda i: (
            items[i].q.words(),
            len(items[i].q.premises),
            action_count(items[i].path),
            items[i].q.tag(),
        ),
    )


def sample(rng, items, count, g, library):
    """Exploration support covers the whole random pool and its short end."""
    plain = list(range(len(items)))
    rng.shuffle(plain)
    keys = compact_order(items)
    mix = rng.random()
    deck = plain[:]
    if mix < 0.32:
        deck = keys
    elif mix < 0.7:
        first = keys[: min(len(keys), 2 * count)]
        rng.shuffle(first)
        deck = first[: max(1, count // 2)] + plain
    table = Table(g, library)
    selected = []
    for k in deck:
        if k in selected:
            continue
        q = items[k].q
        if table.direct(q) is not None:
            continue
        table.add(q)
        selected.append(k)
        if len(selected) == count:
            break
    rng.shuffle(selected)
    return selected


def probes(g, library, candidates, mode, seed, design, blocked):
    """Condition on one fixed future library. No proof enters blind search."""
    base = len(library)
    augmented = [*library, *(p.q for p in candidates)]
    full = Table(g, augmented)
    order = Random(seed_of(seed, "order"))
    batch = []
    charged = {}
    for name, n in (("background", design.background), ("extension", design.extension)):
        if n == 0:
            continue
        use = name == "extension"
        path_mode = "walk" if use else mode
        front = Frontier(
            g, augmented if use else library, seed_of(seed, name), design.limits(), path_mode
        )
        stream = []
        # The extension population is conditional: start near a random
        # member, then grow in either direction with the same rule sampler.
        for _ in range(max(90, n * 20)):
            if use and (front.focus is None or order.random() < 0.37):
                front.focus = base + order.randrange(len(candidates))
            item = front.advance()
            if item is None:
                continue
            if use and not any(i >= base for i in item.path):
                continue
            if action_count(item.path) < (2 if use else 3):
                continue
            tag = item.q.tag()
            if tag in blocked or full.direct(item.q) is not None:
                continue
            blocked.add(tag)
            stream.append((name, item))
            if len(stream) == n:
                break
        batch.extend(stream)
        charged[name] = dict(front.stats)
    return batch, charged


def trajectories(g, seed, design):
    """Real histories persist only random verified candidates, never scores."""
    basis = [x.statement for x in g.blueprints]
    history = []
    known = set()
    for j in range(design.rounds):
        part = seed_of(seed, "round", j)
        rng = Random(part)
        library = basis + [x.q for x in history]
        mode = rng.choice(("pool", "walk", "branch"))
        pool, events = draw(
            g, library, mode, seed_of(part, "pool"), design.draws, design.limits(), known, design.pool
        )
        chosen = sample(rng, pool, design.size, g, library)
        if len(chosen) < design.size:
            # One deterministic retry with another random growth chain.
            more, more_events = draw(
                g,
                library,
                "walk",
                seed_of(part, "more"),
                design.draws,
                design.limits(),
                known | {x.q.tag() for x in pool},
                design.pool - len(pool) or design.size,
            )
            pool.extend(more)
            events["retry"] = more_events
            chosen = sample(rng, pool, design.size, g, library)
        if len(chosen) < design.size:
            raise ValueError("too few distinct candidates")
        keep = rng.sample(chosen, design.keep)
        known.update(p.q.tag() for p in pool)
        blocked = set(known)
        proposal = [pool[k] for k in chosen]
        prior = []
        windows = []
        for lag in range(design.future):
            current = library + [x.q for x in prior]
            source = rng.choice(("pool", "walk", "branch"))
            batch, charges = probes(
                g, current, proposal, source, seed_of(part, "watch", lag), design, blocked
            )
            windows.append(
                dict(lag=lag + 1, mode=source, common=list(prior), batch=batch, draws=charges)
            )
            if lag + 1 < design.future and design.advance:
                # Each branch sees the very same intervening stock of public
                # knowledge. It cannot rely on a candidate absent from it.
                slate, _ = draw(
                    g,
                    current,
                    "walk",
                    seed_of(part, "public", lag),
                    design.draws,
                    design.limits(),
                    blocked,
                    design.pool,
                )
                rng.shuffle(slate)
                chosen_public = slate[: design.advance]
                blocked.update(x.q.tag() for x in chosen_public)
                prior.extend(chosen_public)
        yield dict(
            generation=j + 1,
            mode=mode,
            events=events,
            pool=pool,
            chosen=chosen,
            keep=keep,
            history=list(history),
            windows=windows,
        )
        history.extend(pool[k] for k in keep)


def public_trace(rounds):
    records = []
    for rec in rounds:
        out = {k: rec[k] for k in ("generation", "mode", "events", "chosen", "keep")}
        out["pool"] = [x.public() for x in rec["pool"]]
        out["windows"] = []
        for w in rec["windows"]:
            out["windows"].append(
                dict(
                    lag=w["lag"],
                    mode=w["mode"],
                    draws=w["draws"],
                    common=[v.public() for v in w["common"]],
                    batch=[(s, v.public()) for s, v in w["batch"]],
                )
            )
        records.append(out)
    return records


def restore(records):
    history = []
    for j, r in enumerate(records):
        pool = [Derivation.read(x) for x in r["pool"]]
        if (
            r["generation"] != j + 1
            or len(set(r["chosen"])) != len(r["chosen"])
            or len(set(r["keep"])) != len(r["keep"])
            or not set(r["keep"]) <= set(r["chosen"])
            or not all(0 <= i < len(pool) for i in r["chosen"])
        ):
            raise ValueError("invalid chronological history")
        windows = []
        for w in r["windows"]:
            windows.append(
                dict(
                    w,
                    common=[Derivation.read(v) for v in w["common"]],
                    batch=[(s, Derivation.read(v)) for s, v in w["batch"]],
                )
            )
        yield dict(r, pool=pool, history=list(history), windows=windows)
        history.extend(pool[k] for k in r["keep"])
