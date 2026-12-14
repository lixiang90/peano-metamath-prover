from types import SimpleNamespace

import pytest

from v3.rewrites.algebra import expanded
from v3.rewrites.cut import solve
from v3.rewrites.hand import search
from v3.rewrites.terms import Question
from v3.rewrites.witnesses import destinations, features, flat, plan_first, proposals


def batch():
    return [
        Question("square", "++*aa*ab+*ba*bb"),
        Question("even", "++ab+ba"),
        Question("divides", "+*aa*ab", "a"),
        Question("equal", "+*aa*ab", "*a+ab"),
    ]


def test_alternative_witnesses_close_original_problem():
    dims = set()
    for q in batch():
        assert flat(q) and plan_first(q, 128) and not plan_first(q, 32)
        for end in destinations(q):
            assert q.done(end) and expanded(q.start) == expanded(end)
            dims.add(len(features(q, end)))
            r = solve(q, 128, 95, "stage", end=end)
            assert len(r["path"]) <= r["expanded"] <= 128
            q.replay(r["path"])
        for m in ("layoutStage", "similar"):
            r = search(q, m, 128, 95)
            q.replay(r["path"])
    assert len(dims) == 1
    with pytest.raises(ValueError, match="witness"):
        solve(batch()[0], 128, 95, end="*aa")


def test_before_search_one_plan_only(monkeypatch):
    pytest.importorskip("torch")
    from v3.rewrites import rank
    from v3.rewrites.planned import select

    net = rank.Ranker(32, len(proposals(batch()[0])[0][1]))
    model = SimpleNamespace()
    used = []
    execute = rank.execute

    def trace(*args):
        used.append(args)
        return execute(*args)

    monkeypatch.setattr(rank, "execute", trace)
    data = select(batch(), 128, net.eval(), model, "cpu")
    assert len(used) == len(data) == 4
    for q, r in zip(batch(), data, strict=True):
        q.replay(r["results"]["planned"]["path"])
    assert len(list(destinations(batch()[0]))) > 1
    used.clear()
    # Even a failed approach spends its only plan.
    short = rank.choose(batch(), net.eval(), 1, "cpu")
    assert len(used) == 4 and any(not r["path"] for r in short)
