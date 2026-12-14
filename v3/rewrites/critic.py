"""Choose monomial layouts by predicted remaining moves, without making moves.

Each function of the observation returns one product of two identical sums.
Only the final selection is sent to the charged proof search. The count of
extra neural evaluations is reported separately.
"""

from collections import defaultdict
from itertools import permutations, product
from math import expm1

from .algebra import combine, expanded, witness
from .normalize import flatten
from .projection import candidates, fragments
from .terms import Question
from .witnesses import estimate, render


def different(target, source):
    a, b = fragments(target)
    x, y = fragments(source)
    return len(target) - 1 - sum((a & x).values()) - sum((b & y).values())


def pool(m, terms, width):
    seq = dict.fromkeys(candidates(m, terms))
    return sorted(seq, key=lambda t: sum(different(t, other) for other in terms))[
        :width
    ]


def score_keys(batch, width):
    observations = []
    # Group source products by commutative monomial. Duplicate copies remain
    # separate for averaging, even if their surface trees happen to agree.
    pairs = {}
    for q in batch:
        ms = witness(q)
        if not 1 <= len(ms) <= 3:
            raise ValueError("small sums required")
        terms = flatten(q.start, "+")
        blocks = defaultdict(list)
        for t in terms:
            blocks[expanded(t)].append(t)
        boxes = [pool(m, terms, width) for m in ms]
        entries = list(product(*boxes))
        table = {}
        for group in entries:
            for a, b in product(group, repeat=2):
                u = "*" + a + b
                if u not in table:
                    table[u] = blocks[expanded(u)]
                    if not table[u]:
                        raise ValueError("missing monomial")
                    for t in table[u]:
                        pairs[t, u] = None
                        pairs[u, t] = None
        observations.append((q, entries, table))
    return list(pairs), observations


def value(batch, net=None, width=6):
    pairs, panels = score_keys(batch, width)
    if net is None:
        values = {(t, u): different(t, u) for t, u in pairs}
    else:
        values = {}
        for i in range(0, len(pairs), 384):
            part = pairs[i : i + 384]
            queries = [(Question("equal", t, u), t) for t, u in part]
            _, cost = net.evaluate(queries, [[]] * len(queries))
            for k, c in zip(part, cost, strict=True):
                values[k] = 0 if k[0] == k[1] else expm1(min(5, max(0, c)))
    choices = {}
    for q, entries, tables in panels:
        expected = {
            u: sum(values[t, u] + values[u, t] for t in products) / (2 * len(products))
            for u, products in tables.items()
        }
        group = min(
            entries,
            key=lambda g: sum(expected["*" + a + b] for a, b in product(g, repeat=2)),
        )
        ends = [render(q, combine("+", v)) for v in permutations(group)]
        choices[q] = min(ends, key=lambda t: estimate(q, t))
    return choices
