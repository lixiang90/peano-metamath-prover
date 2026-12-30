"""Search the grammar for operators supported by explicit premises.

Generic bounded backward search. A parameter missing from an inference conclusion
may be supplied by any local fact. Proof discharge is available only through a
previously discovered, proof-producing context.
"""

import argparse
from itertools import combinations, product
from pathlib import Path

from .core import Arena, Claim, Game, head, resolve, size, tokens, export
from .frame import Local, close, subforms, leaf, flatten, type_of, applicable, constructors
from .records import guard, dump, checksum, write, check_time
from .transport import Missing


class Bounded(Local):
    def __init__(self, lib):
        super().__init__(lib)
        self.free = []
        for n in sorted(lib.labels, key=lib.ref.get):
            r = lib.compile(n, 0)
            remaining = set(r.types) - set(tokens(r.conclusion))
            if len(remaining) != 1 or len(r.hypotheses) > 3:
                continue
            v = next(iter(remaining))
            if v in r.hypotheses:
                self.free.append((r, v))

    def alternatives(self, game, g, known):
        for r, v in self.free:
            if not isinstance(r.conclusion, int) and head(r.conclusion) != head(g):
                continue
            env = {}
            if not game.unify(r.conclusion, g, env, r.types):
                continue
            for h in known:
                bound = env.copy()
                if not game.unify(v, h, bound, r.types) or not game.legal(r.distinct, bound):
                    continue
                sub = tuple(resolve(h, bound) for h in r.hypotheses)
                if g not in sub:
                    yield r.label, sub

    def solve(self, q, limit=800, depth=9):
        game = Game(self.lib, q)
        cache = {}
        active = set()
        computed = {}

        def derive(g, facts, left, free):
            if g in facts:
                return leaf(g)
            if left <= 0 or (g, facts) in active or len(cache) >= limit:
                return None
            k = (g, facts, left, free)
            if k in cache:
                return cache[k]
            active.add((g, facts))
            cache[k] = None
            value = attempt(g, facts, left, free)
            active.remove((g, facts))
            cache[k] = value
            return value

        def attempt(g, facts, left, free):
            domain = frozenset(
                t
                for e in (g, *facts)
                for t in subforms(e)
                if type_of(self.lib, game.public, t) == "wff"
            )
            init = {t: leaf(t) for t in facts}
            if (domain, facts) not in computed:
                computed[domain, facts] = close(game, domain, init, self.forward)
            known = computed[domain, facts]
            if g in known:
                return known[g]
            primary = list(applicable(game, g, self.direct[head(g)]))
            for name, subs in primary:
                if all(h in known for h in subs):
                    return name, tuple(known[h] for h in subs)
            method = self.maps.get(head(g))
            if method:
                x = g[method.condition]
                revised = facts if x in facts else (*facts, x)
                y = derive(g[method.body], revised, left - 1, free)
                if y:
                    try:
                        return method.apply(y, x)
                    except Missing:
                        pass

            def branches(options, budget):
                ordered = sorted(
                    options,
                    key=lambda p: (
                        sum(size(t) for t in p[1] if t not in known),
                        self.lib.ref[p[0]],
                    ),
                )
                for name, subs in ordered:
                    if g in subs or max(map(size, subs), default=0) > q.words() * 2 + 9:
                        continue
                    children = []
                    for f in subs:
                        tr = known.get(f) or derive(f, facts, left - 1, budget)
                        if not tr:
                            break
                        children.append(tr)
                    else:
                        return name, tuple(children)
                return None

            tr = branches(primary, free)
            if tr or free <= 0:
                return tr
            return branches(self.alternatives(game, g, known), free - 1)

        for extra in range(3):
            t = derive(q.goal, q.facts, depth, extra)
            if t:
                steps = flatten(t, q.facts)
                if game.complete(steps):
                    return steps, len(cache)
        return None, len(cache)


def targets(lib, mode):
    unary = []
    binary = []
    for n, out, args in constructors(lib):
        if out == "wff" and args == (out,):
            unary.append(n)
        if out == "wff" and args == (out, out):
            binary.append(n)
    fields = (("a", "wff"), ("b", "wff"))
    if mode == "unary":
        expr = ["a", "b"]
        for n in (1, 2):
            for seq in product(unary, repeat=n):
                x = "a"
                for op in seq:
                    x = (op, x)
                expr.append(x)
        for g in expr:
            for amount in (1, 2):
                for used in combinations([t for t in expr if t != g], amount):
                    yield Claim(g, tuple(used), fields).canonical()[0]
    if mode == "binary":
        for op in binary:
            x = (op, "a", "b")
            for n in (1, 2):
                for used in combinations(("a", "b"), n):
                    yield Claim(x, used, fields).canonical()[0]
            for goal in ("a", "b"):
                yield Claim(goal, (x,), fields).canonical()[0]


def main(a):
    guard(a.base, a.previous, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.previous)
    logic = Bounded(lib)
    seen = set(lib.direct_keys)
    ledger = []
    solved = []
    for q in targets(lib, a.stage):
        if q.identity() in seen:
            continue
        seen.add(q.identity())
        check_time()
        path, used = logic.solve(q, limit=a.limit, depth=a.depth)
        row = dict(q=q.public(), steps=path, used=used)
        if path:
            lab = "form." + q.identity(with_d=True)
            row["label"] = lab
            solved.append((lab, q, path))
        ledger.append(row)
        print(q.describe(), len(path or ()), used, flush=True)
    cert = export(lib, a.out / "logic.mm", solved)
    dump(a.out / "records.jsonl.gz", ledger)
    write(
        a.out / "summary.json",
        dict(
            library=lib.base,
            stage=a.stage,
            attempts=len(ledger),
            ledger=checksum(a.out / "records.jsonl.gz"),
            certificate=cert,
            limit=a.limit,
            depth=a.depth,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "previous", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("stage", choices=("unary", "binary"))
    p.add_argument("--limit", type=int, default=180)
    p.add_argument("--depth", type=int, default=7)
    main(p.parse_args())
