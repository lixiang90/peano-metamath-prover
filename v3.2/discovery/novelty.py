"""Analyze exact internal judgments and machine-composed rule neighborhoods."""

import argparse
from pathlib import Path

from .core import Arena, Game, Claim, resolve, key
from .records import guard, check_time, checksum, dump, write, read, load
from .pack import validated
from .rollout import read_trials
from .mine import tree
from .produce import structural


def internal(lib, q, path):
    """Postorder judgments with the actual substitution and only used hypotheses."""
    game = Game(lib, q)
    state = game.play(path)
    if not game.closed(state):
        raise ValueError("non-proof in training material")
    env = game.fill(state, lambda: None)
    variables = dict(q.types)
    for v in env.values():
        if isinstance(v, str) and v.startswith("scale-dummy-"):
            variables[v] = "var"
    ledger = []
    stack = []
    for pos in reversed(range(len(path))):
        a = path[pos]
        if a.startswith("@"):
            stack.append(({int(a[1:])}, 1))
            continue
        node = lib.compile(a, pos)
        premises = set()
        size = 1
        for _ in node.hypotheses:
            refs, num = stack.pop()
            premises.update(refs)
            size += num
        goal = resolve(node.conclusion, env)
        facts = tuple(q.facts[i] for i in sorted(premises))
        x = Claim(goal, facts, tuple(variables.items()), q.distinct).canonical()[0]
        ledger.append((pos, x, size))
        stack.append((premises, size))
    if (
        len(stack) != 1
        or stack[0][1] != len(path)
        or ledger
        and ledger[-1][1].goal != q.canonical()[0].goal
    ):
        raise ValueError("tree to path mismatch")
    return ledger


def symmetry(q):
    # Only an audit. Treat flipping individual binary equalities as possible
    # overlap when they have the same unlabeled, position-free variable types.
    sorts = dict(q.types)

    def erase(t):
        if isinstance(t, tuple):
            args = [erase(a) for a in t[1:]]
            if t[0] == "=":
                args.sort(key=str)
            return (sorts.get(t[0], t[0]), *args)
        return sorts.get(t, t)

    return key([erase(q.goal), sorted((erase(t) for t in q.facts), key=str)])


def analyze(lib, inputs, trials, selected=None):
    if trials and len(trials) != len(inputs):
        raise ValueError("pair each graph snapshot with its own rollout snapshot")
    seen = set()
    proof_count = 0
    signatures = {
        f: set()
        for f in (
            "internal",
            "coarse",
            "rules",
            "whole",
            "shape",
            "edge",
            "junction",
            "plans",
            "root",
        )
    }
    for i, f in enumerate(inputs):
        rows = read_trials(trials[i]) if trials else {}
        for r in validated(f):
            ident = r["id"]
            uid = (ident, r["seed"])
            if not r["eligible"] or uid in seen or (selected is not None and uid not in selected):
                continue
            seen.add(uid)
            if len(seen) % 1000 == 0:
                check_time()
            q = Claim.read(r["q"])
            paths = {
                tuple(r["steps"]),
                *(tuple(b["path"]) for b in rows.get(ident, []) if b["won"]),
            }
            for path in sorted(paths):
                proof_count += 1
                sig = signatures
                sig["rules"].update(a for a in path if not a.startswith("@"))
                for i, c, m in internal(lib, q, path):
                    if i or len(c.facts) < len(q.facts):
                        sig["internal"].add(c.identity())
                    sig["coarse"].add(symmetry(c))
                    sig["whole"].add(c.identity())
                    sig["root"].add(Claim(c.goal, (), c.types).canonical()[0].identity())
                    steps = path[i : i + m]
                    sig["plans"].add(key(["@" if s.startswith("@") else s for s in steps]))
                    sig["shape"].add(structural(lib, steps)[0])
                sig["edge"].update(key(t) for t in structural(lib, path)[2])
                sig["junction"].update(key(t) for t in junctions(tree(lib, path)))
    return signatures, dict(cases=len(seen), proofs=proof_count)


def junctions(root):
    if not root:
        return
    rule, children = root
    branches = tuple(node[0] if node else "@" for node in children)
    if len(branches) >= 2 and branches.count("@") <= len(branches) - 2:
        yield (rule, *branches)
    for c in children:
        yield from junctions(c)


def score(lib, row, sigs, mod=5):
    q = Claim.read(row["q"])
    shape, forks, edges = structural(lib, row["steps"])
    choices = [("edge", e) for e in edges]
    choices.extend(("junction", t) for t in junctions(tree(lib, row["steps"])))
    new = [
        key(t)
        for part, t in choices
        if key(t) not in sigs[part] and all(x == "@" or x in sigs["rules"] for x in t)
    ]
    keep = all(x.startswith("@") or x in sigs["rules"] for x in row["steps"])
    return dict(
        clean=row["id"] not in sigs["whole"],
        strict=symmetry(q) not in sigs["coarse"],
        new_root=Claim(q.goal, (), q.types).canonical()[0].identity() not in sigs["root"],
        unseen=shape not in sigs["shape"],
        novel_bridge=bool(new) and keep,
        hash_split=bool(keep and any(int(h, 16) % mod == 0 for h in new)),
    )


def main(a):
    guard(a.base, a.out, *a.inputs, *a.trials, *a.tables, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    selected = None
    if a.tables:
        import numpy as np

        selected = set()
        for f in a.tables:
            if checksum(f / "table.npz") != read(f / "table.json")["sha"]:
                raise ValueError("corrupt supervision")
            with np.load(f / "table.npz") as data:
                selected.update(
                    (k.decode(), int(parent))
                    for k, parent in zip(data["idh"], data["parent"], strict=True)
                )
    lib = Arena(a.base, a.extra)
    sigs, report = analyze(lib, a.inputs, a.trials, selected)
    if selected is not None and len(selected) != report["cases"]:
        raise ValueError("untraced training cases")
    file = a.out / "keys.jsonl.gz"
    dump(file, ({"name": k, "keys": sorted(s)} for k, s in sigs.items()))
    report.update(
        counts={k: len(s) for k, s in sigs.items()},
        sha=checksum(file),
        sources=list(map(str, a.inputs)),
        trials=list(map(str, a.trials)),
        tables=list(map(str, a.tables)),
        library=lib.base,
    )
    write(a.out / "summary.json", report)
    print(report["cases"], report["proofs"], report["counts"], flush=True)


def index(p):
    if checksum(p / "keys.jsonl.gz") != read(p / "summary.json")["sha"]:
        raise ValueError("corrupt novelty index")
    return {r["name"]: set(r["keys"]) for r in load(p / "keys.jsonl.gz")}


def augment(lib, keys, input_dir, panel, mod=5):
    audit = read(panel / "audit.json")
    lo = set()
    for r in validated(input_dir):
        if r["id"] not in audit or r["id"] in lo:
            continue
        lo.add(r["id"])
        audit[r["id"]].update(score(lib, r, keys, mod))
    if lo != set(audit):
        raise ValueError("unidentified held-out question")
    return audit


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("inputs", type=Path, nargs="+")
    p.add_argument("--trials", type=Path, nargs="*", default=[])
    p.add_argument("--tables", type=Path, nargs="*", default=[])
    p.add_argument("--extra", type=Path)
    main(p.parse_args())
