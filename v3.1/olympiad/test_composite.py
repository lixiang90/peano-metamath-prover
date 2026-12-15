from itertools import product
import pytest

from .book import N
from .audit import audited
from .test_proof import EVIDENCE
from .composite import (
    statement,
    VARS,
    DV,
    relation,
    candidate,
    search,
    symbolic_bounds,
    evaluate_factors,
)
from .ideal import Span, combination, prod
from .positive import delta, polynomial


def test_original_signed_statement():
    folder = EVIDENCE / "imo2001p6"
    info = audited(folder, "o31_nonprime", statement(), VARS, DV)
    assert info["count"] >= 51
    xs = tuple(map(N, VARS))
    eq = delta(relation(*xs))
    # Cross-check the pair translation even where the second factor is negative.
    for a, b, c, d in product(range(4), repeat=4):
        s = dict(zip(VARS, (a, b, c, d), strict=True))
        import math

        val = sum(k * math.prod(s[n] for n in term) for term, k in eq.items())
        assert val == a * c + b * d - (b + d + a - c) * (b + d - a + c)


def test_integer_span_and_bounds():
    xs = tuple(map(N, VARS))
    e, p = relation(*xs), candidate(*xs)
    rows = delta(e), polynomial(p)
    with pytest.raises(ValueError, match="budget"):
        search(VARS, e, p, limit=30)
    (parts, weights, enhanced), info = search(VARS, e, p)
    assert info["tested"] == 1141 and info["identities"] == 4
    assert combination(rows, weights) == prod(parts)
    subs = dict(symbolic_bounds(VARS, rows[0]))
    assert not evaluate_factors(parts, subs[None], rows[1])
    assert enhanced == 0 and evaluate_factors(parts, subs[0], rows[1])


def test_rejects_fractional_multipliers():
    gen = [{("x",): 2}]
    mat = Span(gen, 2)
    assert mat.solve({("x", "x"): 1}) is None
    assert mat.solve({("x", "x"): 6}) == [{("x",): 3}]
    assert mat.solve({("x", "y"): 1}) is None
