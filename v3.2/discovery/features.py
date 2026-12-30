"""Anonymous formula features for policies on a changing set of legal moves."""

from functools import lru_cache
from hashlib import blake2s

import numpy as np

from .core import key, head, tokens, size, resolved_goals
from .search import legal

WIDTH = 192
SLOTS = 32
FIELDS = 36
BAG = 768
ROLES = 8


@lru_cache(maxsize=50000)
def code(value):
    return (
        int.from_bytes(blake2s(str(value).encode("utf8"), digest_size=4).digest(), "little") % BAG
    )


def clause(claim):
    """A sparse bag of typed symbols, positions and parent/child relations.

    No learned row per theorem. Even an entirely new rule has a vector.
    """
    types = dict(claim.types)
    row = np.zeros(BAG, np.float32)

    def visit(t, role, parent, j, level):
        h = head(t)
        v = types.get(h, h)
        row[code(("term", role, v))] += 1
        row[code(("context", role, j, parent, v))] += 1
        if h in types:
            row[code(("slot", role, h, v))] += 1
        if not level:
            row[code(("root", role, v))] += 3
        if isinstance(t, tuple):
            for i, b in enumerate(t[1:]):
                visit(b, role, v, i, level + 1)

    visit(claim.goal, 0, "", 0, 0)
    for f in claim.facts:
        visit(f, 1, "", 0, 0)
    row[code(("n", len(claim.facts)))] += 2
    for a, b in claim.distinct:
        row[code(("d", a, b))] += 1
    return np.log1p(row)


def relation(game, state, before, opt, pool, leaves):
    """Post-action signals computed with no future searches or teacher metadata."""
    child = opt.after
    arity = 0 if opt.step.startswith("@") else game.lib.arities[opt.step]
    children = opt.goals[:arity]
    t = game.facts[int(opt.step[1:])] if opt.step.startswith("@") else None
    raw = list(opt.attrs) if opt.attrs else [0] * 8
    consumed = sum(isinstance(w, int) and w in child.env for w in tokens(before))
    raw.extend(
        (
            t is not None,
            not arity,
            consumed,
            len(child.goals),
            len(game.facts),
            len(state.path),
            len(game.distinct),
            len(child.constraints) - len(state.constraints),
        )
    )
    # Window per child and pooled statistics for all children.
    matched = 0
    largest = 0
    overlap = 0
    forward = 0
    for i, g in enumerate(children):
        h = head(g)
        w = list(tokens(g))
        matches = 0
        if g in game.fact_set:
            matches += 1
        elif any(isinstance(x, int) for x in w):
            for x in game.facts:
                if (isinstance(h, int) or h == head(x)) and game.unify(g, x, {}, child.types):
                    matches += 1
        seen = sum(x in leaves for x in w)
        fragment = g in pool
        matched += bool(matches)
        largest = max(largest, len(w))
        overlap += seen
        forward += fragment
        if i < 2:
            raw.extend(
                (
                    len(w),
                    matches,
                    fragment,
                    seen,
                    h in game.fact_heads,
                    sum(isinstance(x, int) for x in w),
                )
            )
    raw.extend([0] * (28 - len(raw)))
    raw.extend(
        (
            matched,
            largest,
            overlap,
            forward,
            before in game.fact_set,
            size(before),
            len(game.public),
            len(children) - matched,
        )
    )
    return raw


def subterms(t, result):
    if t in result:
        return
    result.add(t)
    if isinstance(t, tuple):
        for x in t[1:]:
            subterms(x, result)


class Codec:
    def __init__(self, lib):
        self.lib = lib
        self.ids = {s: j + 1 for j, s in enumerate(sorted(lib.types))}
        self.types = sorted(set(lib.types.values()) | set(lib.operators) | {"var"})
        self.special = len(self.ids) + 1
        self.first = self.special + 8
        self.slot = {t: i for i, t in enumerate(self.types)}
        self.vocab = self.first + len(self.slot) * 64
        self.labels = {name: i + 1 for i, name in enumerate(lib.labels)}
        self.schema = np.stack(
            [np.zeros(BAG, np.float32), *(clause(lib.rules_as_claims[n]) for n in lib.labels)]
        )
        self.fingerprint = key([self.ids, self.types, WIDTH, SLOTS, FIELDS, BAG])

    def state(self, game, s):
        if not hasattr(game, "fact_heads"):
            from .search import initialize

            initialize(game)
        goals = resolved_goals(s)
        pool = set()
        for x in (*game.facts, game.target.goal):
            subterms(x, pool)
        seq = []
        unk = {}

        def token(v):
            if isinstance(v, int):
                return (
                    self.first
                    + 64 * self.slot[s.types[v]]
                    + 32
                    + min(31, unk.setdefault(v, len(unk)))
                )
            if v in game.public:
                return self.first + 64 * self.slot[game.public[v]] + min(31, int(v[2:]))
            return self.ids[v]

        def segment(role, t):
            seq.append((self.special + role, role))
            seq.extend((token(a), role) for a in tokens(t))

        segment(1, goals[0])
        for fact in game.facts:
            segment(2, fact)
        for g in goals[1:]:
            segment(3, g)
        if s.path:
            segment(4, game.target.goal)
        for x, y in sorted(game.distinct):
            segment(5, (x, y))
        overflow = len(seq) > WIDTH
        if overflow:
            # Preserve the target and indicate elision explicitly.
            seq = seq[: WIDTH - 1] + [(self.special + 6, 6)]
        return seq, goals[0], pool, overflow

    def features(self, game, state, options):
        seq, before, pool, over = self.state(game, state)
        rows = []
        for opt in options:
            attrs = relation(game, state, before, opt, pool, game.start_tokens)
            rows.append((self.labels.get(opt.step, 0), attrs))
        return seq, rows, over


def allocate(n, length=WIDTH, slots=SLOTS):
    return dict(
        x=np.zeros((n, length, 2), np.int16),
        a=np.zeros((n, slots), np.int16),
        f=np.zeros((n, slots, FIELDS), np.uint16),
        valid=np.zeros((n, slots), np.bool_),
    )


def insert(batch, i, entry):
    seq, rows, overflow = entry
    if len(rows) > batch["a"].shape[1]:
        raise ValueError("insufficient slots")
    batch["x"][i, : len(seq)] = seq
    batch["a"][i, : len(rows)] = [r[0] for r in rows]
    batch["valid"][i, : len(rows)] = True
    if rows:
        batch["f"][i, : len(rows)] = [r[1] for r in rows]


def samples(lib, codec, game, steps, rng):
    """Return genuine choice points, skipping forced closures and masked paths."""
    state = game.root
    for step in steps:
        if not state.goals:
            raise ValueError("trailing steps")
        moved = game.apply(state, step)
        if moved is None:
            raise ValueError("invalid training step")
        if not step.startswith("@"):
            opts, _, cut = legal(game, state, shortcuts=True)
            if not cut and len(opts) > 1 and any(o.step == step for o in opts):
                yield state, step, opts
        state = moved
    if not game.closed(state):
        raise ValueError("teacher has not closed its proof")
