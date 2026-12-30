"""Infer typed constructors and parse the logical interfaces of a Metamath file.

The constructor of a term is the index of a syntax assertion, not the
first token in its printed representation. Typed slots can therefore occur
before, after, and between arbitrary punctuation. Chart items are finite
even with left recursion and empty rules. We retain one parse per span and
sort. A proof must also pass the unstructured Metamath kernel.
"""

import argparse
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

from .ingest import base_db
from .ledger import guard, stop, write
from .terms import Clause, kind


@dataclass(frozen=True, slots=True)
class Constructor:
    label: str | None
    sort: int
    rhs: tuple
    order: tuple

    @property
    def inputs(self):
        return tuple(x for x in self.rhs if isinstance(x, int))


@dataclass(frozen=True, slots=True)
class Blueprint:
    label: str
    statement: Clause
    # Nonnegative entries denote floating slots in local variable order.
    # Negative entries denote essential premises, -1 for the first.
    layout: tuple


class Grammar:
    def __init__(self, db, judgment):
        self.judgment = judgment
        self.sorts = []
        self.forms = []
        self.by_first = defaultdict(list)
        self.empty = []
        self.skeletons = {}
        self.counts = Counter()
        self.skipped = []
        for a in db.assertions.values():
            for v in a.variable_types.values():
                self.sort(v)
        for a in db.assertions.values():
            if a.expression[0] == judgment:
                continue
            types = a.variable_types
            xs = [v for v in a.expression[1:] if v in types]
            if a.essential or a.disjoints or len(xs) != len(set(xs)):
                self.skipped.append(a.label)
                continue
            rhs = tuple(self.sort(types[x]) if x in types else x for x in a.expression[1:])
            f = Constructor(a.label, self.sort(a.expression[0]), rhs, tuple(xs.index(v) for v in types))
            idx = len(self.forms)
            self.forms.append(f)
            if rhs:
                self.by_first[rhs[0]].append(idx)
            else:
                self.empty.append(idx)
        self.n_syntax = len(self.forms)
        self.blueprints = []
        for a in db.assertions.values():
            if a.expression[0] != judgment:
                continue
            if any(h.expression[0] != judgment for h in a.essential):
                self.skipped.append(a.label)
                continue
            stop()
            variables = a.variable_types
            ids = {v: i for i, v in enumerate(variables)}
            sorts = tuple(self.sort(v) for v in variables.values())
            xs = [a.expression, *[h.expression for h in a.essential]]
            ints = tuple(self.parse(x[1:], ids, sorts) for x in xs)
            for expr, t in zip(xs, ints):
                if self.printed(t, tuple(variables)) != expr[1:]:
                    raise ValueError(f"parse did not preserve {a.label}")
            dv = tuple(sorted(tuple(sorted((ids[x], ids[y]))) for x, y in a.disjoints))
            q = Clause(ints[0], ints[1:], sorts, dv)
            layout = []
            next_index = -1
            for h in a.hypotheses:
                if h.kind == "$f":
                    layout.append(ids[h.expression[1]])
                else:
                    layout.append(next_index)
                    next_index -= 1
            self.blueprints.append(Blueprint(a.label, q, tuple(layout)))
        self.outputs = tuple(f.sort for f in self.forms)
        for r in self.blueprints:
            self.validate(r.statement)

    def sort(self, v):
        if v not in self.sorts:
            self.sorts.append(v)
        return self.sorts.index(v)

    def parse(self, seq, ids, types):
        n = len(seq)
        cells = [defaultdict(dict) for _ in range(n + 1)]
        waits = [defaultdict(list) for _ in range(n + 1)]
        pending = deque()
        seen = set()

        def partial(k, start, dot, end, kids):
            r = self.forms[k].rhs
            while dot < len(r) and isinstance(r[dot], str):
                if end >= n or seq[end] != r[dot]:
                    return
                dot += 1
                end += 1
            sig = k, start, dot, end
            if sig in seen:
                return
            seen.add(sig)
            if dot == len(r):
                pending.append((start, end, self.forms[k].sort, (k, *kids)))
                return
            waits[end][r[dot]].append((k, start, dot + 1, kids))
            for pos, node in cells[end].get(r[dot], {}).items():
                partial(k, start, dot + 1, pos, (*kids, node))

        for i, x in enumerate(seq):
            if x in ids:
                v = ids[x]
                pending.append((i, i + 1, types[v], v))
            else:
                for k in self.by_first.get(x, ()):
                    partial(k, i, 1, i + 1, ())
        for k in self.empty:
            for i in range(n + 1):
                partial(k, i, 0, i, ())

        while pending:
            i, j, s, t = pending.popleft()
            if j in cells[i][s]:
                continue
            cells[i][s][j] = t
            for k in self.by_first.get(s, ()):
                partial(k, i, 1, j, (t,))
            for k, start, dot, kids in tuple(waits[i].get(s, ())):
                partial(k, start, dot, j, (*kids, t))
        for s, spans in cells[0].items():
            if n in spans:
                self.counts["whole"] += 1
                return spans[n]
        # Some databases use a raw judgement like A : B with no production
        # for the complete string. Factor into typed spans and literal gaps.
        # Synthetic frames are permitted only at judgment roots, never as
        # floating substitutions. Each reuse must print the exact same gaps.
        best = [None] * (n + 1)
        best[n] = ((0, 0), (), ())
        for i in reversed(range(n)):
            options = []
            if seq[i] not in ids:
                (gap, num), rhs, kids = best[i + 1]
                options.append(((gap + 1, num + 1), (seq[i], *rhs), kids))
            for s, ends in cells[i].items():
                for j, t in ends.items():
                    if i == j:
                        continue
                    (gap, num), rhs, kids = best[j]
                    options.append(((gap, num + 1), (s, *rhs), (t, *kids)))
            best[i] = min(options, key=lambda x: x[0])
        _, frame, kids = best[0]
        if frame not in self.skeletons:
            self.skeletons[frame] = len(self.forms)
            self.forms.append(Constructor(None, self.sort(None), frame, ()))
        self.counts["segmented"] += 1
        return (self.skeletons[frame], *kids)

    def printed(self, t, names):
        if isinstance(t, int):
            return (names[t],)
        f = self.forms[t[0]]
        values = iter(t[1:])
        output = []
        for x in f.rhs:
            if isinstance(x, int):
                output.extend(self.printed(next(values), names))
            else:
                output.append(x)
        return tuple(output)

    def validate(self, q):
        used = set()

        def visit(t, top=False):
            if isinstance(t, int):
                if t < 0 or t >= len(q.sorts):
                    raise ValueError("unknown variable")
                used.add(t)
                return q.sorts[t]
            if not t or not 0 <= t[0] < len(self.forms):
                raise ValueError("unknown constructor")
            f = self.forms[t[0]]
            if f.label is None and not top:
                raise ValueError("raw judgement in substitution")
            if tuple(visit(x) for x in t[1:]) != f.inputs:
                raise ValueError("wrong sort or arity")
            return f.sort

        for t in q.expressions:
            visit(t, True)
        if used != set(range(len(q.sorts))) or any(not 0 <= a < b < len(used) for a, b in q.dv):
            raise ValueError("dangling variable or disjointness")
        if any(not 0 <= x < len(self.sorts) or self.sorts[x] is None for x in q.sorts):
            raise ValueError("invalid floating type")

    def supported(self, q):
        return kind(q.goal, q.sorts, self.outputs)

    def show(self, q):
        names = [f"v{i}" for i in range(len(q.sorts))]
        texts = [" ".join(self.printed(t, names)) for t in q.expressions]
        return ", ".join(texts[1:]) + " " + self.judgment + " " + texts[0]

    @classmethod
    def load(cls, folder):
        db, info = base_db(Path(folder))
        g = cls(db, info["judgment"])
        g.info = info
        g.labels = db.labels
        g.constants = db.constants
        g.symbols = db.constants | db.variables
        return g


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bases", type=Path)
    p.add_argument("names", nargs="+")
    a = p.parse_args()
    guard(a.bases)
    for name in a.names:
        start = perf_counter()
        g = Grammar.load(a.bases / name)
        report = dict(
            origin=g.info["sha"],
            syntactic=g.n_syntax,
            logic=len(g.blueprints),
            skipped=g.skipped,
            parsed=g.counts,
            frames=len(g.skeletons),
        )
        print(name, round(perf_counter() - start, 3), report)
        write(a.bases / name / "interface.json", report)
