"""Cross-check vectorized generators, discrete tactics and the archived IMO problem."""

import numpy as np
import pytest

from .audit import audited
from .test_proof import EVIDENCE
from .nonsquare import statement, VARS, DV
from .residues import (
    MODS,
    random_systems,
    labels,
    certificate,
    solve,
    square_obstruction,
    group_id,
    evaluate_poly,
)
from .modproof import quotient, prove_obstruction


def test_exact_modulus_and_counterexamples():
    a = square_obstruction((2, 5, 13))
    assert solve(a)["modulus"] == 16
    for m in range(2, 16):
        assert certificate(a, m) is None
    assert labels(a[None]).sum() == 2
    assert certificate(a, 32) is not None
    with pytest.raises(ValueError, match="not a valid"):
        prove_obstruction(None, a, 8)
    assert solve(square_obstruction((2,)))["modulus"] is None
    assert solve(square_obstruction((3,)))["modulus"] == 3


def test_vectorized_check_matches_residue_sets():
    rng = np.random.default_rng(311590)
    for fam in ("mixed", "sparse", "shifted"):
        x = random_systems(rng, 24, 3, fam)
        y = labels(x)
        assert np.array_equal(group_id(x), group_id(x[:, ::-1]))
        assert np.array_equal(y, labels(x[:, ::-1]))
        for m, j in zip(MODS, y.T):
            assert np.array_equal(j, [certificate(t, m) is not None for t in x])


def test_modular_decomposition():
    for p in ([12, 2, 0, 3, 3], [0, 1, 2], [13, 0, 1]):
        for m in (2, 3, 4, 5, 8, 9, 16, 32):
            for r in range(m):
                a, s = quotient(p, m, r)
                assert s == evaluate_poly(p, r, m)
                for x in (0, 2, 7):
                    assert (
                        sum(c * (m * x + r) ** i for i, c in enumerate(p))
                        == m * sum(c * x**i for i, c in enumerate(a)) + s
                    )


def test_full_quantified_statement():
    root = EVIDENCE / "imo1986p1"
    label = "o31_nonsquare_result"
    v = audited(root, label, statement((2, 5, 13)), VARS, DV)
    assert v["count"] == 51
    with pytest.raises(ValueError, match="different public"):
        audited(root, label, statement((2, 5, 13)), VARS, [])
    with pytest.raises(ValueError, match="wrong final"):
        audited(root, label, statement((2, 5, 11)), VARS, DV)
