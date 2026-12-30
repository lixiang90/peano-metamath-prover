"""Discover contexts that preserve inference, by search over the syntax grammar.

For every unary hole in every formula constructor, try mapping the assumptions
and conclusion of the primitive rules through the same context. No label or
specific theorem family is selected. A discovered map can itself be applied to
the derivation trees of machine and library lemmas.
"""

import argparse
from pathlib import Path

from .core import Arena, Game, Claim, export, resolve, root, tokens
from .records import guard, check_time, write


def contexts(lib, typ="wff"):
    for symbol, prod in sorted(lib.forms.items()):
        if prod.output_type != typ:
            continue
        pattern = prod.pattern
        if pattern[0] in prod.variable_types:
            names = lib.atoms[prod.variable_types[pattern[0]]]
        else:
            names = [symbol]
        args = tuple(prod.variable_types[s] for s in pattern[1:])
        for n in names:
            for i, t in enumerate(args):
                if t == typ:
                    yield n, args, i


def mapped(ctx, q):
    op, args, at = ctx
    fields = [(f"ctx{i}", t) for i, t in enumerate(args) if i != at]

    def wrap(t):
        return (op, *(t if i == at else f"ctx{i}" for i in range(len(args))))

    return Claim(
        wrap(q.goal), tuple(wrap(h) for h in q.facts), (*q.types, *fields), q.distinct
    ).canonical()[0]


def embed(ctx):
    p = mapped(ctx, Claim("P", (), (("P", "wff"),)))
    op, args, at = ctx
    return Claim(p.goal, (p.goal[at + 1],), p.types, p.distinct).canonical()[0]


class Exhausted(Exception):
    pass


def shallow(game, nodes=3, work=25000):
    """Iterative deepening counts logical applications; $e closes a leaf."""
    used = 0

    def dfs(s, left):
        nonlocal used
        if not s.goals:
            return s.path if game.closed(s) else None
        rigid = resolve(s.goals[0], s.env)
        if left < 0 or (not game.hyp and len(s.goals) > left):
            return None
        if rigid in game.fact_set:
            seq = (game.hyp[game.facts.index(rigid)],)
        elif left == 0:
            seq = game.hyp
        else:
            h = root(s.goals[0], s.env)
            seq = (*game.hyp, *game.lib.eligible(h))
        for lab in seq:
            used += 1
            if used > work:
                raise Exhausted
            nxt = game.apply(s, lab)
            if nxt is None:
                continue
            cost = int(not lab.startswith("@"))
            if cost and rigid in (resolve(g, nxt.env) for g in nxt.goals[: game.lib.arities[lab]]):
                if not any(isinstance(w, int) for w in tokens(rigid)):
                    continue
            ans = dfs(nxt, left - cost)
            if ans:
                return ans
        return None

    try:
        for n in range(1, nodes + 1):
            result = dfs(game.root, n)
            if result:
                return result, used
    except Exhausted:
        pass
    return None, used


def primitives(a):
    guard(a.base, a.out, *([a.extra] if a.extra else []))
    lib = Arena(a.base, a.extra)
    a.out.mkdir(parents=True, exist_ok=False)
    rules = {
        n: q
        for n, q in lib.rules_as_claims.items()
        if q.facts and lib.raw.assertions[n].kind == "$a"
    }
    output = {}
    trials = []
    contexts_seen = list(contexts(lib))
    for i, ctx in enumerate(contexts_seen):
        tasks = {"*": embed(ctx), **{s: mapped(ctx, q) for s, q in rules.items()}}
        for n, q in tasks.items():
            check_time()
            path, cost = shallow(Game(lib, q), a.nodes, a.work)
            ident = q.identity(with_d=True)
            record = dict(ctx=i, source=n, q=q.public(), work=cost, path=path)
            if path:
                label = "transport." + ident
                record.update(label=label)
                output[label] = (label, q, path)
                print(ctx[0], ctx[2], n, path, flush=True)
            trials.append(record)
    cert = export(lib, a.out / "seeds.mm", output.values())
    write(a.out / "seeds.json", dict(tasks=trials, contexts=contexts_seen, certificate=cert))
    print("contexts", len(contexts_seen), "probes", len(trials), "solved", len(output), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--extra", type=Path)
    p.add_argument("--nodes", type=int, default=3)
    p.add_argument("--work", type=int, default=48000)
    primitives(p.parse_args())
