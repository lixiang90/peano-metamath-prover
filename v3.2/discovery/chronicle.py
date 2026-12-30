"""Checked, time-ordered additions to one immutable PA+ library.

Only verified proof programs pass between generations. A view used to screen
sibling discoveries never participates in emitting the proofs of its siblings.
"""

from collections import Counter
from copy import copy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from metamath_generator.model import Node, Theorem

from .core import Claim, Game, emit
from .finite import Agenda, Solver
from .frame import applicable, flatten
from .interfaces import Tools
from .official import verify as verify_file
from .limits import Exhausted
from .produce import one
from .records import check_time, checksum, key
from .sieve import visible


def verify(path, retries=3):
    """Retry a fresh official process only for byte-identical input.

    The Windows checker occasionally rejects a previously certified prefix
    under load. Every attempt still runs the independent token verifier.
    """
    digest = checksum(path)
    failures = []
    for trial in range(retries + 1):
        check_time()
        if checksum(path) != digest:
            raise ValueError("certificate changed during verification")
        try:
            result = verify_file(path)
        except ValueError:
            log = path.with_suffix(".log")
            if not log.exists() or trial == retries:
                raise
            previous = path.with_suffix(f".rejected{trial}.log")
            previous.write_bytes(log.read_bytes())
            failures.append(checksum(previous))
        else:
            if result["sha256"] != digest:
                raise ValueError("certificate digest mismatch")
            if failures:
                result["retries"] = failures
            return result


class Transitions(list):
    """Memoize only *fully specified* backward edges, never bounded search.

    applicable uses the fixed library, public variable sorts, $d and rigid
    goal. This cache belongs to a single index in a single snapshot.
    """

    def __init__(self, names):
        super().__init__(names)
        self.names = tuple(names)
        self.table = {}

    def transitions(self, game, goal):
        k = game.target.types, game.distinct, goal
        if k not in self.table:
            if len(self.table) >= 1500:
                self.table.clear()
            self.table[k] = tuple(applicable(game, goal, self.names))
        return self.table[k]


def agenda_for(lib, maps=None, meter=None):
    tools = Tools(lib, maps=maps)
    for table in (tools.closed, tools.direct, tools.inserts):
        for h, labels in table.items():
            table[h] = Transitions(labels)
    ag = Agenda(tools)
    ag.meter = Counter() if meter is None else meter
    return ag


def overlay(lib, rows):
    """Ephemeral index for the incremental chart in sieve.screen.

    No permission to export against this view. Library.compile consumes
    exactly the mandatory public fields for these closed logical statements.
    """
    view = copy(lib)
    for field in ("rules", "rules_as_claims", "arities", "order", "ref"):
        setattr(view, field, getattr(lib, field).copy())

    def ast(x):
        if isinstance(x, tuple):
            return Node(x[0], tuple(ast(z) for z in x[1:]))
        return Node(x)

    for n, row in rows.items():
        q = Claim.read(row["q"])
        if q.facts or n in view.rules or q.canonical()[0] != q or n != "closed." + q.identity():
            raise ValueError("invalid sibling")
        if row["mode"] != "structural" or not Game(lib, q).complete(row["steps"]):
            raise ValueError("a sibling has no proof over its parent")
        view.rules[n] = Theorem(
            n, [], Node("|-", (ast(q.goal),)), set(q.distinct), variable_types=dict(q.types)
        )
        view.arities[n] = 0
        view.order[n] = ()
        view.rules_as_claims[n] = q
        view.ref[n] = key(q.public())
    view.lemmas = (*view.lemmas, *rows)
    return visible(view, set(view.rules))


def short_order(row):
    q = Claim.read(row["q"])
    return q.words(), -len(q.types), len(row["steps"]), row["id"]


def admit(agenda, pool, ranking, quota, *, lottery=False):
    """Reference chart and incremental de-redundancy with configurable order."""
    base = agenda.tools.lib
    rows = {"closed." + r["id"]: r for r in pool if r["mode"] == "structural"}
    if len(ranking) != len(rows) or set(ranking) != rows.keys():
        raise ValueError("invalid shortlist")
    accepted = []
    info = {}
    cost = Counter()
    if not rows:
        return accepted, info, cost
    full = overlay(base, rows)
    labels = set(base.labels)
    active = agenda
    for n in ranking:
        check_time()
        row = rows[n]
        q = Claim.read(row["q"])
        game = Game(active.tools.lib, q)
        path = one(game)
        if lottery:
            if path:
                raise ValueError("lottery includes a direct instance")
            reason = "kept" if len(accepted) < quota else "random_skip"
        elif path:
            reason = "subsumed"
        elif len(accepted) >= quota:
            reason = "capacity"
        else:
            cost["charts"] += 1
            try:
                attempt = Solver(active, q, 26, 3).solve(q.goal)
            except Exhausted:
                for after in ranking[len(info) :]:
                    info[after] = "budget"
                break
            path = flatten(attempt) if attempt else None
            if path and game.complete(path):
                reason = "current_chart"
            else:
                reason = "kept"
                path = None
                labels.add(n)
                active = agenda_for(visible(full, labels), agenda.tools.maps, agenda.meter)
        if path and (set(path) - set(labels) or not game.complete(path)):
            raise ValueError("invalid rejection proof")
        if reason == "kept":
            accepted.append(n)
        info[n] = reason
    return accepted, info, cost


def checked_blocks(lib, triples):
    """Recompile an independent set and check its citations against emitted tokens."""
    blocks = {}
    for label, q, steps in triples:
        check_time()
        if (
            label in blocks
            or label in lib.raw.assertions
            or set(steps) - set(lib.labels) - {f"@{i}" for i in range(len(q.facts))}
        ):
            raise ValueError("unknown or repeated label")
        if not Game(lib, q).complete(steps):
            raise ValueError("bad derivation")
        body = emit(lib, q, steps, label)
        proof = body.split(" $= ", 1)[1].split(" $.", 1)[0].split()
        if Counter(t for t in proof if t in lib.rules) != Counter(
            t for t in steps if t in lib.rules
        ):
            raise ValueError("proof dependencies disagree")
        blocks[label] = body.encode("utf8")
    return blocks


def verify_blocks(lib, root, blocks, size=3_800_000):
    """Verify all siblings with both token_mm and the official executable."""
    base = lib.text.encode("utf8")
    if sha256(base).hexdigest() != lib.base:
        raise ValueError("non-canonical library bytes")
    stats = []
    with TemporaryDirectory(dir=root, prefix="proof_") as tmp:
        file = Path(tmp) / "proof.mm"

        def flush(chunk):
            check_time()
            file.write_bytes(base + b"".join(chunk))
            row = verify(file)
            if row["proofs"] != lib.raw.verified_proofs + len(chunk):
                raise ValueError("unexpected number of sibling proofs")
            stats.append(row)

        chunk = []
        length = 0
        for data in blocks.values():
            chunk.append(data)
            length += len(data)
            if length >= size:
                flush(chunk)
                chunk = []
                length = 0
        if chunk:
            flush(chunk)
    return stats


def extend(lib, file, blocks, accepted):
    """Write byte-exact independent proofs in selection order and check again."""
    if len(set(accepted)) != len(accepted):
        raise ValueError("duplicate admissions")
    if not accepted:
        return None
    file.write_bytes(lib.text.encode("utf8") + b"".join(blocks[n] for n in accepted))
    state = verify(file)
    if state["proofs"] != lib.raw.verified_proofs + len(accepted):
        raise ValueError("incorrect number of library additions")
    return state
