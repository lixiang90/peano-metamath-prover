"""A proposal stream with no access to logical rule patterns or proof graphs.

Only syntax declarations control the sampling distribution. All proposals are
locked in a separate process before semantic or proof diagnostics begin.
"""

from collections import Counter, defaultdict
from pathlib import Path
from random import Random
import argparse

from metamath_generator.parser import MetamathParser

from .core import Arena, Claim, Game
from .evaluate import panel
from .official import confirmed
from .produce import one
from .records import guard, dump, checksum, load, read, write
from .syntax import diagnose


class Sampler:
    def __init__(self, syntax, rng):
        # The syntax contains both elementary symbols and variable operators.
        # A production can name an operator or refer to another syntactic sort.
        self.rng = rng
        self.sorts = defaultdict(list)
        for typ, productions in syntax.items():
            for prod in productions:
                pattern = tuple(
                    (s in prod.variable_types, prod.variable_types.get(s, s)) for s in prod.pattern
                )
                self.sorts[typ].append(pattern)
        self.sorts = {t: sorted(v) for t, v in self.sorts.items()}

    def build(self):
        # Different subexpressions and premises may reuse an earlier subtree,
        # without knowing which formulas are true.
        rng = self.rng
        names = {}
        pool = defaultdict(list)
        sharing = rng.random() * 0.86

        def term(typ, depth, top=False):
            if pool[typ] and not top and rng.random() < sharing:
                return rng.choice(pool[typ])
            rules = self.sorts.get(typ, [])
            leaves = [p for p in rules if len(p) == 1 and not p[0][0]]
            if depth <= 0:
                rules = leaves
            if not top and (
                not rules
                or (not leaves and rng.random() < 0.15)
                or (len(rules) > len(leaves) and rng.random() < 0.15)
            ):
                word = "z" + str(len(names))
                names[word] = typ
            else:
                production = rng.choice(rules)
                pieces = tuple(term(t, depth - 1) if var else t for var, t in production)
                word = pieces[0] if len(pieces) == 1 else pieces
            pool[typ].append(word)
            return word

        depth = rng.randint(2, 5)
        n = rng.randint(0, 3)
        propositions = [term("wff", depth, True) for _ in range(n + 1)]
        j = rng.randrange(n + 1)
        goal = propositions.pop(j)
        return Claim(goal, tuple(dict.fromkeys(propositions)), tuple(names.items())).canonical(rng)[
            0
        ]


def propose(a):
    guard(a.base, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    file = a.base / "base.mm"
    confirmed(file)
    syntax = MetamathParser().parse_text(file.read_text(encoding="utf8")).syntax_rules
    if "statement" in syntax:
        raise ValueError("not a clean grammar")
    attempts = []
    distinct = {}
    for i in range(a.groups):
        seed = a.seed + i
        grammar = Sampler(syntax, Random(seed))
        for j in range(a.count):
            q = grammar.build()
            k = q.identity()
            is_new = k not in distinct
            attempts.append(dict(id=k, q=q.public(), seed=seed, slot=j, new=is_new))
            if is_new:
                distinct[k] = dict(id=k, q=q.public())
    meta = {}
    for name, rows in [("attempts", attempts), ("questions", distinct.values())]:
        path = a.out / (name + ".jsonl.gz")
        dump(path, rows)
        meta[name] = checksum(path)
    write(
        a.out / "lock.json",
        dict(
            sha=meta,
            seed=a.seed,
            groups=a.groups,
            per_group=a.count,
            grammar=checksum(file),
            total=len(attempts),
            n=len(distinct),
        ),
    )
    print("locked", len(attempts), "unique", len(distinct), flush=True)


def assess(a):
    guard(a.base, a.out)
    meta = read(a.out / "lock.json")
    for k, s in meta["sha"].items():
        if checksum(a.out / (k + ".jsonl.gz")) != s:
            raise ValueError("changed proposal")
    lib = Arena(a.base)
    proposals = panel(a.out / "questions.jsonl.gz")
    groups = {r["id"]: r["seed"] for r in load(a.out / "attempts.jsonl.gz") if r["new"]}
    audit = {}
    categories = Counter()
    for k, q in proposals:
        # One-step and direct-premise checks do not remove a single query.
        status, assignment = diagnose(q, lib, Random(int(k, 16)), conjecture=True, trials=32)
        trivial = q.goal in q.facts or bool(one(Game(lib, q)))
        audit[k] = dict(
            seed=groups[k],
            status=status,
            assignment=assignment,
            direct=trivial,
            nontrivial=not trivial,
            words=q.words(),
            conditions=len(q.facts),
        )
        categories[status] += 1
        if trivial:
            categories["direct"] += 1
        if status == "counterexample" and trivial:
            raise ValueError("invalid refutation or axiom inconsistency")
    write(a.out / "audit.json", audit)
    print("diagnostic", categories, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("op", choices=["propose", "assess"])
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, default=3277000)
    p.add_argument("--groups", type=int, default=32)
    p.add_argument("--count", type=int, default=32)
    a = p.parse_args()
    (propose if a.op == "propose" else assess)(a)
