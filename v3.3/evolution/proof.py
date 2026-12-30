"""Reconstruct Metamath substitutions from an anonymous prefix derivation.

Only licensed axiom labels, local assumptions, and earlier machine proofs may
appear in the emitted file. All rigid type and disjointness conditions are
rechecked before invoking the two independent string checkers.
"""

from dataclasses import dataclass
from pathlib import Path

from .grammar import Blueprint
from .ingest import verify
from .ledger import atomic, checksum, stop
from .terms import Clause, distinct, leaves, subst, unify


@dataclass(frozen=True, slots=True)
class Derivation:
    q: Clause
    path: tuple

    def public(self):
        return self.q.public(), self.path

    @classmethod
    def read(cls, row):
        q, path = row
        return cls(Clause.read(q), tuple(path))


def extra(q, name=None):
    return Blueprint(
        name if name is not None else "discovery." + q.exact(),
        q,
        (*range(len(q.sorts)), *(-i - 1 for i in range(len(q.premises)))),
    )


def rules(g, entries=()):
    return (*g.blueprints, *(extra(t.q) for t in entries))


def replay(g, db, derivation):
    """Return syntax bindings of every action. Failure is never a weak proof."""
    q, path = derivation.q, derivation.path
    g.validate(q)
    target = q.as_goal()
    goals = [target.goal]
    sorts = []
    env = {}
    dv = []
    actions = []
    for index in path:
        if not goals:
            raise ValueError("trailing action")
        term = goals.pop()
        gap = len(sorts)
        if index < 0:
            j = -1 - index
            if j >= len(target.premises):
                raise ValueError("unknown premise")
            root = target.premises[j]
        else:
            if index >= len(db):
                raise ValueError("forward reference")
            rule = db[index].statement.shifted(gap)
            sorts.extend(rule.sorts)
            dv.extend(rule.dv)
            goals.extend(reversed(rule.premises))
            root = rule.goal
        if not unify(term, root, env, sorts, g.outputs, q.sorts):
            raise ValueError("action does not apply")
        actions.append((index, gap))
    if goals:
        raise ValueError("unproved premises")
    required = distinct(dv, env, set(target.dv))
    if required is None:
        raise ValueError("missing or invalid $d")
    return sorts, env, actions, required


def compile_block(g, db, derivation, name):
    sorts, env, actions, required = replay(g, db, derivation)
    q = derivation.q
    if name in g.labels or name in g.symbols:
        raise ValueError("label shadowing")
    vtypes = {-i - 1: s for i, s in enumerate(q.sorts)}
    assigned = []
    for i, s in enumerate(sorts):
        t = subst(i, env)
        assigned.append(t)
        for j in leaves(t):
            if j >= 0:
                vtypes.setdefault(j, sorts[j])
    variables = {k: "v33v" + str(i) for i, k in enumerate(vtypes)}
    while any(v in g.labels or v in g.symbols for v in variables.values()):
        variables = {k: "z" + v for k, v in variables.items()}
    names = [variables[-i - 1] for i in range(len(q.sorts))]
    hyp = {k: name + f".v{idx}" for idx, k in enumerate(vtypes)}
    facts = [name + f".h{i}" for i in range(len(q.premises))]
    all_pairs = set(q.as_goal().dv) | required
    content = ["${"]
    if variables:
        content.append("$v " + " ".join(variables.values()) + " $.")
    for x, s in vtypes.items():
        content.append(f"{hyp[x]} $f {g.sorts[s]} {variables[x]} $.")
    for x, y in sorted(all_pairs):
        content.append(f"$d {variables[x]} {variables[y]} $.")
    for label, t in zip(facts, q.premises):
        content.append(f"{label} $e {g.judgment} " + " ".join(g.printed(t, names)) + " $.")

    def syntax(t):
        if isinstance(t, int):
            yield hyp[t]
            return
        f = g.forms[t[0]]
        if f.label is None:
            raise ValueError("judgment substituted as term")
        for i in f.order:
            yield from syntax(t[i + 1])
        yield f.label

    steps = []
    cursor = 0

    def emit():
        nonlocal cursor
        index, gap = actions[cursor]
        cursor += 1
        if index < 0:
            steps.append(facts[-1 - index])
            return
        spec = db[index]
        for p in spec.layout:
            if p < 0:
                emit()
            else:
                steps.extend(syntax(assigned[gap + p]))
        steps.append(spec.label)

    emit()
    if cursor != len(actions):
        raise ValueError("lost part of a proof")
    content.append(f"{name} $p {g.judgment} " + " ".join(g.printed(q.goal, names)) + " $=")
    for offset in range(0, len(steps), 22):
        content.append("  " + " ".join(steps[offset : offset + 22]))
    content.extend(["$.", "$}", ""])
    return "\n".join(content)


class Packet:
    """Bundle independent worlds, never let an external answer become a new action."""

    def __init__(self, base, g):
        self.g = g
        source = Path(base) / "axioms.mm"
        if checksum(source) != g.info["sha"]:
            raise ValueError("different library")
        self.parts = [source.read_bytes()]
        self.n = 0
        self.db = list(g.blueprints)

    def reset(self):
        self.db = list(self.g.blueprints)

    def append(self, item, promote=False):
        stop()
        label = "record." + str(self.n)
        block = compile_block(self.g, self.db, item, label)
        self.parts.append(block.encode("utf8"))
        self.n += 1
        if promote:
            self.db.append(extra(item.q, label))
        return label

    def certify(self, path, official=True):
        atomic(path, b"".join(self.parts))
        if not official:
            from metamath_generator.token_mm import TokenDatabase

            parsed = TokenDatabase.from_file(path)
            row = dict(sha=checksum(path), proofs=parsed.verified_proofs)
        else:
            row = verify(path)
        if row["proofs"] != self.n:
            raise ValueError("proof count mismatch")
        return row
