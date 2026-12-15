import json
from itertools import product
import pytest
from . import minimum, pairs
from .audit import audited
from .classify import search, Region, close
from .test_proof import EVIDENCE


def test_positive_minimum_and_witness():
    r = minimum.search(15, 16)
    assert r["moduli"] == [13, 37] and r["answer"] == 231361
    a, b, u, v = r["witness"]
    assert min(a, b, u, v) > 0
    assert u * u == 15 * a + 16 * b and v * v + 15 * b == 16 * a
    assert min(u * u, v * v) == r["answer"]
    folder = EVIDENCE / "imo1996p4"
    assert json.loads((folder / "generated.json").read_text())["result"] == r
    h = audited(
        folder,
        "o31_minimum",
        minimum.statement(15, 16, r["root"]),
        minimum.VARS,
        minimum.DV,
    )
    assert h["count"] == 64
    # No reliance on the public values when finding a different minimum.
    assert minimum.search(1, 2)["answer"] == 25
    with pytest.raises(ValueError, match="no witness"):
        minimum.search(15, 16, max_mod=12)


def test_classification_and_all_unbounded_tails():
    rows, trees, info = search()
    result = [(m, n) for m, n, k in info["solutions"]]
    assert result == [
        (1, 2),
        (1, 3),
        (2, 1),
        (2, 2),
        (2, 5),
        (3, 1),
        (3, 5),
        (5, 2),
        (5, 3),
    ]
    for m, n, k in info["solutions"]:
        assert k * (m * n - 1) == n**3 + 1 and m * n > 1

    def check(tree, cell):
        assert tree.cell == cell
        if tree.op == "cut":
            i, u, v = tree.args
            a, b = cell.split(i)
            check(u, a)
            check(v, b)
        else:
            t = close(cell, rows, info["kmax"])
            assert tree.record() == t.record()
            assert tree.op == "reject" or all(cell.fixed)

    for reverse, t in zip((False, True), trees, strict=True):
        check(t, Region(reverse))
    claim = pairs.statement(3, 1, result)
    assert (
        audited(EVIDENCE / "imo1994p4", "o31_pairs", claim, pairs.VARS, pairs.DV)[
            "count"
        ]
        == 54
    )
    with pytest.raises(ValueError, match="unresolved"):
        search(cap=1)


def test_other_divisibility_problems():
    for e, c in ((1, 1), (1, 2), (2, 1), (2, 2)):
        _, _, info = search(e, c)
        actual = [(m, n) for m, n, k in info["solutions"]]
        small = [
            (m, n)
            for m, n in product(range(1, 26), repeat=2)
            if m * n > 1 and (n**e + c) % (m * n - 1) == 0
        ]
        assert small == actual
