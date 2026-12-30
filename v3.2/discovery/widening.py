"""Synthesize type promotions through anonymous typed anchors.

From the grammar alone, try replacing a metavariable sort by a less restrictive
one at all its uses. The old and the new expressions furnish a tiny domain of
candidate substitutions, without any proof script. A single unrestricted
outer inference is followed by a chart of strictly smaller obligations.
"""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import product, islice
from pathlib import Path
from time import perf_counter

from .core import Arena, Claim, Game, State, export, head, rename, tokens, resolve, size
from .strengthen import objects
from .records import check_time, guard, write, checksum, dump
from .produce import one


def candidates(lib, claims=None):
    for name, q in (lib.rules_as_claims if claims is None else claims).items():
        if q.facts:
            continue
        for mode, typ, v in objects(lib, q):
            if mode != "widen":
                continue
            new = tuple((k, typ if k == v else t) for k, t in q.types)
            yield name, q, Claim(q.goal, q.facts, new, q.distinct), v


class Budget(Exception):
    pass


class Chart:
    def __init__(self, lib, context, work, stats):
        self.game = Game(lib, context)
        self.lib = lib
        self.work = work
        self.counts = stats
        self.try_goal = lru_cache(maxsize=8192)(self._try_goal)

    def alternatives(self, goal):
        s = State((goal,), {}, {}, (), ())
        for a in self.lib.eligible(head(goal)):
            if self.work <= 0:
                raise Budget
            self.work -= 1
            self.counts["attempts"] += 1
            t = self.game.apply(s, a)
            if t is not None:
                yield a, t

    def _try_goal(self, goal):
        self.counts["subgoals"] += 1
        matches = []
        for lab, t in self.alternatives(goal):
            if not t.goals and self.game.closed(t):
                return (lab,)
            sub = tuple(resolve(g, t.env) for g in t.goals)
            if not sub or any(isinstance(u, int) for u in tokens(sub)):
                continue
            if all(size(h) < size(goal) for h in sub):
                matches.append((sum(size(h) for h in sub), lab, sub))
        for _, lab, sub in sorted(matches, key=lambda r: (r[0], self.lib.ref[r[1]])):
            path = [lab]
            for g in sub:
                p = self.try_goal(g)
                if p is None:
                    break
                path.extend(p)
            else:
                return tuple(path)
        return None


def options(lib, domain, typ):
    return tuple(dict.fromkeys(x for x, s in domain if s == typ or (typ, s) in lib.casts))


def prove(lib, source, target, changed, work=180000, cap=48, deep=False):
    old = dict(source.types)
    after = dict(target.types)
    private = "anchor"
    assert private not in old
    d = tuple(sorted((*target.distinct, *(tuple(sorted((private, u))) for u in after))))
    extra = Claim(target.goal, target.facts, (*target.types, (private, old[changed])), d)
    source_goal = rename(source.goal, {changed: private})
    public = Game(lib, target)
    counts = Counter()
    chart = Chart(lib, extra, work, counts)
    domain = [
        (private, old[changed]),
        (changed, after[changed]),
        (source_goal, "wff"),
        (target.goal, "wff"),
    ]
    if deep:
        domain.extend(target.types)
    try:
        direct = chart.try_goal(target.goal)
        if direct and public.complete(direct):
            return direct, counts, None
        for label, t in chart.alternatives(target.goal):
            if not t.goals:
                continue
            goals = tuple(resolve(g, t.env) for g in t.goals)
            metas = sorted({v for v in tokens(goals) if isinstance(v, int)})
            if not metas:
                continue
            choices = [options(lib, domain, t.types[v]) for v in metas]
            if any(not x for x in choices):
                continue
            for values in islice(product(*choices), cap):
                env = t.env | dict(zip(metas, values, strict=True))
                if not chart.game.legal(t.constraints, env):
                    continue
                sub = tuple(resolve(g, env) for g in goals)
                if target.goal in sub:
                    continue
                counts["anchored"] += 1
                path = [label]
                for g in sub:
                    part = chart.try_goal(g)
                    if not part:
                        break
                    path.extend(part)
                else:
                    # Throw away even the private anchor. The unifier must
                    # recover every argument just from the public proof steps.
                    if public.complete(path):
                        return tuple(path), counts, sub
                    counts["failed_replay"] += 1
    except Budget:
        counts["budget"] += 1
    return None, counts, None


def main(a):
    start = perf_counter()
    guard(a.base, a.out, *([a.extra] if a.extra else []))
    lib = Arena(a.base, a.extra)
    a.out.mkdir(parents=True, exist_ok=False)
    seen = set(lib.direct_keys)
    results = []
    found = []
    counts = Counter()
    for name, source, target, v in candidates(lib):
        check_time()
        k = target.identity()
        if k in seen or one(Game(lib, target)):
            counts["present"] += 1
            continue
        seen.add(k)
        path, actions, sub = prove(lib, source, target, v, a.work, a.cap, a.deep)
        counts.update(actions)
        counts["targets"] += 1
        record = dict(
            source=name,
            old=source.public(),
            q=target.public(),
            variable=v,
            id=k,
            steps=path,
            stats=actions,
            subgoals=sub,
        )
        if path:
            lab = "widen." + k
            record["label"] = lab
            found.append((lab, target, path))
            counts["solved"] += 1
            print("promoted", name, v, len(path), path[0], flush=True)
        results.append(record)
    dump(a.out / "attempts.jsonl.gz", results)
    cert = export(lib, a.out / "widened.mm", found)
    write(
        a.out / "summary.json",
        dict(
            library=lib.base,
            stats=counts,
            seconds=round(perf_counter() - start, 2),
            work=a.work,
            cap=a.cap,
            deep=a.deep,
            certificate=cert,
            sha=checksum(a.out / "attempts.jsonl.gz"),
        ),
    )
    print(counts, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--extra", type=Path)
    p.add_argument("--work", type=int, default=180000)
    p.add_argument("--cap", type=int, default=48)
    p.add_argument("--deep", action="store_true")
    main(p.parse_args())
