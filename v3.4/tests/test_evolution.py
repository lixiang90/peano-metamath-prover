from random import Random

import pytest

from evolution.ledger import read
from evolution.proof import Derivation, replay
from evolution.synthesis import Frontier, Limits

from reuse.common import HERE, PREV, load_base, raw
from reuse.distill import preorder, portions, subtree
from reuse.cuts import tree, abstract
from reuse.tail import Engine
from reuse.topology import skeleton


@pytest.mark.parametrize("theory", ["pa", "trim-hol", "ql", "nf", "iset"])
def test_first_stage_is_identical_when_appended_to_history(theory):
    g = load_base(PREV, theory)
    raw_rules = raw(g)
    items = Frontier(g, raw_rules, 92141, Limits(), "pool").run(1750, 200)
    assert len(items) >= 81
    old, active, extension = items[:7], items[7:38], items[38:65]
    cfg = read(HERE / "plans/measure.json")
    cfg["guide"] = "none"
    alone = Engine(g, None, old, active, {**cfg, "committed": 0})
    combined = Engine(g, None, old + active, extension, {**cfg, "committed": len(active)})
    for d in items[65:114]:
        first, j = alone.solve(d.q, alone.index.full)
        assert combined.search(d.q)[0] == first
        result, k = combined.solve(d.q, combined.index.full)
        if first.path:
            assert result == first and k is None
        if result.path:
            combined.checked(d.q, result.path)
        assert first.tested <= result.tested <= combined.budget.tests
    with pytest.raises(ValueError):
        Engine(g, None, old, active, cfg)


def test_shape_removes_only_unary_and_distinguishes_live_joins():
    arity = [0, 1, 2, 0, 2]
    assert skeleton(arity, [1, 1, 0])[0] == skeleton(arity, [0])[0]
    assert not skeleton(arity, [2, 1, 0, 0])[1]["join"]
    assert not skeleton(arity, [2, 1, 0, 1, 0])[1]["join"]
    assert skeleton(arity, [2, 0, 3])[1]["join"] == 1
    assert skeleton(arity, [2, 1, 0, 1, 3])[1]["balanced"] == 1
    assert skeleton(arity, [2, -1, 1, 0])[1]["join"] == 0


def test_cut_transport_and_prefix_indices():
    g = load_base(PREV, "ql")
    rules = raw(g)
    arity = [len(r.premises) for r in rules]
    cfg = read(HERE / "plans/distill.json")
    roots = Frontier(g, rules, 94761, Limits(), "walk").run(1300, 135)
    rng = Random(110)
    count = 0
    for item in roots:
        assert preorder(tree(arity, item.path)) == item.path
        if arity[item.path[0]]:
            assert subtree(arity, item.path, [0])[0] == item.path[1]
        for candidate in portions(arity, item.path, cfg, rng):
            d = abstract(g, rules, candidate)
            if d is not None:
                replay(g, g.blueprints, Derivation(d.q, d.path))
                count += 1
    assert count > 100
