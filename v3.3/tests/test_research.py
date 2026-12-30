"""Invariants for novelty, compositional credit and the release format.

Checks use programs sampled by the same untargeted graph generator. None of
the examples in the portable release are fed back into training.
"""

from copy import deepcopy
from pathlib import Path
from random import Random

import numpy as np
import pytest
from evolution.analogy import Questions, in_partition, replay_question
from evolution.casefiles import rebuild
from evolution.contact import links
from evolution.context import edge_representation
from evolution.demand import COUPLES, MASKS, predict, regression, targets
from evolution.experiment import network
from evolution.frontier_audit import candidates
from evolution.known import Inventory
from evolution.ledger import read
from evolution.lineage import Expansion, LibraryCost, measure, original
from evolution.locality import units
from evolution.match import subsumes
from evolution.narrow import verify
from evolution.open_head import calibrate
from evolution.open_head import predict as probability
from evolution.proof import Derivation, replay
from evolution.prove import parse
from evolution.strict_eval import extra_choices
from evolution.synthesis import Frontier, Limits, action_count
from evolution.triples import extensions

EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"


@pytest.fixture(scope="module")
def sample(pa):
    _, g = pa
    items = Frontier(g, [x.statement for x in g.blueprints], 61193, Limits(), "walk").run(840)
    assert len(items) >= 60
    return items


def test_index_matches_exhaustive_prior(pa, sample):
    _, g = pa
    database = [item.q for item in sample[:37]] + [r.statement for r in g.blueprints[:12]]
    assert any(not q.premises for q in database)
    index = Inventory(g, database)
    for item in sample[:97]:
        expected = next(
            (j for j, q in enumerate(database) if subsumes(q, item.q, g.outputs) is not None), None
        )
        assert index.prior(item.q) == expected
    assert Inventory(g, []).prior(sample[0].q) is None


@pytest.mark.parametrize("mode", ["contract", "common", "abstract", "erase"])
def test_replay_unwitnessed_ideas(pa, sample, mode):
    _, g = pa
    rows = [t.q for t in sample]
    sampler = Questions(g, rows, "train")
    rng = Random(3749)
    found = 0
    for i in sampler.anchors:
        assert not in_partition(rows[i], "test")
        draw = sampler.draw(i, mode, rng)
        if draw is None:
            continue
        q, meta = draw
        g.validate(q)
        assert replay_question(g, rows, dict(edit=meta, mode=mode)) == q
        assert subsumes(rows[i], q, g.outputs) is None
        if mode == "common":
            assert in_partition(rows[meta["right"]], "train")
            for j in (i, meta["right"]):
                assert subsumes(q, rows[j], g.outputs) is not None
                assert subsumes(rows[j], q, g.outputs) is None
        found += 1
        if found >= 4:
            break
    assert found > 0


def test_strict_budget_is_per_heldout_mechanism():
    hidden = [{"meta": {"mode": m}} for m in ["a", "a", "b", "b", "b", "c", "a", "b"]]
    rules = dict(novel=["a", "b"], quotient=2)
    orders = {"x": list(range(8)), "y": list(reversed(range(8)))}
    slots = extra_choices(dict(ranking=orders), hidden, rules)
    assert {i for i, j in slots.items() if "x" in j} == {0, 2, 3}
    assert {i for i, j in slots.items() if "y" in j} == {6, 7, 4}
    with pytest.raises(ValueError):
        extra_choices(dict(ranking={"x": [0] * 8}), hidden, rules)


def test_flattening_ignores_unused_premises_and_detects_expansion(pa, sample):
    _, g = pa
    op = Expansion(3, 2, (2, 0), (2, -1))
    result = measure([op, original(0)], (0, -1, 1), 1)
    assert result.calls == 3 and result.count == (2,) and result.depth == 2
    with pytest.raises(ValueError):
        measure([op], (0, -1), 1)
    target = sample[0]
    cost = LibraryCost(g, [target])
    n = len(target.q.premises)
    call = Derivation(target.q, (len(g.blueprints), *(-j - 1 for j in range(n))))
    assert cost.unfold(call) == target
    with pytest.raises(ValueError, match="expansion"):
        cost.unfold(call, max_calls=action_count(target.path) - 1)


