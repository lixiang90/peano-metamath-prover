"""Conjecture a common abstraction of two independently proved statements.

This is sorted anti-unification. The conjecture is not itself a theorem until
an unrelated public search finds a complete proof. No operator is preferred.
"""

from collections import Counter, defaultdict
import argparse
from pathlib import Path
from random import Random

from .core import Arena, Claim, Game, head, tokens
from .pack import validated
from .produce import one
from .harvest import subsumes
from .records import check_time, guard, checksum, dump, write
from .syntax import diagnose


def match_head(lib, types, t):
    if not isinstance(t, tuple):
        return None, ()
    h = t[0]
    sort = types.get(h, lib.types.get(h))
    if sort in lib.operators:
        return ("type", sort), lib.operators[sort][1]
    f = lib.forms[h]
    return ("symbol", h), tuple(f.variable_types[x] for x in f.pattern[1:])


def common(lib, left, right):
    if left.facts or right.facts:
        raise ValueError("two premise-free examples required")
    a, b = dict(left.types), dict(right.types)
    shared = {}
    types = {}

    def pair(t, u, slot):
        if not isinstance(t, tuple) and not isinstance(u, tuple):
            if t == u and t not in a and u not in b:
                return t
            if t in a and u in b and a[t] == b[u]:
                slot = a[t]
        if (t, u) not in shared:
            name = "m" + str(len(shared))
            shared[t, u] = name
            types[name] = slot
        name = shared[t, u]
        if types[name] != slot and (slot, types[name]) not in lib.casts:
            raise ValueError("inconsistent sort on repeated pair")
        return name

    def merge(t, u, slot):
        op, xs = match_head(lib, a, t)
        other, ys = match_head(lib, b, u)
        if op is None or op != other or xs != ys:
            return pair(t, u, slot)
        h = op[1] if op[0] == "symbol" else pair(t[0], u[0], op[1])
        return (h, *(merge(v, w, k) for v, w, k in zip(t[1:], u[1:], xs, strict=True)))

    merged = merge(left.goal, right.goal, "wff")
    disjoint = []
    # Use the strongest common restrictions that both pullbacks obey.
    # This can over-restrict an otherwise valid generalization, never
    # permitting unverified cross-substitutions of bound variables.
    contents = {
        n: (set(tokens(t)) & a.keys(), set(tokens(u)) & b.keys()) for (t, u), n in shared.items()
    }

    def apart(v, w):
        for idx, s in enumerate((left, right)):
            if any(
                tuple(sorted((p, q))) not in s.distinct
                for p in contents[v][idx]
                for q in contents[w][idx]
            ):
                return False
        return True

    for i, v in enumerate(types):
        for w in list(types)[:i]:
            if apart(v, w):
                disjoint.append((v, w))
    return Claim(merged, (), tuple(types.items()), tuple(disjoint)).canonical()[0]


def buckets(lib, q):
    types = dict(q.types)

    def tag(t):
        h = head(t)
        return types.get(h, h)

    root = tag(q.goal)
    op, _ = match_head(lib, types, q.goal)
    roles = tuple(tag(t) for t in q.goal[1:]) if isinstance(q.goal, tuple) else ()
    yield (0, op)
    yield (1, root)
    yield (2, root, roles)
    for i, role in enumerate(roles):
        yield (3, root, i, role)


