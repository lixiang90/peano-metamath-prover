"""Property checks on randomly synthesized forests and budgeted counterfactuals."""

from random import Random

import pytest

from evolution.ledger import read
from evolution.lineage import LibraryCost
from evolution.match import subsumes
from evolution.proof import Derivation, replay
from evolution.synthesis import Frontier, Limits, action_count
from evolution.search import Answer, Budget

from reuse.common import HERE, PREV, load_base, raw
from reuse.cuts import abstract, apart, random_cuts
from reuse.scan import decode, encode, collect, singleton
from reuse.tail import Engine, Trial, bitset, flatten, select
from evolution.known import Inventory


@pytest.mark.parametrize("system", ["pa", "trim-hol", "ql", "iset", "nf"])
def test_lift_and_shared_premises(system):
    g = load_base(PREV, system)
    clauses = raw(g)
    rnd = Random(739)
    arities = [len(q.premises) for q in clauses]
    gen = Frontier(g, clauses, 33, Limits(), "walk")
    roots = gen.run(450, 60)
    successes = 0
    for d in roots:
        for p in (d.path, apart(d.path)):
            principal = abstract(g, clauses, p, 6, 140)
            if principal is not None:
                replay(g, g.blueprints, principal)
                assert subsumes(principal.q, d.q, g.outputs) is not None
                successes += 1
        for path in random_cuts(arities, d.path, rnd, 4, 9):
            assert 2 <= action_count(path) <= 9
            item = abstract(g, clauses, path)
            if item:
                replay(g, g.blueprints, item)
    assert successes >= len(roots)
    with pytest.raises(ValueError):
        abstract(g, clauses, ())


@pytest.mark.parametrize("system", ["pa", "trim-pa", "hol", "ql"])
def test_intervention_equals_physical_subset(system):
    g = load_base(PREV, system)
    clauses = raw(g)
    rng = Random(8111)
    forest = Frontier(g, clauses, 991, Limits(), "branch").run(750, 200)
    entries = forest[:56]
    cfg = read(HERE / "plans/plain.json")
    cfg["guide"] = "none"
    cfg["budget"] = {"expansions": 3, "tests": 48, "width": 4}
    engine = Engine(g, None, [], entries, cfg)
    history = Inventory(g, [x.q for x in entries])
    pick = [i for i in range(len(entries)) if rng.random() < 0.6]
    subset = Engine(g, None, [], [entries[i] for i in pick], cfg)
    mask = bitset(pick)
    calls = 0
    for query in forest[56:106]:
        q = query.q
        row = collect(engine, q, history)
        assert decode(encode(row)) == row
        base, _, _, trials, _ = row
        answer, idx = select(base, trials, mask, engine.budget)
        assert (answer, idx) == engine.solve(q, mask)
        actual, ref = subset.solve(q, subset.index.full)
        shifted = tuple(
            i if i < len(clauses) else len(clauses) + pick[i - len(clauses)] for i in actual.path
        )
        assert actual.tested == answer.tested <= engine.budget.tests
        assert actual.expanded == answer.expanded <= engine.budget.expansions
        assert shifted == answer.path
        assert (None if ref is None else pick[ref]) == idx
        if answer.path:
            engine.checked(q, answer.path)
            flat = flatten(g, entries, q, answer.path)
            assert flat == LibraryCost(g, entries).unfold(Derivation(q, answer.path))
        for i, (j, strict) in singleton(row, engine.budget).items():
            out, id_ = engine.solve(q, 1 << i)
            assert id_ == i and trials[j].path == out.path
            assert engine.checked(q, out.path) == strict
            calls += 1
    assert len(forest) > 105


def test_fees_survive_removal():
    b = Budget(5, 11)
    original = Answer((), 4, 6, "limit")
    tape = [Trial(2, 2, 0, 1), Trial(1, 4, 1, 1, (10, 7)), Trial(2, 2, 1, 1, (10, 8))]
    assert select(original, tape, 0, b) == (original, None)
    assert select(original, tape, 6, b) == (Answer((), 4, 11, "limit"), None)
    assert select(original, tape, 2, b)[1] == 1
    assert select(original, tape, 4, b)[1] == 2
    assert singleton((original, False, None, tape, {2}), b) == {1: (1, False), 2: (2, True)}
    solved = Answer((1,), 2, 2, "solved")
    assert select(solved, tape, 6, b) == (solved, None)
    with pytest.raises(ValueError):
        bitset([-1])
