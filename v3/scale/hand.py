"""Training-free proof-tree search with flexible child order and lookahead.

Use the same Problem.apply as the learned policy, but choose the next premise by
constraints. Each popped partial proof, including a leaf, costs one expansion.
All temporary unification and goal-closure probes also consume the work budget.
"""

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import lru_cache
from heapq import heappop, heappush
from pathlib import Path
from time import perf_counter

from v3.bridges.search import setup
from v3.generic.study import save
from v3.reuse.assets import write, checksum
from v3.rounds.data import public_state

from .calculus import Library, Problem, resolve, symbols
from .certify import questions
from .data import PLAN
from .search import Frontier, Limit, Strategy, head


class Buckets:
    def __init__(self, lib):
        self.all = defaultdict(list)
        self.closed = defaultdict(list)
        for label in lib.labels:
            r = lib.compile(label, 0)
            op = head(r.conclusion)
            key = None if isinstance(op, int) else op
            self.all[key].append(label)
            if not r.hypotheses:
                self.closed[key].append(label)
        self.every = lib.labels

    def matches(self, goal, *, closed=False):
        table = self.closed if closed else self.all
        h = head(goal)
        if isinstance(h, int):
            return (
                [x for vals in table.values() for x in vals] if closed else self.every
            )
        return (*table[h], *table[None])


def all_parts(t):
    yield t
    if isinstance(t, tuple):
        for k in t[1:]:
            yield from all_parts(k)


class Lookahead(Frontier):
    def __init__(self, p, buckets, cap, mode):
        super().__init__(p, Strategy(mode), cap)
        self.buckets = buckets
        self.closed = {}
        self.parts = {k for f in p.facts for k in all_parts(f)}
        self.tails = {f[2] for f in p.facts if head(f) == "implies"}
        self.queue = [(0.0, 0, 0.0, p.root, ((),), ())]
        self.seen = set()
        self.evidence = {
            label: frozenset(symbols(f, {})) & p.public.keys()
            for label, f in zip(p.hyp, p.facts, strict=True)
        }

    def affinity(self, goal):
        """How much of a pending goal is anchored in a public formula?"""
        if isinstance(goal, int):
            return 0.0
        if goal in self.parts:
            return 1.0
        used = frozenset(symbols(goal, {})) & self.p.public.keys()
        if not used:
            return 0.0
        return max(
            (
                2 * len(used & facts) / (len(used) + len(facts))
                for facts in self.evidence.values()
            ),
            default=0.0,
        )

    def estimate(self, child, label, n, pending, values, cost):
        mode = self.config.kind
        h = sum(v[0] for v in values)
        if mode == "lookahead":
            return cost + (0.11 if not n else 0.38), h
        if mode == "focus":
            return cost + (0.04 if not n else 0.16), h + 0.26 * sum(
                isinstance(a, int) for a in pending
            )
        # A confirmed leaf is cheap. Compare the worst obligation as well as
        # the sum, so a two-premise rule can compete with a unary rule.
        fresh = label.startswith("@") and label not in child.path[:-1]
        g = cost + (0.02 if not n else 0.13)
        if mode == "support":
            g -= 0.27 * fresh
            h = sum(
                0.03 if v[1] < 3 else v[0] * (1 - 0.48 * self.affinity(t))
                for t, v in zip(pending, values, strict=True)
            )
            h += 0.35 * sum(isinstance(t, int) for t in pending)
        elif mode == "hardest":
            g -= 0.15 * fresh
            weights = [
                v[0] if v[1] < 3 else v[0] * (1 - 0.37 * self.affinity(t))
                for t, v in zip(pending, values, strict=True)
            ]
            h = 0.72 * max(weights) + 0.28 * sum(weights)
        elif mode == "order":
            # The original generator often lists the hypotheses in traversal
            # order. Test this explicit shortcut against shuffled input too.
            used = [s for s in child.path if s.startswith("@")]
            g -= 0.46 * fresh
            if fresh and label == f"@{len(used) - 1}":
                g -= 0.20
            k = next((int(s[1:]) for s in self.p.hyp if s not in used), None)
            if k is not None and self.p.facts[k] in pending:
                h -= 0.18
            h += 0.26 * sum(isinstance(t, int) for t in pending)
        else:
            raise ValueError("unknown baseline")
        return g, h

    def probe(self, state, goal, label):
        self.spend(False)
        temp = replace(state, goals=(goal,))
        child = self.p.apply(temp, label)
        if child is None:
            return False
        self.spend()
        return True

    def quality(self, state, expr):
        # A low second number gives the obligation precedence over less
        # constrained siblings. Ground closures can be committed immediately.
        if expr in self.p.fact_set:
            return 0.06, 0
        if isinstance(expr, int):
            return 1.3, 12
        terms = list(symbols(expr, {}))
        open_slots = sum(isinstance(v, int) for v in terms)
        if open_slots:
            for label, f in zip(self.p.hyp, self.p.facts):
                if head(expr) != head(f) and not isinstance(head(expr), int):
                    continue
                if self.probe(state, expr, label):
                    return 0.2, 2
        if expr in self.tails:
            return 0.51, 3
        if not open_slots or not isinstance(head(expr), int):
            if open_slots or expr not in self.closed:
                match = None
                for label in self.buckets.matches(expr, closed=True):
                    if self.probe(state, expr, label):
                        match = label
                        break
                if not open_slots:
                    self.closed[expr] = match
            else:
                match = self.closed[expr]
            if match:
                return (0.14, 1) if not open_slots else (0.38, 4)
        if expr in self.parts:
            return 0.85, 5
        if open_slots:
            return 1.25 + 0.025 * len(terms) + 0.05 * open_slots, 7 + open_slots / (
                len(terms) + 1
            )
        return 1.0 + 0.02 * len(terms), 6

    def moves(self, state, goal):
        if goal in self.p.fact_set:
            return [self.p.hyp[self.p.facts.index(goal)]]
        if goal in self.closed and self.closed[goal]:
            return [self.closed[goal]]
        return (*self.p.hyp, *self.buckets.matches(goal))

    def finish(self, state, visited):
        # Sorting child addresses restores the fixed preorder expected by the
        # certificate writer. No reordering of the theorem's hypotheses occurs.
        order = tuple(t for _, t in sorted(zip(visited, state.path, strict=True)))
        original = self.p.root
        for t in order:
            self.spend(False)
            original = self.p.apply(original, t)
            if original is None:
                raise ValueError("inconsistent sibling order")
            self.spend()
        if self.p.materialize(original, self.spend):
            self.solution = original
            return True
        return False

    def expand(self):
        _, _, cost, state, slots, done = heappop(self.queue)
        self.expanded += 1
        goal = resolve(state.goals[0], state.env)
        current = slots[0]
        visited = done + (current,)
        try:
            for label in self.moves(state, goal):
                self.spend(False)
                child = self.p.apply(state, label)
                if child is None:
                    continue
                self.spend()
                if not child.goals:
                    if self.finish(child, visited):
                        return
                    continue
                used = (
                    len(child.path)
                    if self.config.kind in ("focus", "lookahead")
                    else self.expanded
                )
                if used + len(child.goals) > self.cap[0]:
                    continue
                n = len(child.goals) - len(state.goals) + 1
                pending = tuple(resolve(g, child.env) for g in child.goals)
                if resolve(goal, child.env) in pending[:n]:
                    continue
                identifiers = tuple(current + (j,) for j in range(n)) + slots[1:]
                # Ground, constraint-free alternative derivations with the same
                # remaining tasks need only be expanded once.
                if not child.constraints and not any(
                    isinstance(z, int) for g in pending for z in symbols(g, {})
                ):
                    if pending in self.seen:
                        continue
                    self.seen.add(pending)
                values = [self.quality(child, g) for g in pending]
                j = min(range(len(values)), key=lambda k: values[k][1])
                if j:
                    indices = [j, *range(j), *range(j + 1, len(values))]
                    child = replace(child, goals=tuple(child.goals[k] for k in indices))
                    identifiers = tuple(identifiers[k] for k in indices)
                g, h = self.estimate(child, label, n, pending, values, cost)
                self.counter += 1
                heappush(
                    self.queue, (g + h, self.counter, g, child, identifiers, visited)
                )
        except Limit:
            self.limited = True

    def result(self):
        while self.live:
            self.expand()
        return super().result()


