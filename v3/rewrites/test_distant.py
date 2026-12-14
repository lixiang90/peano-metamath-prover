"""Bounded constructive paths and held-out, non-expandable tasks."""

from collections import Counter
from copy import deepcopy
from random import Random

import pytest

from v3.rewrites.algebra import expanded
from v3.rewrites.audit import compile_rows
from v3.rewrites.cut import ORDERS, solve
from v3.rewrites.distant import PANELS, sample
from v3.rewrites.examples import exercises
from v3.rewrites.generate import partition, public, question
from v3.rewrites.pack import trajectory
from v3.rewrites.terms import KINDS, Question, group


@pytest.mark.parametrize("panel", PANELS)
@pytest.mark.parametrize("kind", KINDS)
def test_hidden_walk_is_closed(panel, kind):
    row = sample(Random(1003), kind, panel, "dev", Counter())
    q = question(row)
    t = q.replay(row["path"])
    assert len(row["path"]) >= 24
    assert sum(map(len, expanded(t))) > 48
    assert group(q.start) == row["group"] == group(t)
    assert partition(row["group"]) == "dev"
    assert set(public(q)) == {"id", "kind", "target", "start"}
    for strategy in ORDERS:
        r = solve(q, 64, 95, strategy)
        assert r["expanded"] <= 64
        if r["path"] is not None:
            assert len(r["path"]) <= r["expanded"]
            q.replay(r["path"])


def test_large_identities_do_not_require_complete_expansion():
    qs = exercises()
    for label, method in [
        ("binomial_fourth", "peel"),
        ("germain", "peel"),
        ("sixth_difference", "factor"),
        ("hidden_fourth", "factor"),
    ]:
        q = qs[label]
        path = solve(q, 256, 95, method)["path"]
        q.replay(path)
        assert 2 * sum(map(len, expanded(q.start))) - 1 > 95
        short = solve(q, len(path) - 1, 95, method)
        assert short["path"] is None and short["expanded"] <= len(path) - 1


def test_dynamic_targets_and_both_directions():
    q = Question("equal", "*a+bc", "+*ba*ac")
    path = [6, 11]
    points = list(trajectory(q, path, True))
    assert [(v.target, t, a, rev) for v, t, a, rev in points] == [
        ("+*ba*ac", "*a+bc", 6, False),
        ("+*ab*ac", "+*ba*ac", 11, True),
    ]
    assert list(trajectory(q, path, False)) == [
        (q, q.start, 6, False),
        (q, "+*ab*ac", 11, False),
    ]


def test_symbolic_policy_uses_the_same_local_coordinates():
    from v3.rewrites.hand import SHARED, search

    q = Question("equal", "+d*a+bc", "+d+*ba*ac")
    for method in SHARED:
        answer = search(q, method, 8, 95)
        assert 0 < len(answer["path"]) <= answer["expanded"] <= 8
        q.replay(answer["path"])
        assert search(q, method, 1, 95)["path"] is None


def test_compile_unique_within_a_question():
    q = Question("divides", "+*ab*ac", "a")
    data = [public(q)]
    answers = [
        dict(
            id=q.key(), results={k: dict(path=[7], expanded=1) for k in ("one", "two")}
        )
    ]
    spec = dict(methods=["one", "two"], budget=1, limit=95)
    first = list(compile_rows(data, deepcopy(answers), spec, 1))
    second = list(compile_rows(data, deepcopy(answers), spec, 2))
    assert first == second
    [(row, certs)] = first
    assert len(certs) == 1
    assert row["results"]["one"]["proof"] == row["results"]["two"]["proof"]
    answers[0]["results"]["two"]["expanded"] = 0
    with pytest.raises(ValueError, match="invalid cost"):
        list(compile_rows(data, answers, spec, 1))
