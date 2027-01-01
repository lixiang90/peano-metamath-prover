from dataclasses import replace
from random import Random
from types import SimpleNamespace

import pytest

from evolution.proof import replay, rules
from evolution.synthesis import Frontier, Limits, atom, connect
from reuse.ancestry import verify_child
from reuse.common import PREV, load_base, raw
from reuse.diagnostics import ancestor_repeat
from reuse.evidence import Use
from reuse.fusion import Neighbor, crossing, preserved
from reuse.nominate import eligible
from reuse.tail import flatten


def test_typed_composition_does_not_depend_on_contiguous_indices():
    g = load_base(PREV, "trim-hol")
    library = raw(g)
    source = Neighbor(g, library, range(1, len(library), 3))
    rng = Random(77)
    seen = 0
    for _ in range(1000):
        i = rng.choice(list(source.output))
        d = source.extend(g, source.output[i], rng, Limits())
        if d is not None:
            replay(g, g.blueprints, d)
            assert all(t % 3 == 1 for t in d.path if t >= 0)
            seen += 1
        if seen == 32:
            break
    assert seen == 32


def test_preserved_keeps_occurrences_of_parent_and_repeated_facts():
    g = SimpleNamespace(blueprints=[])
    two = SimpleNamespace(premises=[1, 2])
    parent = SimpleNamespace(q=two)
    history = SimpleNamespace(q=two, path=(100, -2, -1, -2))
    path = (0, -1, 1, -2, -3)
    assert preserved(g, [history], [parent], path, 0) == (100, 1, -2, -3, -1, 1, -2, -3)
    with pytest.raises(ValueError):
        preserved(g, [history], [parent], (0, -1, -2), 0)
    with pytest.raises(ValueError):
        preserved(g, [history], [parent], path, 1)


def test_fusion_needs_two_separate_successes_and_both_real_parents():
    g = load_base(PREV, "ql")
    records = Frontier(g, raw(g), 72183, Limits(), "pool").run(1500, 120)
    ds = [d for d in records if not ancestor_repeat(g, d)]
    qs = [d.q for d in ds]
    uses = {i: [(Use(i, i, "pool", (i, -2)), (), True)] for i in range(len(ds))}
    off = len(g.blueprints)
    arities = [len(q.premises) for q in raw(g) + qs]
    db = rules(g, ds)
    rng = Random(48)
    for _ in range(5000):
        i, j = sorted(rng.sample(range(len(ds)), 2))
        if not qs[i].premises or not crossing(g, qs, ds, uses, i, j):
            continue
        one, two = [atom(qs[k], off + k) for k in [i, j]]
        d = connect(g.outputs, one, 0, two, rng, Limits())
        if d is None:
            continue
        child = flatten(g, ds, d.q, d.path)
        replay(g, g.blueprints, child)
        row = dict(
            derivation=child.public(), compact=d.path, method="fusion", parents=[i, j], acquired=[i, j]
        )
        verify_child(g, [], ds, db, arities, qs, uses, row)
        for bad in [
            dict(acquired=[i, i]),
            dict(parents=[i]),
            dict(parents=[j, i]),
            dict(method="neighbor"),
        ]:
            with pytest.raises(ValueError):
                verify_child(g, [], ds, db, arities, qs, uses, {**row, **bad})
        a, b = uses[i][0][0], uses[j][0][0]
        assert crossing(g, qs, ds, uses, i, i) is None
        for altered in [
            replace(b, batch=a.batch),
            replace(b, target=a.target),
            replace(b, context=a.context),
        ]:
            assert crossing(g, qs, ds, {**uses, j: [(altered, (), True)]}, i, j) is None
        assert crossing(g, qs, ds, {**uses, j: [(b, (), False)]}, i, j) is None
        break
    else:
        pytest.fail("no composable pair")


def test_equal_pools_see_the_same_number_of_candidates():
    cfg = {"subsets": {"a": "a", "b": "b", "c": "c", "full": "a"}, "balanced": ["a", "b", "c"]}
    rows = [{"method": x} for x in "acabacabca"]
    for k in cfg["balanced"]:
        result = eligible(rows, cfg, k)
        assert sum(result) == 2
        assert [i for i, ok in enumerate(result) if ok] == [
            i for i, r in enumerate(rows) if r["method"] == k
        ][:2]
    assert sum(eligible(rows, cfg, "full")) == 5
    assert all(eligible(rows, cfg, "all"))
