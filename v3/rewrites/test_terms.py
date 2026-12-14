"""Regression tests for the rewrite language, independent of cached experiments."""

from random import Random

import pytest

from v3.rewrites.terms import (
    KINDS,
    LAWS,
    Question,
    advance,
    ends,
    group,
    inverse,
    moves,
    parts,
    polynomial,
)


def test_every_move_has_inverse_and_preserves_identity():
    rng = Random(523)
    seen = set()
    for _ in range(25):
        t = rng.choice(("*+aa*+bc+de", "+*ab*ac", "*+aa+bb", "*+bc+d*de"))
        for _ in range(18):
            options = list(moves(t, 35))
            for code, term in options:
                seen.add(code % 10)
                assert advance(term, inverse(code), 35) == t
                assert sorted(polynomial(t)) == sorted(polynomial(term))
                assert group(t) == group(term)
                assert term != t
            if not options:
                break
            t = rng.choice(options)[1]
    assert seen == set(range(len(LAWS)))


def test_holdout_renamings_and_swaps():
    assert group("+*ab*ac") == group("*+dec")
    assert group("+*aa*ab") != group("+*ab*ac")
    assert (
        Question("equal", "*+abc", "*c+ab").key()
        == Question("equal", "*a+bc", "*+bca").key()
    )
    assert not Question("divides", "*ab", "b").done("*ab")
    assert Question("divides", "*ab", "b").done("*ba")
    assert Question("even", "+*ab*ab").done("+*ab*ab")
    assert Question("square", "**ab*ab").done("**ab*ab")
    assert len(KINDS) == 4


def test_reject_invalid_terms_and_paths():
    for s in ("", "+a", "ab", "a+b", "t", "+*a"):
        with pytest.raises(ValueError):
            ends(s)
    with pytest.raises(ValueError):
        parts("a")
    with pytest.raises(ValueError):
        Question("equal", "*ab")
    q = Question("square", "*+ab+ba")
    with pytest.raises(ValueError):
        q.replay([])
    with pytest.raises(ValueError):
        q.replay([3])
    assert q.replay([10]) == "*+ba+ba"


def test_certificates_every_orientation_and_witness():
    from v3.rewrites.proof import compiler, submit

    cert = compiler()
    used = set()
    for t in (
        "*+aa*+bc+de",
        "+*ab*ac",
        "*+aa+bb",
        "*+bc+d*de",
        "+*ab*cb",
        "*a+b+cd",
        "**abc",
        "+a+b+c+de",
        "++abc",
        "*ab",
        "+ab",
        "+b+*ba*ca",
    ):
        for code, u in moves(t):
            used.add(code % 10)
            submit(cert, Question("equal", t, u), [code])
            submit(cert, Question("equal", u, t), [inverse(code)])
    assert used == set(range(10))
    submit(cert, Question("divides", "+*ab*ac", "a"), [7])
    submit(cert, Question("even", "+*ab*ba"), [11])
    submit(cert, Question("square", "*+ab+ba"), [10])
    assert not any(" $e " in p or " $a " in p for p in cert.fragments.values())
    with pytest.raises(ValueError):
        submit(cert, Question("square", "*+ab+ba"), [])