def build(a):
    guard(a.base, a.out, *a.graphs, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    sources = {}
    avoid = set(lib.direct_keys)
    idx = defaultdict(list)
    for f in a.graphs:
        for r in validated(f):
            avoid.add(r["id"])
            if r["eligible"] and not r["q"][1] and r["id"] not in sources:
                q = Claim.read(r["q"])
                loc = dict(
                    name=r["name"],
                    seed=r["seed"],
                    folder=f.name,
                    parent=r["id"],
                    kind="common",
                    indices=(),
                )
                sources[r["id"]] = (q, r["steps"], loc)
                for group in buckets(lib, q):
                    idx[group].append(r["id"])
    rng = Random(a.seed)
    keys = list(sources)
    seen = set()
    stats = Counter()
    proposals = {}
    parents = defaultdict(dict)
    blocked = set()
    print("source", len(sources), "buckets", len(idx), flush=True)
    for i in range(a.attempts):
        if i % 500 == 0:
            check_time()
        k = rng.choice(keys)
        x, px, loc = sources[k]
        group = rng.choice(tuple(buckets(lib, x)))
        partner = rng.choice(idx[group])
        y, py, dst = sources[partner]
        if loc["seed"] == dst["seed"]:
            stats["same_parent"] += 1
            continue
        pair = tuple(sorted((k, partner)))
        if pair in seen:
            stats["same_pair"] += 1
            continue
        seen.add(pair)
        z = common(lib, x, y)
        if not isinstance(z.goal, tuple) or z.words() > a.words:
            stats["content"] += 1
            continue
        code = z.identity()
        if code in avoid or code in blocked:
            stats["known_or_rejected"] += 1
            continue
        if code in proposals and proposals[code] != z:
            stats["different_scope"] += 1
            continue
        if not (subsumes(lib, z, x) and subsumes(lib, z, y)):
            raise ValueError("anti-unification failed to cover both examples")
        game = Game(lib, z)
        if code not in proposals and one(game):
            stats["direct"] += 1
            blocked.add(code)
            continue
        if game.complete(px) or game.complete(py):
            stats["same_proof"] += 1
            blocked.add(code)
            continue
        if code not in proposals:
            status, _ = diagnose(z, lib, Random(int(code, 16)), conjecture=True, trials=16)
            if status == "counterexample":
                stats["counterexample"] += 1
                blocked.add(code)
                continue
        parents[code][k] = loc
        parents[code][partner] = dst
        proposals[code] = z
        stats["accepted_pairs"] += 1
    rows = []
    for k, z in proposals.items():
        if k in blocked:
            continue
        locs = list(parents[k].values())
        support = len({d["seed"] for d in locs})
        rows.append(
            dict(
                id=k,
                q=z.public(),
                support=support,
                sources=len(locs),
                status="closed",
                words=z.words(),
                locs=locs,
                kind="common",
            )
        )
    # Half recurrent and half uniform among the remaining candidates. No
    # result from the evaluator contributes to the mixture.
    rng.shuffle(rows)
    rows.sort(key=lambda r: (-r["support"], -r["sources"]))
    n = min(len(rows), a.count)
    first = n // 2
    suffix = rows[first:]
    rng.shuffle(suffix)
    rows = rows[:first] + suffix
    files = {}
    for name, data in (
        ("private", rows),
        ("questions", ({"id": r["id"], "q": r["q"]} for r in rows[:n])),
    ):
        path = a.out / (name + ".jsonl.gz")
        dump(path, data)
        files[name] = checksum(path)
    audit = {
        r["id"]: dict(
            seed=r["locs"][0]["seed"],
            status=r["status"],
            words=r["words"],
            support=r["support"],
            cohort="recurrent" if i < first else "uniform",
        )
        for i, r in enumerate(rows[:n])
    }
    write(a.out / "audit.json", audit)
    write(
        a.out / "summary.json",
        dict(
            inputs={str(g): checksum(g / "summary.json") for g in a.graphs},
            seed=a.seed,
            attempts=a.attempts,
            source=len(sources),
            counts=stats,
            unique=len(rows),
            n=n,
            files=files,
            library=lib.base,
        ),
    )
    print(stats, "proposals", len(rows), "selected", n, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("graphs", type=Path, nargs="+")
    p.add_argument("--extra", type=Path)
    p.add_argument("--seed", type=int, default=3289881)
    p.add_argument("--count", type=int, default=1024)
    p.add_argument("--attempts", type=int, default=64000)
    p.add_argument("--words", type=int, default=72)
    build(p.parse_args())
