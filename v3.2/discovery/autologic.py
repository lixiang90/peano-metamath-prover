"""Find inference projections in the uninterpreted grammar of the raw system."""

import argparse
from dataclasses import dataclass
from pathlib import Path

from .contextual import shallow
from .core import Arena, Claim, Game, export, head
from .frame import constructors, flatten, leaf
from .records import check_time, checksum, dump, guard, write


@dataclass(frozen=True)
class FoldRule:
    label: str
    op: str
    body: int
    arg: int
    major: int

    def apply(self, proof, second):
        return self.label, ((proof, second) if self.major == 0 else (second, proof))


def detachments(lib):
    for n in lib.labels:
        r = lib.compile(n, 0)
        if len(r.hypotheses) != 2 or r.distinct or not isinstance(r.conclusion, int):
            continue
        for i, g in enumerate(r.hypotheses):
            x = r.hypotheses[1 - i]
            if (
                not isinstance(x, int)
                or x == r.conclusion
                or not isinstance(g, tuple)
                or len(g) != 3
                or isinstance(g[0], int)
            ):
                continue
            for j in (1, 2):
                if g[j] == x and g[3 - j] == r.conclusion:
                    yield FoldRule(n, head(g), 3 - j, j, i)


def heads(lib, op):
    """One-input judgments exposing the same two arguments under a new head."""
    for name in lib.labels:
        r = lib.compile(name, 0)
        if (
            head(r.conclusion) != op
            or len(r.hypotheses) != 1
            or r.distinct
            or not isinstance(r.hypotheses[0], tuple)
        ):
            continue
        g = r.hypotheses[0]
        if (
            len(g) == 3
            and not isinstance(g[0], int)
            and all(isinstance(x, int) for x in g[1:])
            and g[1] != g[2]
            and set(g[1:]) == set(r.conclusion[1:])
        ):
            yield name, g[0], tuple(g.index(v) for v in r.conclusion[1:])


def decompose(lib, source, link, alias=None, pack=None):
    q = lib.rules_as_claims[source]
    facts = list(q.facts)
    proof = (source, tuple(leaf(t) for t in q.facts))
    goal = q.goal
    if alias:
        n, op, order = alias
        if op != head(goal):
            return
        goal = (link.op, *(goal[j] for j in order))
        proof = (n, (proof,))

    def justify(g):
        if pack and head(g) in pack and isinstance(g, tuple):
            n, permutation = pack[head(g)]
            return n, tuple(justify(g[j]) for j in permutation)
        if g not in facts:
            facts.append(g)
        return leaf(g)

    while head(goal) == link.op:
        proof = link.apply(proof, justify(goal[link.arg]))
        goal = goal[link.body]
        new = Claim(goal, tuple(facts), q.types, q.distinct)
        qc, mapping = new.canonical()
        prefix = flatten(proof, new.facts)
        yield qc, tuple(mapping.get(a, a) for a in prefix)


def diagonals(lib):
    for n, out, args in constructors(lib):
        if out == "wff" and args == (out, out):
            yield n, Claim((n, "lv0", "lv0"), (), (("lv0", out),))


def products(lib):
    for name in sorted(lib.labels, key=lib.ref.get):
        r = lib.compile(name, 0)
        if (
            len(r.hypotheses) < 2
            or not isinstance(r.conclusion, tuple)
            or r.distinct
            or not all(isinstance(i, int) for i in r.hypotheses)
            or len(set(r.hypotheses)) != len(r.hypotheses)
            or len(r.conclusion) != len(r.hypotheses) + 1
            or set(r.conclusion[1:]) != set(r.hypotheses)
        ):
            continue
        symbol = head(r.conclusion)
        if not isinstance(symbol, int):
            yield symbol, name, tuple(r.conclusion.index(v) for v in r.hypotheses)


def factor(lib):
    for op, rule, fields in products(lib):
        for n, q in sorted(lib.rules_as_claims.items(), key=lambda p: lib.ref[p[0]]):
            if not any(head(t) == op for t in q.facts):
                continue
            facts = []

            def split(g):
                if isinstance(g, tuple) and head(g) == op:
                    return rule, tuple(split(g[j]) for j in fields)
                if g not in facts:
                    facts.append(g)
                return leaf(g)

            tree = (n, tuple(split(f) for f in q.facts))
            raw = Claim(q.goal, tuple(facts), q.types, q.distinct)
            qc, perm = raw.canonical()
            steps = tuple(perm.get(s, s) for s in flatten(tree, raw.facts))
            yield [n, rule], qc, steps


def candidates(lib, stage):
    if stage == "factor":
        yield from factor(lib)
        return
    if stage == "diagonal":
        for n, q in diagonals(lib):
            proof, cost = shallow(Game(lib, q), 3, 45000)
            yield n, q, proof
        return
    for d in detachments(lib):
        aliases = list(heads(lib, d.op)) if stage == "aliases" else [None]
        for n in sorted(lib.labels, key=lib.ref.get):
            for alias in aliases:
                for q, path in decompose(lib, n, d, alias):
                    yield [d.label, n, alias], q, path


def run(a):
    guard(a.base, a.out, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    seen = set(lib.direct_keys)
    log = []
    chosen = []
    for source, q, path in candidates(lib, a.stage):
        if q.goal in q.facts or q.identity() in seen:
            continue
        check_time()
        if not path or not Game(lib, q).complete(path):
            log.append(dict(source=source, q=q.public(), success=False))
            continue
        sig = q.identity(with_d=True)
        seen.add(q.identity())
        label = "logic." + sig
        chosen.append((label, q, path))
        log.append(dict(label=label, source=source, q=q.public(), steps=path, success=True))
    dump(a.out / "records.jsonl.gz", log)
    cert = export(lib, a.out / "logic.mm", chosen)
    write(
        a.out / "summary.json",
        dict(
            stage=a.stage,
            library=lib.base,
            attempts=len(log),
            closed=len(chosen),
            ledger=checksum(a.out / "records.jsonl.gz"),
            certificate=cert,
        ),
    )
    print(a.stage, len(log), len(chosen))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("stage", choices=("prefix", "aliases", "diagonal", "factor"))
    p.add_argument("--extra", type=Path)
    run(p.parse_args())
