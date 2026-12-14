"""Small arithmetic fixtures from fresh random walks, with no trained weights."""

from collections import Counter
from random import Random

import pytest

from v3.rewrites.algebra import expanded, target, witness
from v3.rewrites.features import encode, legal_codes
from v3.rewrites.generate import draw, partition, question
from v3.rewrites.hand import search
from v3.rewrites.pack import block
from v3.rewrites.terms import KINDS, Question, advance, moves


def examples():
    rng = Random(19)
    for split, panel in (("train", "train"), ("dev", "regular"), ("test", "wide")):
        for k in KINDS:
            yield draw(rng, panel, k, split, set(), set(), Counter())


def test_symbolic_recognition_and_bitmap():
    for r in examples():
        q = question(r)
        assert q.done(target(q))
        assert expanded(q.start) == expanded(target(q))
        t = q.start
        for a in r["path"]:
            features = encode(q, t)
            assert legal_codes(features) == sorted(c for c, _ in moves(t))
            t = advance(t, a)
        assert q.done(t)
    with pytest.raises(ValueError):
        witness(Question("square", "+*aa*bb"))
    with pytest.raises(ValueError):
        witness(Question("even", "+ab"))
    with pytest.raises(ValueError):
        witness(Question("divides", "+ab", "b"))
    with pytest.raises(ValueError):
        witness(Question("equal", "*ab", "+ab"))


def test_bounded_paths():
    # A valid equation need not swap identical factors, which is a masked no-op.
    q = Question("equal", "**ab*ab", "**ba*ab")
    assert search(q, "context", 2, 95)["path"] == [11]
    for q in (
        Question("square", "*+ab+ba"),
        Question("equal", "*a+bc", "+*ca*ba"),
        Question("divides", "+*ab*ca", "a"),
        Question("even", "+*ab*ba"),
    ):
        for method in ("canonical", "context", "align", "match", "fifo"):
            answer = search(q, method, 128, 95)
            assert 0 < len(answer["path"]) <= answer["expanded"] <= 128
            q.replay(answer["path"])
    for r in examples():
        for method in ("canonical", "context", "align"):
            q = question(r)
            answer = search(q, method, 48, 95)
            assert answer["expanded"] <= 48
            if answer["path"]:
                q.replay(answer["path"])


def test_training_pack(tmp_path):
    batch = [r for r in examples() if partition(r["group"]) == "train"]
    for i, improve in enumerate((False, True)):
        result = block((tmp_path, i, batch, "train", improve))
        stats = result["stats"]
        assert 0 < stats["length"] <= stats["initial_length"]
        assert (tmp_path / result["name"]).is_file()
    with pytest.raises(ValueError, match="cross-split"):
        block((tmp_path, 3, batch, "dev", False))
