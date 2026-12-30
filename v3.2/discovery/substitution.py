"""Study one-step subproof substitutions, only after the generator transfer test."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from .core import Arena, Claim, Game, export
from .official import confirmed
from .records import guard, load, read, write, dump, check_time, checksum


def ends(lib, steps):
    """Exclusive endpoint of each subtree of a preorder proof."""
    stack = []
    stop = {}
    for i in reversed(range(len(steps))):
        a = steps[i]
        end = i + 1
        for _ in range(0 if a.startswith("@") else lib.arities[a]):
            end = stack.pop()
        stop[i] = end
        stack.append(end)
    if len(stack) != 1 or stack[0] != len(steps):
        raise ValueError("bad proof")
    return stop


def inspect(lib, q, path, labels):
    stop = ends(lib, path)
    game = Game(lib, q)
    s = game.root
    local = good = shorter = 0
    best = None
    for i, action in enumerate(path):
        changes = []
        for label in labels:
            state = game.apply(s, label)
            if state is None:
                continue
            result = game.play(path[stop[i] :], state)
            changes.append((label, game.closed(result)))
        local += bool(changes)
        usable = [label for label, ok in changes if ok]
        if usable:
            good += 1
            saving = stop[i] - i - 1
            if saving > 0:
                shorter += 1
                key = (-saving, i, usable[0])
                if best is None or key < best:
                    best = key
        s = game.apply(s, action)
        if s is None:
            raise ValueError("original trace failed")
    if not game.closed(s):
        raise ValueError("not closed")
    alternative = []
    if best:
        neg, i, label = best
        alternative = [*path[:i], label, *path[stop[i] :]]
        if not game.complete(alternative) or len(alternative) - len(path) != neg:
            raise ValueError("invalid counterfactual")
    return dict(
        n=len(path),
        local=local,
        complete=good,
        shorter=shorter,
        saved=len(path) - len(alternative) if alternative else 0,
        alternative=alternative,
    )


def examine(root, out):
    guard(
        root / "autoBasis",
        root / "corrected/shelf6",
        root / "outsideCheck.json",
        root / "outsidePanel",
        root / "otherA",
        *(root / f"outside{i}" for i in range(3)),
        out,
    )
    out.mkdir(exist_ok=False, parents=True)
    old = Arena(root / "autoBasis", root / "autoBasis/relay.mm")
    lib = Arena(root / "autoBasis", root / "corrected/shelf6/snapshot.mm")
    labels = sorted(set(lib.labels) - set(old.labels))
    if not lib.text.startswith(old.text) or any(lib.arities[n] for n in labels):
        raise ValueError("non-nullary changes")
    panel = root / "outsidePanel"
    audit = read(panel / "audit.json")
    source = read(root / "outsideCheck.json")["verified"]["A"]
    file = root / "otherA/F.jsonl.gz"
    if checksum(file) != source["results"]["F"]["sha"] or source["queries"] != checksum(
        panel / "questions.jsonl.gz"
    ):
        raise ValueError("different outcomes")
    paths = {v["id"]: v["path"] for v in load(file)}
    reference = {}
    for i in range(3):
        base = root / f"outside{i}"
        meta = read(base / "summary.json")
        f = base / "private.jsonl.gz"
        if (
            checksum(f) != meta["files"]["private"]
            or meta["certificate"]["library"] != old.base
            or confirmed(base / "generated.mm")["sha256"] != meta["certificate"]["sha256"]
        ):
            raise ValueError("different references")
        for t in load(f):
            if t["id"] in audit and t["seed"] == audit[t["id"]]["seed"] and t["eligible"]:
                reference.setdefault(t["id"], t["steps"])
    records = []
    groups = {name: Counter() for name in ("reference", "model", "reference_only")}
    proofs = []
    for t in load(panel / "questions.jsonl.gz"):
        check_time(out)
        k = t["id"]
        q = Claim.read(t["q"])
        if q.identity() != k:
            raise ValueError("query drift")
        for name, path in (("reference", reference[k]), ("model", paths[k])):
            if not path:
                continue
            if not Game(old, q).complete(path):
                raise ValueError("invalid parent")
            data = inspect(lib, q, path, labels)
            records.append(dict(id=k, group=name, **data))
            if data["alternative"]:
                proofs.append((name + "." + k, q, data["alternative"]))
            targets = [name] + (["reference_only"] if not paths[k] else [])
            for target in targets:
                g = groups[target]
                g["proofs"] += 1
                for field in ("n", "local", "complete", "shorter", "saved"):
                    g[field] += data[field]
                    g["with_" + field] += bool(data[field])
    cert = export(lib, out / "copies.mm", proofs)
    dump(out / "ledger.jsonl.gz", records)
    write(
        out / "summary.json",
        dict(
            labels=labels, groups=groups, certificate=cert, ledger=checksum(out / "ledger.jsonl.gz")
        ),
    )
    print(groups, flush=True)


def verify_records(root):
    from .reproduce import sealed

    lib = Arena(root / "autoBasis", root / "corrected/shelf6/snapshot.mm")
    rows = root / "substitution/ledger.jsonl.gz"
    meta = read(root / "substitution/summary.json")
    if meta["ledger"] != checksum(rows):
        raise ValueError("modified edits")
    q = {t["id"]: Claim.read(t["q"]) for t in load(root / "outsidePanel/questions.jsonl.gz")}
    kept = (
        (t["group"] + "." + t["id"], q[t["id"]], t["alternative"])
        for t in load(rows)
        if t["alternative"]
    )
    sealed(root, "substitution/copies.mm", lib, kept, None)
    return meta["groups"]


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    examine(a.root, a.out)
