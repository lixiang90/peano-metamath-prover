"""The symbolic bridge must be a real equality proof within one shared budget."""

import pytest

from v3.rewrites.bridge import attempt, propose
from v3.rewrites.examples import exercises
from v3.rewrites.terms import Question, advance


@pytest.mark.parametrize(
    "name,steps,first",
    [("trinomial_cube", 155, 150), ("sum_of_fifths", 56, 55), ("sum_of_cubes", 13, 12)],
)
def test_retain_prefix_and_suffix(name, steps, first):
    q = exercises()[name]
    atom, term = propose(q, True)
    assert atom == "+ab" and set(term) <= set(q.start + q.target)
    missing = attempt(q, "route_cut", steps - 1, None)
    assert missing["path"] is None and missing["expanded"] <= steps - 1
    r = attempt(q, "route_cut", steps, None)
    assert r["prefix"] == r["prefix_steps"] == first
    assert len(r["path"]) == r["expanded"] == steps
    assert Question("equal", q.start, term).replay(r["path"][:first]) == term
    assert Question(q.kind, term, q.target).replay(r["path"][first:]) == q.replay(
        r["path"]
    )


def test_retain_direct_and_whole_path():
    for name, q in exercises().items():
        r = attempt(q, "route_cut", 256, None)
        assert r["expanded"] <= 256 and r["path"]
        if r["bridge"] is None:
            assert r["choice"] == ("stage" if q.start[0] == "*" else "peel")
        term = q.start
        for move in r["path"]:
            term = advance(term, move)
            assert len(term) <= 95, name
        assert q.done(term)
