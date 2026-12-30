"""Abstract recurrent connected subproofs by re-unifying the rules from scratch.

A cut is a premise. Only rule applications are retained, never the concrete
substitution or even the particular formula chosen by the source generator.
"""

from collections import Counter
from pathlib import Path
from functools import lru_cache
import argparse

from .core import Arena, Claim, Game, State, export, resolve, tokens
from .pack import validated
from .produce import one
from .records import check_time, guard, write, checksum, read, dump, load
from .rollout import read_trials
from .official import confirmed

GAP = "?"


def tree(lib, path):
    nodes = []
    for step in reversed(path):
        if step.startswith("@"):
            nodes.append(None)
            continue
        children = tuple(nodes.pop() for _ in range(lib.arities[step]))
        nodes.append((step, children))
    if len(nodes) != 1:
        raise ValueError("invalid preorder proof")
    return nodes[0]


def spans(node, max_nodes=4):
    if node is None:
        return [(0, (GAP,))], set()
    name, children = node
    parts = [(1, (name,))]
    result = set()
    for child in children:
        options, found = spans(child, max_nodes)
        result.update(found)
        parts = [(i + j, a + b) for i, a in parts for j, b in options if i + j <= max_nodes]
    result.update(path for n, path in parts if n >= 2)
    return [(0, (GAP,)), *parts], result


def principal(lib, shape):
    """Most general replay subject to the current typed unifier and $d."""
    game = Game(lib, Claim(-1, (), ()))
    s = State((-1,), {}, {-1: "wff"}, (), ())
    pending = []
    for a in shape:
        if not s.goals:
            return None
        if a == GAP:
            pending.append(s.goals[0])
            s = State(s.goals[1:], s.env, s.types, s.constraints, s.path + (a,))
        else:
            s = game.apply(s, a)
            if s is None:
                return None
    if s.goals:
        return None
    terms = iter(pending)
    facts = {}
    steps = []
    for a in shape:
        if a == GAP:
            x = resolve(next(terms), s.env)
            a = facts.setdefault(x, f"@{len(facts)}")
        steps.append(a)
    g = resolve(-1, s.env)
    if g in facts:
        return None
    d = set()
    for x, y in s.constraints:
        left = {t for t in tokens(resolve(x, s.env)) if isinstance(t, int)}
        right = {t for t in tokens(resolve(y, s.env)) if isinstance(t, int)}
        if left & right:
            return None
        d.update(tuple(sorted((a, b))) for a in left for b in right)
    q = Claim(g, tuple(facts), tuple(s.types.items()), tuple(sorted(d))).canonical()[0]
    if not Game(lib, q).complete(steps):
        return None
    return q, tuple(steps)


def make(a):
    guard(a.base, a.out, *a.graphs, *a.trials, *([a.extra] if a.extra else []))
    lib = Arena(a.base, a.extra)
    trials = {}
    for file in a.trials:
        trials.update(read_trials(file))
    a.out.mkdir(parents=True, exist_ok=False)
    counts = Counter()
    pool = {}

    @lru_cache(maxsize=None)
    def candidate(span):
        counts["patterns"] += 1
        if span.count(GAP) > a.max_open:
            return
        p = principal(lib, span)
        if not p:
            return
        q, path = p
        ident = q.identity()
        if q.words() > a.words or ident in lib.direct_keys or one(Game(lib, q)):
            return
        if ident not in pool:
            pool[ident] = dict(
                q=q.public(),
                id=ident,
                steps=path,
                parents=set(),
                occurrences=set(),
                uses=0,
                words=q.words(),
                winners=set(),
            )
        return ident

    used = set()
    for folder in a.graphs:
        for row in validated(folder):
            if not row["eligible"] or row["id"] in used:
                continue
            used.add(row["id"])
            if len(used) % 1000 == 0:
                check_time(a.out)
            paths = [tuple(b["path"]) for b in trials.get(row["id"], []) if b["won"]]
            if a.generated or not a.trials:
                paths.append(tuple(row["steps"]))
            for path in set(paths):
                if not Game(lib, Claim.read(row["q"])).complete(path):
                    raise ValueError("training claim unavailable in snapshot")
                counts["proofs"] += 1
                for fragment in sorted(spans(tree(lib, path), a.size)[1]):
                    ident = candidate(fragment)
                    if ident is None or ident == row["id"]:
                        continue
                    e = pool[ident]
                    e["parents"].add(row["seed"])
                    e["occurrences"].add(row["id"])
                    e["uses"] += 1
                    if path != tuple(row["steps"]):
                        e["winners"].add(row["id"])
    rows = []
    for r in pool.values():
        if len(r["parents"]) < a.parents:
            continue
        r["label"] = "lemma." + r["id"]
        r["sources"] = sorted(r.pop("occurrences"))
        r["learned"] = len(r.pop("winners"))
        r["parents"] = sorted(r["parents"])
        length = sum(not k.startswith("@") for k in r["steps"])
        r["savings"] = (length - 1) * len(r["sources"])
        r["score"] = r["savings"] / (1 + 0.02 * r["words"])
        rows.append(r)
    rows.sort(key=lambda x: (-x["score"], x["id"]))
    counts["joint"] = len(rows)
    rows = rows[: a.limit]
    cert = export(
        lib, a.out / "candidates.mm", [(r["label"], Claim.read(r["q"]), r["steps"]) for r in rows]
    )
    dump(a.out / "candidates.jsonl.gz", rows)
    report = dict(
        counts=counts,
        eligible=len(used),
        selected=len(rows),
        sha=checksum(a.out / "candidates.jsonl.gz"),
        certificate=cert,
        config=dict(
            size=a.size,
            max_open=a.max_open,
            words=a.words,
            parents=a.parents,
            generated=a.generated,
            graphs=[str(p) for p in a.graphs],
            trials=[str(p) for p in a.trials],
        ),
    )
    write(a.out / "summary.json", report)
    print(counts, "eligible", len(used), "selected", len(rows), flush=True)
    for r in rows[:4]:
        print(len(r["sources"]), Claim.read(r["q"]).describe()[:100], flush=True)


def candidates(folder):
    file = folder / "candidates.jsonl.gz"
    report = read(folder / "summary.json")
    if (
        confirmed(folder / "candidates.mm")["sha256"] != report["certificate"]["sha256"]
        or checksum(file) != report["sha"]
    ):
        raise ValueError("changed candidate library")
    return list(load(file))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("graphs", type=Path, nargs="+")
    p.add_argument("--trials", type=Path, nargs="*", default=[])
    p.add_argument("--extra", type=Path)
    p.add_argument("--generated", action="store_true")
    p.add_argument("--limit", type=int, default=96)
    p.add_argument("--size", type=int, default=4)
    p.add_argument("--max-open", type=int, default=4)
    p.add_argument("--words", type=int, default=108)
    p.add_argument("--parents", type=int, default=3)
    make(p.parse_args())
