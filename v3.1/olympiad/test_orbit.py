from itertools import product
import json

import numpy as np
import pytest
import torch

from .audit import audited
from .book import N
from .cubic import statement, VARS, DV, modulus, NUMBER
from .lattice import (
    table,
    group,
    translation,
    generate,
    KNOWN,
    NEW,
    SLOTS,
    matches,
    affine,
    times,
)
from .orbit import CUBIC, evaluate, proposal
from .orbitfit import decode
from .positive import polynomial
from .signed import action, sides
from .test_proof import EVIDENCE


def test_public_both_parts_and_network():
    dest = EVIDENCE / "imo1982p4"
    h = audited(dest, "o31_integerCubic", statement(), VARS, DV)
    assert h["count"] == 54
    result = json.loads((dest / "generated.json").read_text("utf-8"))
    q = result["search"]["orbit"]
    m, u, v = q["choice"]
    assert matches(table(CUBIC), tuple(m), u, v)
    assert result["search"]["period"] == modulus(CUBIC, NUMBER)
    assert result["search"]["period"]["modulus"] == 9
    assert proposal(CUBIC, limit=1)[0] is None
    assert proposal(CUBIC)[1]["tested"] == 7
    assert modulus(CUBIC, NUMBER)["period"] == 3
    with pytest.raises(ValueError, match="obstruction"):
        modulus(CUBIC, 1)


def test_same_integer_different_representatives():
    xs = tuple(map(N, "abcd"))
    m = (0, -1, 1, -1)
    y = action(xs, affine(m, 0, 0))
    z = action(xs, affine(times(m, m), 0, 0))

    def num(t, v):
        import math

        return sum(c * math.prod(v[k] for k in w) for w, c in polynomial(t).items())

    for parts in product(range(3), repeat=4):
        env = dict(zip("abcd", parts, strict=True))

        def to_point(g):
            a, b, c, d = [num(t, env) for t in g]
            return (a - b, c - d)

        a, b = to_point(xs)
        r = to_point(y)
        s = to_point(z)
        assert r == (-b, a - b) and s == (b - a, -a)
        assert len({(a, b), r, s}) == (1 if a == b == 0 else 3)
        for u in (xs, y, z):
            pos, negative = sides(CUBIC, u)
            assert num(pos, env) - num(negative, env) == evaluate(CUBIC, a, b)


def test_group_average_training_does_not_include_cubics():
    seen = set()
    rng = np.random.default_rng(826)
    for kind in ["base", "cubic", "train", "matrix", "shift"]:
        x, y = generate(rng, 32, kind, seen)
        for row, action_ in zip(x, y, strict=True):
            m = tuple(map(int, action_[:4]))
            u, v = map(int, action_[4:])
            assert matches(row, m, u, v)
            assert len(group(m)) in (3, 4)
            assert (m in NEW) == (kind == "matrix")
            if kind == "train":
                assert max(sum(w) for w, c in zip(SLOTS, row) if c) in (4, 6)
                assert m in KNOWN and max(abs(u), abs(v)) <= 4
            elif kind == "cubic":
                unshift = row @ translation(u, v)
                assert all(n for n, t in zip(unshift, SLOTS) if sum(t) == 3)
            elif kind == "shift":
                assert max(abs(u), abs(v)) > 4
    # Equal scores must give different candidates in stable order.
    tie = list(decode(torch.zeros(6, 17), 12))
    assert len(set(tie)) == 12
    assert tie[0] == ((0, -1, 1, 0), -8, -8) and tie[-1][2] == 3