def test_slots_and_repeated_children():
    a = [2, 1, 0]
    p, t = units(a, (0, 1, 2, 2))
    assert p == {(0, 0, 1), (1, 0, 2), (0, 1, 2)}
    assert t == {(0, 0, 0, 1, 0, 2), (1, 0, 0, 1, 1, 2)}
    assert units(a, (0, -1, 2))[0] == {(0, 1, 2)}
    with pytest.raises(ValueError):
        units(a, (0, 2))
    with pytest.raises(ValueError):
        units(a, (2, 2))


def test_census_order_agrees_with_real_programs(trim):
    _, g = trim
    limit = Limits(4, 72, 14, 0)
    arity = [len(x.statement.premises) for x in g.blueprints]
    rows = []
    for edge, example in candidates(g, limit):
        if example is None:
            continue
        p, _ = units(arity, example.path)
        assert edge in p
        replay(g, g.blueprints, example)
        rows.append((edge, None, example.public()))
        if len(rows) >= 20:
            break
    seen = set()
    for triple, example in extensions(g, rows, limit):
        if example is None:
            continue
        _, triples = units(arity, example.path)
        assert triple in triples
        replay(g, g.blueprints, example)
        seen.add(triple[0])
        if len(seen) > 1:
            break
    assert seen == {0, 1}


def test_counterfactual_credit_and_no_additive_double_count():
    def group(solution):
        return dict(
            origins=[dict(depth=1)],
            answers=[
                [
                    [([1] if m in solution else [], 1, 1, "solved" if m in solution else "limit"), None]
                    for m in MASKS
                ]
            ],
        )

    # One pair is jointly needed. Two others can substitute for one another.
    first = group({3})
    second = group({m for m in MASKS if m & 12})
    marginal, joint = targets([first, second])
    assert marginal.tolist() == [[0] * 4, [0, 0, 1, 1]]
    assert joint[0, COUPLES.index((0, 1))] == 1
    assert joint[1, COUPLES.index((2, 3))] == -1
    assert np.count_nonzero(joint) == 2
    # No examples of interaction must imply no learned correction.
    x = np.arange(48, dtype=float).reshape(2, 6, 4)
    head = regression(x, np.zeros((2, 6)), 32)
    assert not np.any(predict(x * 7, head))


def test_static_relationships_do_not_see_internal_proofs(sample):
    sp, net, _, _ = network(EVIDENCE, EVIDENCE / "core", "pa", False)
    items = sample[:4]
    alt = [Derivation(t.q, ()) for t in items]
    limit = Limits(4, 105, 22)
    nodes, edges = edge_representation(sp, net, items, limit)
    other, rows = edge_representation(sp, net, alt, limit)
    np.testing.assert_array_equal(edges[:, 0], links(sp.g, items, limit))
    np.testing.assert_array_equal(nodes, other)
    np.testing.assert_array_equal(edges, rows)


def test_open_head_only_modifies_output():
    sp, net, _, _ = network(EVIDENCE, EVIDENCE / "core", "pa", False)
    x = np.asarray([sp.inspect(r.statement).vector for r in sp.g.blueprints], np.float32)
    before = net.encode(x)
    h = calibrate(net, x, [i % 2 for i in range(len(x))], 4)
    assert h["fit"]["parameters"] == 65
    assert probability(net, h, x).shape == (len(x),)
    constant = calibrate(net, x, [0] * len(x), 4)
    assert constant["fit"]["constant"]
    np.testing.assert_array_equal(net.encode(x), before)


def test_exported_case_has_an_independently_checked_derivation():
    folder = EVIDENCE / "examples/arithmetic"
    document = read(folder / "trace.json")
    packet = rebuild(EVIDENCE, document)
    data = b"".join(packet.parts)
    assert data == (folder / "sample.mm").read_bytes()
    assert verify(data.decode("utf8").split())["proofs"] == packet.n
    edited = deepcopy(document)
    edited["target"]["display"] += " "
    with pytest.raises(ValueError, match="altered"):
        rebuild(EVIDENCE, edited)
    q = read(folder / "goal.json")
    with pytest.raises(ValueError):
        parse(packet.g, dict(q, premises=q["premises"] * 7))
