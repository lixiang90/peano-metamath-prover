"""Rebuild an ancestor-dependent discovery state from one public seed, then remove its parent."""

from argparse import ArgumentParser
from pathlib import Path

from evolution.ledger import checksum, read, write
from evolution.proof import Derivation
from evolution.terms import Clause

from .bridges import continue_at, history
from .case import show
from .common import HERE, PREV, load_base, questions, require
from .cuts import tree
from .diagnostics import embeds
from .panel import load_shelves
from .policy import load


def check(n, idx, q, run, cfg, lock, successor, root):
    g = load_base(root, n)
    sub = read(successor / "banks" / (n + ".json.gz"))["bank"][idx]
    j, data, enabled = sub["lineage"]
    d = Derivation.read(data)
    if not enabled or d.q.public() != Derivation.read(sub["derivation"]).q.public():
        raise ValueError("not the same claim or not conditional on the first generation")
    old, accepted, _, indices = load_shelves(lock, n, [cfg["background"]])
    short, full = history(g, load(lock / "core"), old, accepted, cfg)
    base, p, states = short.search(q)
    if base.path:
        raise ValueError("foreground was not blocked")
    arity = [len(s.statement.premises) for s in full.db]
    wanted = tree(arity, d.path)
    mask = (1 << len(full.prior)) - 1
    parents = sorted({k - short.offset for k in d.path if k >= short.offset})
    bare = (1 << len(old)) - 1
    focus = sum(1 << (i + len(old)) for i in parents)
    for row in run["pivots"]:
        if (
            "without" not in row
            or row["without"][0]
            or not embeds(wanted, tree(arity, row["response"][0]))
        ):
            continue
        turn = states[row["rank"]]
        if list(turn.address) != row["address"]:
            raise ValueError("changed state")
        output = {}
        for label, keep in [
            ("all", mask),
            ("old", bare),
            ("without_parents", mask ^ focus),
            ("only_parents", bare | focus),
        ]:
            answer = continue_at(full, q, turn, keep)
            if answer.path:
                full.checked(q, answer.path)
            output[label] = answer.public()
        for label, prior in [("all", "response"), ("old", "without")]:
            if tuple([tuple(row[prior][0]), *row[prior][1:]]) != output[label]:
                raise ValueError("changed branch")
        return dict(
            system=n,
            rule=idx,
            parent_ids=[indices[i] for i in parents],
            origin=j,
            query=q.public(),
            printed=show(g, q),
            pivot=row["rank"],
            address=row["address"],
            discovery=run,
            replay=output,
            lock=checksum(lock / "lock.json"),
            successor=checksum(successor / "lock.json"),
        )
    raise ValueError("no witness to this lineage")


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--source", type=Path)
    p.add_argument("--history", type=Path)
    p.add_argument("--example", nargs=2, action="append")
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--successor", type=Path, default=HERE / "evidence/successor")
    p.add_argument("--root", type=Path, default=PREV)
    a = p.parse_args()
    if a.source:
        cfg = read(a.history / "plan.json")
        if checksum(a.lock / "lock.json") != cfg["lock"] or a.out.exists():
            raise ValueError("unexpected information")
        result = []
        for n, idx in a.example:
            require(a.history, n)
            if checksum(a.source / n / "questions.json.gz") != cfg["questions"][n]:
                raise ValueError("different parent problems")
            j = read(a.successor / "banks" / (n + ".json.gz"))["bank"][int(idx)]["lineage"][0]
            result.append(
                check(
                    n,
                    int(idx),
                    questions(a.source, n)[j],
                    read(a.history / n / "history.json.gz")[j],
                    cfg["config"],
                    a.lock,
                    a.successor,
                    a.root,
                )
            )
        write(a.out, dict(config=cfg["config"], cases=result))
    receipt = read(a.out)
    from evolution.ledger import key

    for row in receipt["cases"]:
        data = check(
            row["system"],
            row["rule"],
            Clause.read(row["query"]),
            row["discovery"],
            receipt["config"],
            a.lock,
            a.successor,
            a.root,
        )
        if key(data) != key(row):
            raise ValueError("different selection")
        print(
            row["system"],
            row["rule"],
            row["parent_ids"],
            {k: bool(v[0]) for k, v in data["replay"].items()},
        )
