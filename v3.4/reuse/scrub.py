"""Withhold conjectures that can be solved by any remapping of the parent proof.

No solver, historical library or candidate is used by this filter. The parent
record is kept in a separate file and is never passed off as a certificate.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from evolution.ledger import checksum, key, read, stop, write
from evolution.match import Table
from evolution.proof import Derivation, replay
from evolution.terms import Clause, distinct, unify

from .common import bases, cli, declare, load_base, origins, parallel, questions, require, seal, surface
from .evidence import layout
from .generate import validate


def inherited(g, q, path, cap):
    """True if the action tree works with arbitrary assumption bindings, None if capped."""
    public = q.as_goal()
    env = {}
    types = []
    constraints = []
    pending = [public.goal]
    holes = []
    for idx in path:
        if not pending:
            raise ValueError("trailing instruction")
        need = pending.pop()
        if idx < 0:
            holes.append(need)
            continue
        rule = g.blueprints[idx].statement.shifted(len(types))
        types.extend(rule.sorts)
        constraints.extend(rule.dv)
        pending.extend(reversed(rule.premises))
        if not unify(need, rule.goal, env, types, g.outputs, public.sorts):
            return False
    if pending:
        raise ValueError("incomplete parent")
    allowed = set(public.dv)
    if distinct(constraints, env, allowed) is None:
        return False
    cost = 0

    def fill(at, bindings):
        nonlocal cost
        if at == len(holes):
            return True
        for fact in public.premises:
            if cost >= cap:
                return None
            cost += 1
            values = bindings.copy()
            if not unify(holes[at], fact, values, types, g.outputs, public.sorts):
                continue
            if constraints and distinct(constraints, values, allowed) is None:
                continue
            result = fill(at + 1, values)
            if result is not False:
                return result
        return False

    return fill(0, env)


def validate_parent(g, q, record, cap):
    idx, parent, path, generator = record
    d = Derivation(Clause.read(parent), tuple(path))
    replay(g, g.blueprints, d)
    if d.q.tag() == q.tag() or inherited(g, q, path, cap) is not False:
        raise ValueError("parent gives a solution")
    return path


def filter_one(job):
    a, n, plan = job
    cfg = plan["config"]
    g = load_base(a.root, n)
    public = a.out / "public" / n
    hidden = a.out / "hidden" / n
    table = Table(g)
    if plan["origins"][n] != g.info["sha"]:
        raise ValueError("changed grammar")
    source = validate(a.parents, n)
    if (
        source["public"] != plan["references"][n]
        or require(a.edits, n)["edits.json.gz"] != plan["edits"][n]
    ):
        raise ValueError("parent or proposal changed")
    qs = questions(a.parents / "public", n)
    paths = read(a.parents / "hidden" / n / "witnesses.json.gz")
    slots = layout(read(a.parents / "hidden" / n / "sampling.json.gz"))
    if len(qs) != len(paths) or len(qs) != len(slots):
        raise ValueError("wrong provenance")
    keep = defaultdict(list)
    counts = defaultdict(Counter)
    seen = set()
    for j, (i, mode, row, sign) in enumerate(read(a.edits / n / "edits.json.gz")):
        if not j % 128:
            stop(a.out)
        q = Clause.read(row)
        g.validate(q)
        if i in seen or sign != surface(g, q) or mode not in cfg["modes"]:
            raise ValueError("invalid alteration")
        seen.add(i)
        batch, generator = slots[i]
        s = (batch, mode)
        counts[s]["proposed"] += 1
        if q.goal in q.premises or table.direct(q) is not None:
            counts[s]["trivial"] += 1
            continue
        parent = qs[i]
        path = paths[i]
        replay(g, g.blueprints, Derivation(parent, tuple(path)))
        result = inherited(g, q, path, cfg["replay_cap"])
        if result is not False:
            counts[s]["uncertain" if result is None else "recycled"] += 1
            continue
        keep[s].append((row, sign, (i, parent.public(), path, generator)))
        counts[s]["kept"] += 1
        counts[s]["closed"] += int(not q.premises)
    schedule = []
    retained = []
    totals = Counter()
    for batch in range(cfg["batches"]):
        for mode in cfg["modes"]:
            s = (batch, mode)
            schedule.append(dict(batch=batch, mode=mode, counts=counts[s]))
            totals.update(counts[s])
            retained.extend(keep[s])
    if (
        not retained
        or sum(totals[k] for k in ["kept", "trivial", "uncertain", "recycled"]) != totals["proposed"]
    ):
        raise ValueError("incomplete decisions")
    qs, keys, parents = zip(*retained, strict=True)
    write(public / "questions.json.gz", qs)
    write(public / "surface.json.gz", keys)
    write(hidden / "parents.json.gz", parents)
    write(hidden / "sampling.json.gz", schedule)
    common = dict(plan=key(plan), system=n, base=g.info["sha"], size=len(qs))
    seal(public, common, ["questions.json.gz", "surface.json.gz"])
    seal(
        hidden,
        dict(**common, counts=totals, public=checksum(public / "receipt.json")),
        ["parents.json.gz", "sampling.json.gz"],
    )
    return n, totals


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    p.add_argument("parents", type=Path)
    p.add_argument("edits", type=Path)
    a = p.parse_args()
    previous = read(a.edits / "plan.json")
    for n in a.systems:
        if previous["parents"][n] != validate(a.parents, n, False)["questions.json.gz"]:
            raise ValueError("proposals from another run")
    plan = dict(
        config=previous["config"],
        origins=origins(a),
        references={n: validate(a.parents, n)["public"] for n in a.systems},
        edits={n: require(a.edits, n)["edits.json.gz"] for n in a.systems},
        version=1,
    )
    declare(a.out, plan)
    jobs = []
    for n in a.systems:
        if (a.out / "hidden" / n / "receipt.json").exists():
            if not a.resume:
                raise FileExistsError(n)
            validate(a.out, n)
        else:
            jobs.append((a, n, plan))
    parallel(filter_one, jobs, [*bases(a), a.out, a.parents, a.edits], a.workers)
    receipts = {}
    costs = Counter()
    for n in a.systems:
        costs.update(validate(a.out, n)["counts"])
        receipts[n] = checksum(a.out / "hidden" / n / "receipt.json")
    write(
        a.out / "complete.json",
        dict(
            plan=key(plan),
            hidden=receipts,
            counts=costs,
            surfaces={n: checksum(a.out / "public" / n / "surface.json.gz") for n in a.systems},
        ),
    )
    print("open", dict(costs))
