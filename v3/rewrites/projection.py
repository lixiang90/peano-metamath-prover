"""Use repeated fragments of visible products to choose square-root syntax.

No proof attempts or rewrite neighbors are needed to choose the proposal.
Project the visible factor trees onto the multiset of letters of each root
monomial. Select a layout that resembles the source products in aggregate.
"""

from collections import Counter
from functools import lru_cache
from itertools import permutations

from .algebra import combine, expanded, witness
from .normalize import flatten
from .terms import ends, parts
from .witnesses import estimate, render


def prune(tree, keep):
    """Restrict a binary product tree to retained leaf occurrences."""

    def go(t, i):
        if t[0] != "*":
            return t if i in keep else ""
        a, b = parts(t)
        x = go(a, i + 1)
        y = go(b, i + 1 + len(a))
        return "*" + x + y if x and y else x or y

    return go(tree, 0)


def candidates(word, terms):
    wanted = Counter(word)
    yield combine("*", word)
    for t in terms:
        if not wanted <= Counter(t):
            continue
        leaves = [i for i, c in enumerate(t) if c != "*"]
        for cut in range(len(leaves)):
            missing = wanted.copy()
            keep = set()
            for i in leaves[cut:] + leaves[:cut]:
                if missing[t[i]]:
                    missing[t[i]] -= 1
                    keep.add(i)
            s = prune(t, keep)
            if expanded(s) != (word,):
                raise ValueError("multiplicities changed")
            yield s
            yield combine("*", s.replace("*", ""))


@lru_cache(maxsize=32768)
def fragments(t):
    sub = [t[i:j] for i, j in enumerate(ends(t)) if j - i > 1]
    return Counter(sub), Counter(map(expanded, sub))


def reconstruct(word, terms):
    def rate(t):
        lit, poly = fragments(t)
        score = 0
        for m in terms:
            a, b = fragments(m)
            score += sum((lit & a).values()) + 1.6 * sum((poly & b).values())
        return score

    pool = dict.fromkeys(candidates(word, terms))
    return max(pool, key=rate)


@lru_cache(maxsize=2048)
def borrow(q):
    poly = witness(q)
    if not 1 <= len(poly) <= 3:
        raise ValueError("only small sums supported")
    terms = flatten(q.start, "+")
    roots = [reconstruct(m, terms) for m in poly]
    options = [render(q, combine("+", order)) for order in permutations(roots)]
    return min(options, key=lambda w: estimate(q, w))
