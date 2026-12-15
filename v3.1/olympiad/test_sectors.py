from itertools import product
from random import Random

import pytest

from .sectors import solve, substitute, start, SUB, Exhausted
from .sectordata import canonical, boxes
from .maximum import optimize


def brute(coeff, lo, hi):
    c, x, y, a, b, d = coeff
    return sorted(
        (i, j)
        for i, j in product(*(range(low, h + 1) for low, h in zip(lo, hi, strict=True)))
        if c + i * (x + a * i + b * j) + j * (y + d * j) == 0
    )


def test_degenerate_and_random_boxes():
    rng = Random(351)
    for _ in range(40):
        box = (tuple(rng.randrange(3) for _ in range(2)), (8, 9))
        f = tuple(rng.randint(-3, 3) for _ in range(6))
        for g in [f, (0,) * 6, (1, 0, 0, 0, 0, 0)]:
            for method in ["diagonal", "side", "cone", "slope"]:
                plan, pts, stats = solve(g, *box, method)
                assert pts == brute(g, *box)
                assert stats["nodes"] >= len(pts)
                assert sorted(plan.points(box[1])) == pts
    with pytest.raises(Exhausted):
        solve((0,) * 6, (0, 0), (5, 5), "cone", 1)
    with pytest.raises(ValueError):
        solve((0,) * 6, (0, 0), (5, 5), lambda _: 5)


def test_equivalent_coefficients_and_disjoint_subdivisions():
    f = (-10, 4, -3, -1, 5, 9)
    assert canonical(f) == canonical(tuple(-2 * v for v in (-10, -3, 4, 9, 5, -1)))
    root = start(f, (1, 2), (20, 20))
    for k, (i, a, b, j, d, e) in enumerate(SUB):
        row = substitute(root, k)
        for u, v in product(range(3), repeat=2):
            x = i + a * u + b * v
            y = j + d * u + e * v
            expected = start(f, (x + 1, y + 2), (20, 20))
            assert (
                row[0]
                + u * (row[1] + row[3] * u + row[4] * v)
                + v * (row[2] + row[5] * v)
                == expected[0]
            )
            for t in [6, 9]:
                assert row[t] - u * row[t + 1] - v * row[t + 2] == expected[t]
    s = set()
    boxes(Random(234), 16, s, "large_conic")
    boxes(Random(234), 16, s, "homogeneous")
    assert len(s) == 32


def test_maximum_and_exhaustion():
    args = ((0, 0, 0, -1, -1, 1), 1, (1, 1), (1981, 1981), 3)
    with pytest.raises(Exhausted):
        optimize(*args, "side", 2048, 160)
    _, info = optimize(*args, "cone", 2048, 160)
    assert info["count"] == 16
    assert info["witness"] == (987, 1597)
    assert info["maximum"] == 5034507976
    assert info["nodes"] == 130
    _, other = optimize(
        (-6, 0, 0, 0, 1, 0), 0, (0, 0), (9, 9), 2, "diagonal", 2048, 160
    )
    assert other["maximum"] == 37 and other["count"] == 4


def test_maximum_statement():
    from .audit import audited
    from .maximum import claim
    from .test_proof import EVIDENCE

    goal = claim((0, 0, 0, -1, -1, 1), 1, (1, 1), (1981, 1981), 3, 5034507976)
    proof = audited(
        EVIDENCE / "imo1981p3", "o31_maximum", goal, ("x0", "x1"), {("x0", "x1")}
    )
    assert proof["count"] >= 50