@lru_cache(maxsize=2)
def prepare(folder):
    _, parser, index = setup(folder, "expanded")
    lib = Library(index)
    return parser, lib, Buckets(lib)


def solve(job):
    root, items, caps = job
    rows = []
    for q in items:
        parser, lib, buckets = prepare(root / "warm" / q["family"])
        p = Problem(lib, public_state(q["observation"], parser, q["id"]))
        results = {}
        for name, cap in caps.items():
            start = perf_counter()
            output = Lookahead(p, buckets, cap, name).result()
            output["us"] = round((perf_counter() - start) * 1e6)
            results[name] = output
        rows.append({"id": q["id"], "results": results})
    return rows


def run(a):
    root = a.root
    rows = questions(root, a.split)
    caps = {k: a.cap for k in a.methods}
    out = root / "runs" / a.name
    if (out / "plan.json").exists():
        raise ValueError("do not overwrite a sealed prediction")
    out.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    jobs = [(root, rows[i : i + 12], caps) for i in range(0, len(rows), 12)]
    results = []
    with ProcessPoolExecutor(a.workers) as pool:
        for i, part in enumerate(pool.map(solve, jobs)):
            results.extend(part)
            if not i % 12 or len(results) == len(rows):
                print(
                    len(results),
                    {k: sum(r["results"][k]["won"] for r in results) for k in caps},
                    round(perf_counter() - started, 2),
                    flush=True,
                )
    elapsed = perf_counter() - started
    write(out / "predictions.jsonl", results)
    save(
        out / "plan.json",
        {
            "split": a.split,
            "caps": caps,
            "workers": a.workers,
            "seconds": elapsed,
            "public": checksum(root / "data" / (a.split + ".public.jsonl")),
            "predictions": checksum(out / "predictions.jsonl"),
        },
    )


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("root", type=Path)
    arg.add_argument("split")
    arg.add_argument("name")
    arg.add_argument("--workers", type=int, default=5)
    arg.add_argument("--cap", type=int, nargs=2, default=PLAN["primary_budget"])
    arg.add_argument(
        "--methods",
        nargs="+",
        choices=["lookahead", "focus", "support", "hardest", "order"],
        default=["lookahead", "focus"],
    )
    run(arg.parse_args())
