"""Prove a compact discovery lineage independently of the bulk search files."""

from collections import defaultdict
from pathlib import Path

from evolution.ledger import checksum, read, write
from evolution.proof import Derivation, replay, rules
from evolution.terms import Clause
from .common import questions
from .cuts import tree
from .diagnostics import ancestor_repeat, embeds
from .evidence import layout, Use
from .fusion import ancestor_data, crossing, preserved
from .interior import Live
from .joint import outside
from .tail import flatten


def collect(out, source, acquisition, bank, n, config):
    """Store only problem statements relevant to accepted lineages."""
    original = read(bank / "plan.json")
    data = read(bank / n / "parents.json.gz")
    path = source / "hidden" / n / "sampling.json.gz"
    if (
        checksum(source / "public" / n / "questions.json.gz") != original["questions"][n]
        or checksum(path) != original["schedule"][n]
        or checksum(acquisition / "complete.json") != original["observed"]
    ):
        raise ValueError("changed discovery evidence")
    cfg = read(acquisition / "plan.json")["config"]
    if cfg["budget"] != config["budget"]:
        raise ValueError("different intervention budget")
    qs = questions(source / "public", n)
    schedule = layout(read(path))
    targets = {}
    for records in data.values():
        for i, b, m, *_ in records:
            if schedule[i] != (b, m):
                raise ValueError("wrong source")
            targets[str(i)] = qs[i].public()
    write(out / "lineage" / (n + ".json.gz"), dict(questions=targets, events=data, config=cfg))


def verify_child(g, old, parents, db, arities, qs, uses, row):
    d = Derivation.read(row["derivation"])
    path = tuple(row["compact"])
    offset = len(g.blueprints) + len(old)
    ids = sorted({v - offset for v in path if v >= offset})
    if (
        ids != row["parents"]
        or len(ids) != (2 if row["method"] == "fusion" else 1)
        or len(ids) != len(row["acquired"])
    ):
        raise ValueError("parent count")
    replay(g, db, Derivation(d.q, path))
    if flatten(g, old + parents, d.q, path) != d:
        raise ValueError("incorrect expansion")
    if len(ids) == 2:
        if crossing(g, qs, parents, uses, *ids) != row["acquired"]:
            raise ValueError("dependent origins")
    else:
        j = ids[0]
        x = row["acquired"][0]
        observation = next((r for u, r, ok in uses[j] if ok and u.target == x), None)
        if observation is None:
            raise ValueError("missing use")
        if row["method"] == "context":
            pattern = tree(arities, path)
            if not any(
                embeds(pattern, tree(arities, v))
                for v in (observation, preserved(g, old, parents, observation, j))
            ):
                raise ValueError("not a cut of the source proof")
        elif row["method"] != "neighbor":
            raise ValueError("unknown growth method")


def validate(g, model, rows, folder, n, ancestor, digest):
    if checksum(Path(ancestor) / "lock.json") != digest:
        raise ValueError("unknown ancestral bank")
    old, parents = ancestor_data(ancestor, n)
    data = read(folder / "lineage" / (n + ".json.gz"))
    cfg = data["config"]
    qs = {int(i): Clause.read(r) for i, r in data["questions"].items()}
    uses = defaultdict(list)
    library = old + parents
    baseline = Live(g, model, old, [], cfg)
    active = Live(g, model, old, parents, cfg)
    db = rules(g, library)
    arities = [len(v.statement.premises) for v in db]
    for q in qs.values():
        if baseline.solve(q, 0).path:
            raise ValueError("ancestor not needed in acquisition")
    for jid, events in data["events"].items():
        j = int(jid)
        for i, b, m, context, record in events:
            q = qs[i]
            path = active.solve(q, 1 << j).path
            if not path or tuple(record) != path:
                raise ValueError("failed to reproduce acquisition")
            actual = outside(g, library, path, [active.offset + j])
            flat = flatten(g, library, q, path)
            if (
                actual != tuple(context)
                or ancestor_repeat(g, flat)
                or any(-1 - k not in flat.path for k in range(len(q.premises)))
            ):
                raise ValueError("ineligible acquisition")
            uses[j].append((Use(i, b, m, actual), path, True))
    if {j for row in rows for j in row["parents"]} != set(uses):
        raise ValueError("missing or unrelated ancestor")
    for row in rows:
        verify_child(g, old, parents, db, arities, qs, uses, row)
    return len(qs), len(uses), len(rows)
