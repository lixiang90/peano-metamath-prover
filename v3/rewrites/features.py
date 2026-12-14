"""One token per public symbol. Legal actions use a two-byte bitmap per node."""

from collections import Counter

from .terms import KINDS, SYMBOLS, ends

TOKENS = {"*": 6, "+": 7, **{c: 8 + i for i, c in enumerate(SYMBOLS)}}
FEATURES = 8
COLUMNS = (24, 5, 96, 49, 32, 8)
LIMIT = 95


def legal_mask(t, stop, i, limit):
    op = t[i]
    if op not in "+*":
        return 0
    j, k = stop[i + 1], stop[i]
    out = 0
    if t[i + 1 : j] != t[j:k]:
        out |= 1 << (op == "*")
    if t[i + 1] == op:
        out |= 1 << (2 if op == "+" else 4)
    if t[j] == op:
        out |= 1 << (3 if op == "+" else 5)
    if op == "*":
        if t[j] == "+" and len(t) + j - i <= limit:
            out |= 1 << 6
        if t[i + 1] == "+" and len(t) + k - j + 1 <= limit:
            out |= 1 << 8
    elif t[i + 1] == t[j] == "*":
        p, q = stop[i + 2], stop[j + 1]
        if t[i + 2 : p] == t[j + 1 : q]:
            out |= 1 << 7
        if t[p:j] == t[q:k]:
            out |= 1 << 9
    return out


def encode(q, term, limit=LIMIT):
    """Symbol, region, subtree size, depth, address suffix and visible repetitions.

    Never use the reference witness, polynomial group, problem number, source seed,
    path length or the generator's internal tree as inference features.
    """
    if len(term) > LIMIT or len(q.target) > LIMIT:
        raise ValueError("formula exceeds the observation space")
    x = bytearray((KINDS.index(q.kind) + 1, 0, 0, 0, 0, 0, 0, 0))
    source, target = ends(term), ends(q.target) if q.target else ()
    subs = [term[i:k] for i, k in enumerate(source)]
    other = [q.target[i:k] for i, k in enumerate(target)]
    current = Counter(subs)
    known = Counter(other)
    for given, text, stop, expressions in (
        (False, term, source, subs),
        (True, q.target, target, other),
    ):
        if not text:
            continue
        if given:
            x.extend((5, 0, 0, 0, 0, 0, 0, 0))
        boundary = stop[1] if len(text) > 1 else 1
        stack = [(1, 1)]
        for i, c in enumerate(text):
            depth, addr = stack.pop()
            if c in "+*":
                stack.append((depth + 1, (addr * 2 + 1) % 32))
                stack.append((depth + 1, (addr * 2) % 32))
            region = 4 if given else 1 if not i else 2 if i < boundary else 3
            s = expressions[i]
            repetitions = min(3, current[s]) + 4 * int(bool(known[s]))
            legal = 0 if given else legal_mask(text, stop, i, limit)
            x.extend(
                (
                    TOKENS[c],
                    region,
                    stop[i] - i,
                    depth,
                    addr,
                    repetitions,
                    legal & 255,
                    legal >> 8,
                )
            )
    return x


def legal_codes(features):
    out = []
    for i in range(1, len(features) // FEATURES):
        p = i * FEATURES
        bits = features[p + 6] + 256 * features[p + 7]
        out.extend(10 * (i - 1) + j for j in range(10) if bits & (1 << j))
    return out
