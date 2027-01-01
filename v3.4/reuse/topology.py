"""Name-free structural diagnostics. No mathematical operator is special."""

from collections import Counter
from .cuts import tree


def skeleton(arities, path):
    """Erase unary wrappers and premise IDs; flag joins of two distinct derivations.

    A join requires two children with primitive inferences on both sides.
    Neither child's ordered proof tree can be a subtree of the other.
    A balanced join also requires at least two primitive steps on each side.
    """
    counts = Counter()

    def visit(node):
        idx, branches = node
        if idx < 0:
            return -1, frozenset(), 0
        children = [visit(v) for v in branches]
        material = [(top, all_, k) for top, all_, k in children if k]
        if len(material) >= 2:
            live = False
            large = False
            for j, (x, a, m) in enumerate(material):
                for y, b, n in material[:j]:
                    if x not in b and y not in a:
                        live = True
                        large |= min(n, m) >= 2
            counts.update(join=int(live), balanced=int(large))
        if len(children) == 1:
            counts["unary"] += 1
        code = (idx, tuple(t for t, _, _ in children))
        descendants = {code}
        for _, group, _ in children:
            descendants.update(group)
        return code, frozenset(descendants), 1 + sum(n for _, _, n in children)

    code, _, n = visit(tree(arities, path))

    def reduce(x):
        if x == -1:
            return -1
        i, args = x
        if len(args) == 1:
            return reduce(args[0])
        return i, tuple(map(reduce, args))

    counts.update(
        calls=n, different=len({t for t in path if t >= 0}), premises=len({t for t in path if t < 0})
    )
    return reduce(code), counts


def channels(g, rows, library):
    arities = [len(d.statement.premises) for d in g.blueprints]
    graph = []
    for r, d in zip(rows, library, strict=True):
        code, c = skeleton(arities, d.path)
        pools = set(r["cohort"])
        if "reserve" not in pools:
            pools.add("recent")
            if r["fresh"]:
                pools.add("recent_fresh")
            for label in list(pools):
                if c["join"]:
                    pools.add(label + "_joining")
                if c["balanced"]:
                    pools.add(label + "_balanced")
            if r["support"].get("latent"):
                pools.add("latent")
            if r["lineage"] is not None:
                pools.add("descendant")
                if r["lineage"][1][0] == r["derivation"][0]:
                    pools.add("traceable")
        if c["join"]:
            pools.add("joining")
        if c["balanced"]:
            pools.add("branch")
        graph.append((pools, code))
    names = sorted(set.union(*(v for v, _ in graph)))
    return {name: [name in pools for pools, _ in graph] for name in names}, [v for _, v in graph]
