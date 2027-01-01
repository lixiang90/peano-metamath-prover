"""Properties of the joint search, tested on generated rules and public goals."""

from random import Random

import pytest
from evolution.ledger import read
from evolution.synthesis import Frontier, Limits
from evolution.match import bits
from evolution.terms import replace
from reuse.common import HERE, PREV, load_base, raw
from reuse.constraints import Shared
from reuse.interior import Live
from reuse.joint import outside
from reuse.live import members, alternatives
from reuse.physical import renumber
from reuse.restart import requests, compare
from reuse.tail import Engine


@pytest.mark.parametrize("name", ["pa", "trim-pa", "hol", "trim-hol", "ql", "nf", "iset", "set"])
def test_rigid_mask_accepts_self_and_generalizations(name):
    g = load_base(PREV, name)
    pool = Frontier(g, raw(g), 547219, Limits(), "walk").run(880, 100)
    shared = Shared(pool)
    all_ = (1 << len(pool)) - 1
    for i, item in enumerate(pool):
        q = item.q.as_goal()
        facts = shared.visible(q)
        assert shared.allow(q.goal, facts, all_) & (1 << i)
        flexible = replace(q.goal, {-1 - j: j for j in range(len(q.sorts))})
        assert shared.allow(flexible, facts, all_) & (1 << i)
    assert len(pool) >= 10


@pytest.mark.parametrize("name", ["pa", "trim-hol", "ql", "iset"])
def test_online_search_equals_physical_library(name):
    g = load_base(PREV, name)
    roots = Frontier(g, raw(g), 28262, Limits(), "pool").run(1950, 185)
    assert len(roots) >= 90
    prior = roots[:9]
    new = roots[9:60]
    plan = read(HERE / "plans/interior.json")
    cfg = {**plan, "mode": "finish", "guide": "none", "common": False}
    solver = Live(g, None, prior, new, cfg)
    baseline = Engine(g, None, prior, [], cfg)
    with pytest.raises(ValueError):
        solver.solve(roots[-1].q, solver.full + 1)
    for d in roots[60:78]:
        assert solver.solve(d.q, 0) == baseline.solve(d.q, 0)[0]
    rng = Random(5476)
    for mode in ("finish", "ordinary", "reduce"):
        choice = {**cfg, "common": True, "mode": mode}
        solver.settings(choice)
        mask = rng.randrange(1, solver.full)
        indices = list(bits(mask))
        separate = Live(g, None, prior, [new[j] for j in indices], choice)
        for d in roots[60:119]:
            ans = solver.solve(d.q, mask)
            back = separate.solve(d.q, separate.full)
            assert ans == renumber(back, solver.offset, indices)
            solver.checked(d.q, ans.path)
            if mode == "finish" and (ids := members(ans.path, solver.offset)):
                outside(g, solver.library, ans.path, [solver.offset + j for j in ids])


def test_requests_cover_exact_removals():
    cfg = {"seed": 127, "variants": {"both": {"use": "all"}, "prior": {"use": "none"}}}
    marks = [93, 95]
    labels = dict(alternatives([1, 3], 15))
    assert labels == {"d1": 13, "d3": 7, "s1": 2, "s3": 8, "bundle": 10}
    miss = [[], 2, 4, "limit"]
    hit = [marks, 2, 4, "solved"]
    record = dict(
        answers={"both": [hit], "prior": [miss]},
        alternatives={
            "0": {**dict.fromkeys(labels, miss), "bundle": hit, "long": miss, "symbolic": miss}
        },
    )
    tasks, expected = requests(record, cfg, 92, 4, 2, "unit-test")
    assert {mask for _, mask, _ in tasks} == {0, 2, 7, 8, 10, 13, 15}
    actual = [[r.public() for r in data] for data in expected]
    assert sum(compare(tasks, expected, actual).values()) == 9
    actual[-1][0] = [[], 3, 4, "limit"]
    with pytest.raises(ValueError):
        compare(tasks, expected, actual)


def test_unused_argument_cannot_earn_credit():
    from types import SimpleNamespace as Obj

    # Only the prefix grammar matters in this counterexample to a syntax-only count.
    g = Obj(blueprints=[Obj(statement=Obj(premises=(1, 2)))])
    outer = Obj(q=Obj(premises=(1, 2)), path=(-1,))
    atom = Obj(q=Obj(premises=()), path=())
    book = [outer, atom, atom]
    assert outside(g, book, (0, 2, 3), [2, 3]) == (0, -2, -2)
    assert outside(g, book, (0, 3, 2), [2, 3]) == (0, -2, -2)
    assert outside(g, book, (1, 2, 3), [2, 3]) is None
    assert outside(g, book, (1, 2, 3), [2]) == (-2,)
