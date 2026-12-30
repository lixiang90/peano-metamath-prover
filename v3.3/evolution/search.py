"""Budgeted, witness-blind proof search on typed public clauses.

Rules and assumptions are the only possible actions. No evaluator, binary
relation test, constructor name, specialization or supplied binding is used.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from heapq import heappop, heappush
from math import log1p
from pathlib import Path
from time import process_time

from .grammar import Grammar
from .ledger import EXE, guard, read, stop, write
from .match import Table, bits
from .proof import Derivation, Packet
from .terms import Clause, distinct, leaves, size, subst, unify


@dataclass(frozen=True, slots=True)
class Budget:
    expansions: int = 16
    tests: int = 320
    width: int = 12
    height: int = 20
    max_pending: int = 12

    def __post_init__(self):
        if min(self.expansions, self.tests, self.width, self.height, self.max_pending) < 1:
            raise ValueError("empty budget")


@dataclass(frozen=True, slots=True)
class Answer:
    path: tuple
    expanded: int
    tested: int
    reason: str

    def public(self):
        return self.path, self.expanded, self.tested, self.reason

    @classmethod
    def read(cls, row):
        return cls(tuple(row[0]), *row[1:])


def variable_form(t, types, index):
    if isinstance(t, int):
        if t < 0:
            return t
        return (-1, index.setdefault(t, len(index)), types[t])
    return (t[0], *(variable_form(x, types, index) for x in t[1:]))


def signature(todo, types, ds):
    index = {}
    todo = tuple(variable_form(t, types, index) for _, t in todo)
    if not ds:
        return todo, ()
    relevant = []
    for x, y in ds:
        if (x < 0 or x in index) and (y < 0 or y in index):
            i, j = index.get(x, x), index.get(y, y)
            relevant.append((min(i, j), max(i, j)))
    return todo, tuple(sorted(relevant))


def ranking(todo, facts):
    # A small structural heuristic. Hidden variables represent extra
    # commitments, so prefer constrained subgoals and already visible roots.
    unresolved = 0
    words = 0
    present = 0
    for _, t in todo:
        words += size(t)
        unresolved += sum(k >= 0 for k in leaves(t))
        if isinstance(t, tuple) and t[0] in facts:
            present += 1
    return 1.25 * len(todo) + 0.12 * min(18, unresolved) + 0.32 * log1p(words) - 0.19 * present


class Solver:
    def __init__(self, g, extras=()):
        self.g = g
        self.n = len(g.blueprints)
        self.table = Table(g)
        self.shift_cache = {}
        for q in extras:
            self.table.add(q)
        self.all = (1 << len(self.table.clauses)) - 1
        self.axioms = (1 << self.n) - 1
        self.closed = sum(1 << i for i, q in enumerate(self.table.clauses) if not q.premises)
        self.by_rigid = [1 if isinstance(q.goal, tuple) else 0 for q in self.table.clauses]

    def shifted(self, idx, offset):
        item = idx, offset
        try:
            return self.shift_cache[item]
        except KeyError:
            q = self.table.clauses[idx].shifted(offset)
            if len(self.shift_cache) < 40000:
                self.shift_cache[item] = q
            return q

    def solve(self, query, budget=Budget(), mask=None, *, guide=None, touched=None):
        """mask selects extra rules only. Fixed axioms never leave the library.

        Optional guide(root, current, sorts, mask, ids) returns priorities
        aligned to available rules. Only expressions visible at that search
        node are provided. Unification, costs and proof checks are identical.
        """
        q = query.as_goal()
        allowed = self.all if mask is None else self.axioms | ((mask << self.n) & self.all)
        facts = {t: -1 - i for i, t in enumerate(q.premises)}
        if q.goal in facts:
            return Answer((facts[q.goal],), 0, 0, "assumption")
        roots = {t[0] for t in facts if isinstance(t, tuple)}
        valid = set(q.dv)
        start = (((), q.goal),)
        seq = expanded = tested = 0
        heap = [(0.0, seq, 0.0, start, (), {}, (), ())]
        seen = {signature(start, (), ())}
        outputs = self.g.outputs
        index = self.table.index
        rules = self.table.clauses
        while heap and expanded < budget.expansions and tested < budget.tests:
            _, _, debt, todo, types, env, ds, steps = heappop(heap)
            expanded += 1
            # Minimum number of remaining matching heads, then constrained
            # formulas rather than unbound variables. Order of input facts
            # and position of hypotheses in the source do not decide goals.
            pick = None
            group = 0
            slot = 0
            for j, (_, t) in enumerate(todo):
                possible = index.mask(t, types, q.sorts)
                if touched is not None:
                    touched[0] |= possible >> self.n
                candidate = possible & allowed
                priority = (candidate.bit_count(), isinstance(t, int) and t >= 0, -size(t), j)
                if pick is None or priority < pick:
                    pick, slot, group = priority, j, candidate
            address, current = todo[slot]
            remaining = todo[:slot] + todo[slot + 1 :]
            if len(address) >= budget.height:
                continue
            available = list(bits(group))
            scores = {}
            if guide is not None:
                scores = guide(query, current, types, allowed, available)
                available.sort(key=lambda k: (-scores.get(k, 0), k))
            # An exact assumption was already closed at insertion. Rigid
            # goals cannot unify with any other local assumption.
            links = range(-1, -len(q.premises) - 1, -1) if any(v >= 0 for v in leaves(current)) else ()
            candidates = []
            gap = len(types)
            for idx in (*links, *available):
                if tested >= budget.tests:
                    break
                tested += 1
                if idx < 0:
                    added = ()
                    root = q.premises[-1 - idx]
                    new_types = types
                    added_dv = ()
                else:
                    if len(remaining) + len(rules[idx].premises) > budget.max_pending:
                        continue
                    rule = self.shifted(idx, gap)
                    root = rule.goal
                    new_types = types + rule.sorts
                    added = rule.premises
                    added_dv = rule.dv
                new_env = env.copy()
                if not unify(current, root, new_env, new_types, outputs, q.sorts):
                    continue
                constraints = ds + added_dv
                if constraints:
                    checked = distinct(constraints, new_env, valid)
                    if checked is None:
                        continue
                    constraints = tuple(sorted(p for p in checked if p[1] >= 0))
                children = (*(((*address, k), u) for k, u in enumerate(added)), *remaining)
                pending = []
                path = (*steps, (address, idx))
                for p, t in children:
                    term = subst(t, new_env)
                    if term in facts:
                        path = (*path, (p, facts[term]))
                    else:
                        pending.append((p, term))
                if not pending:
                    result = tuple(v for p, v in sorted(path))
                    return Answer(result, expanded, tested, "solved")
                sig = signature(pending, new_types, constraints)
                if sig in seen:
                    continue
                h = ranking(pending, roots)
                if idx < 0:
                    h -= 0.45
                if guide is not None:
                    h -= scores.get(idx, 0)
                candidates.append((h, idx, sig, tuple(pending), new_types, new_env, constraints, path))
            if candidates:
                candidates.sort(key=lambda r: (r[0], r[1]))
                best = candidates[0][0]
                rank = 0
                for h, _, sig, children, tps, bindings, pairs, trace in candidates:
                    if sig in seen:
                        continue
                    seen.add(sig)
                    seq += 1
                    delta = 0 if not rank else 0.85 + 0.2 * rank + 0.35 * min(6, h - best)
                    effort = debt + delta + 0.11
                    heappush(
                        heap,
                        (effort + 0.26 * max(h, 0), seq, effort, children, tps, bindings, pairs, trace),
                    )
                    rank += 1
                    if rank >= budget.width:
                        break
        return Answer((), expanded, tested, "limit" if heap or tested >= budget.tests else "exhausted")


def benchmark(base, source, out, n, budget, official):
    g = Grammar.load(base)
    solver = Solver(g)
    # A benchmark may be generated from a file with witnesses. Strip those
    # before entering search. Scored research panels use separate files.
    tasks = [Clause.read(x[0]) for x in read(source / "witnesses.json.gz")[:n]]
    start = process_time()
    answers = []
    for q in tasks:
        stop()
        answers.append(solver.solve(q, budget))
    elapsed = process_time() - start
    packet = Packet(base, g)
    solved = []
    summary = Counter()
    for q, r in zip(tasks, answers):
        summary.update(n=1, won=int(bool(r.path)), expanded=r.expanded, tested=r.tested)
        summary[r.reason] += 1
        if r.path:
            packet.append(Derivation(q, r.path))
            solved.append(len(r.path))
    check = packet.certify(out / "blind.mm", official)
    print(base.name, round(elapsed, 3), dict(summary), max(solved, default=0))
    write(out / "outcomes.json.gz", [r.public() for r in answers])
    write(out / "summary.json", dict(totals=summary, checks=check, cpu=elapsed))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("bases", "source", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--n", type=int, default=200)
    p.add_argument("--budget", type=int, default=16)
    p.add_argument("--tests", type=int, default=320)
    p.add_argument("--official", action="store_true")
    a = p.parse_args()
    guard(a.bases, a.source, a.out, EXE)
    for name in a.names:
        benchmark(
            a.bases / name, a.source / name, a.out / name, a.n, Budget(a.budget, a.tests), a.official
        )
