"""An extra syntax-only screen for disguises caused by a reducible context.

Learn nothing here. Extract proper-subterm contractions from unconditional
active rules in the common INITIAL snapshot. Ignore sorts and never export a
normalization, implication, or new proof based on this approximation.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from .chronicle import agenda_for
from .core import Arena, Claim, rename, size
from .familiarity import Archive, fitted
from .records import checksum, guard, read, write
from .surface import fit, subtrees


def symmetric_heads(lib):
    """Require an explicit one-premise reversal on two independent variables."""
    eligible = set()
    for n in lib.labels:
        q = lib.rules_as_claims[n]
        if q.distinct or len(q.facts) != 1 or not isinstance(q.goal, tuple) or len(q.goal) != 3:
            continue
        h, a, b = q.goal
        fields = dict(q.types)
        if (
            a != b
            and a in fields
            and b in fields
            and fields[a] == fields[b]
            and h not in fields
            and q.facts[0] == (h, b, a)
        ):
            eligible.add(h)
    return eligible


def rules(agenda):
    lib = agenda.tools.lib
    relations = symmetric_heads(lib) & agenda.relations.keys()
    results = {}
    for n in sorted({t[0] for group in agenda.anchor.values() for t in group}):
        q = lib.rules_as_claims[n].canonical()[0]
        if q.facts or q.distinct or not isinstance(q.goal, tuple) or len(q.goal) != 3:
            continue
        h, a, b = q.goal
        if h not in relations:
            continue
        for x, y in ((a, b), (b, a)):
            if isinstance(x, tuple) and x != y and y in set(subtrees(x)):
                results.setdefault((h, x, y, q.types), n)
    return [(n, h, x, y, dict(v)) for (h, x, y, v), n in results.items()]


class Compress:
    def __init__(self, rules):
        self.patterns = defaultdict(list)
        for n, h, x, y, fields in rules:
            if not isinstance(x, tuple) or x == y or y not in set(subtrees(x)):
                raise ValueError("need a strict subtree")
            self.patterns[h, x[0]].append((x, y, fields, n))
        for entries in self.patterns.values():
            entries.sort(key=lambda z: (-size(z[0]), z[3]))

    def reduce(self, h, t):
        if not isinstance(t, tuple):
            return t
        op, *args = t
        node = (op, *(self.reduce(h, x) for x in args))
        for src, dst, fields, _ in self.patterns.get((h, op), []):
            env = {}
            if fit(src, node, fields, env):
                result = rename(dst, env)
                if size(result) >= size(node):
                    raise ValueError("invalid contraction")
                return result
        return node

    def __call__(self, q):
        t = q.goal
        if q.facts or not isinstance(t, tuple) or len(t) != 3:
            return q
        h, a, b = t
        return Claim((h, self.reduce(h, a), self.reduce(h, b)), (), q.types).canonical()[0]


def run(a):
    guard(a.root, a.base, a.initial, a.source, a.dest.parent)
    acts = rules(agenda_for(Arena(a.base, a.initial)))
    shrink = Compress(acts)
    catalog = Archive(shrink(q) for q in fitted(a.root))
    raw = read(a.source)
    output = {}
    for study, history in raw["studies"].items():
        output[study] = {}
        for arm, group in history["arms"].items():
            totals = defaultdict(Counter)
            examples = []
            for item in group["unseen"]:
                if item["classification"] != "new":
                    continue
                q = shrink(Claim.read(item["statement"]))
                tag, match = catalog.classify(q)
                if isinstance(q.goal, tuple) and len(q.goal) == 3 and q.goal[1] == q.goal[2]:
                    tag = "identical_sides"
                if tag in {"seen", "sort_only"}:
                    tag = "old"
                needed = item["needed"]
                totals[tag].update(
                    admitted=1,
                    mature=int(needed is not None),
                    positive=int(bool(needed)),
                    lost=needed or 0,
                )
                examples.append(
                    dict(
                        **item,
                        contracted=q.public(),
                        result=tag,
                        related=catalog.forms[match].public() if match else None,
                    )
                )
            output[study][arm] = dict(summary=totals, details=examples)
            print(
                study,
                arm,
                {tag: (x["admitted"], x["mature"], x["positive"]) for tag, x in totals.items()},
            )
    write(
        a.dest,
        dict(source=checksum(a.source), origin=checksum(a.initial), rules=acts, results=output),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "root", "source", "dest"):
        p.add_argument(k, type=Path)
    run(p.parse_args())
