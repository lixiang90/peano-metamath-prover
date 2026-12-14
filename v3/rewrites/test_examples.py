"""Check public demonstrations, lifted action positions and selection before search."""

from collections import Counter
from random import Random

import pytest

from v3.rewrites.abstraction import bridges, solve
from v3.rewrites.algebra import witness
from v3.rewrites.curriculum import sample
from v3.rewrites.examples import exercises
from v3.rewrites.generate import partition, public, question
from v3.rewrites.terms import KINDS, advance, group


def test_nontrivial_abstraction_really_lifts():
    items = exercises()
    assert len(items) == len({q.key() for q in items.values()}) == 20
    for q in items.values():
        witness(q)
        assert len(q.start) <= 95 and len(q.target) <= 95
    q = items["euclid_triple"]
    ideas = bridges(q.start, q.target)
    assert ideas and ideas[0].atom == "*a+a+bb"
    assert solve(q, 50, 95)["path"] is None
    out = solve(q, 51, 95)
    assert len(out["path"]) == out["expanded"] == 51
    t = q.start
    for code in out["path"]:
        t = advance(t, code)
        assert set(t) <= set("ab+*") and len(t) <= 95
    assert t == q.target


def test_example_annotation_is_the_public_predicate():
    from v3.rewrites.proof import compiler
    from v3.rewrites.showcase import materialize

    q = exercises()["euclid_triple"]
    cert = compiler()
    row = dict(public=public(q), path=solve(q, 256, 95)["path"])
    code, summary = materialize(cert, "euclid_triple", row)
    assert " $p |- pythagorean " in code and "df-pythagorean" in code
    assert summary["steps"] == 51 and " $e " not in code and " $a " not in code
    altered = dict(row, path=row["path"][:-1])
    with pytest.raises(ValueError):
        materialize(cert, "euclid_triple", altered)
    with pytest.raises(ValueError):
        materialize(cert, "sum_of_cubes", row)


def test_independent_curriculum():
    from v3.rewrites.route_data import observe

    rng = Random(1900)
    for k in KINDS:
        for mode in ("partial", "full"):
            row = sample(rng, k, mode, Counter())
            q = question(row)
            assert group(q.start) == row["group"]
            assert partition(row["group"]) == "train"
            q.replay(row["path"])
            assert observe(q) == observe(question(public(q)))
            ans = solve(q, 48, 95)
            assert ans["expanded"] <= 48
            if ans["path"]:
                q.replay(ans["path"])


def test_route_ordinal_scores_and_one_budget():
    torch = pytest.importorskip("torch")
    from v3.rewrites.network import Config, Policy
    from v3.rewrites.predict import Inference
    from v3.rewrites.route_data import BUDGETS
    from v3.rewrites.routed import choose, scores
    from v3.rewrites.router import Cost, losses

    torch.manual_seed(14)
    cfg = Config(32, 4, 1, 0)
    model = Inference(Policy(cfg), "cpu")
    selector = Cost(cfg).eval()
    qs = [exercises()["square_of_sum"], exercises()["euclid_triple"]]
    assert all(
        a <= b
        for a, b in zip(
            scores(qs, selector, "cpu", 32),
            scores(qs, selector, "cpu", 128),
            strict=True,
        )
    )
    results = choose(qs, {"always": 0, "never": 1.1}, 32, selector, model, "first")
    for q, r in zip(qs, results, strict=True):
        for k, branch in [("always", "regroup"), ("never", "first")]:
            a = r["results"][k]
            assert a["expanded"] <= 32 and a["branch"] == branch
            if a["path"]:
                q.replay(a["path"])
    pred = torch.randn(2, len(BUDGETS) + 1, requires_grad=True)
    loss, _, _ = losses(pred, torch.tensor([32, 129]), torch.tensor(BUDGETS))
    loss.backward()
    assert torch.isfinite(pred.grad).all()
