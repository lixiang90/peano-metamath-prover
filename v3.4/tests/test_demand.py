import pytest
from random import Random
import numpy as np
from evolution.proof import replay
from evolution.synthesis import Limits, Frontier
from reuse.graft import Graft, cross, cut_end
from reuse.common import PREV, HERE, load_base, raw
from reuse.transfer import requests, expand_requests
from reuse.payout import features, label, NAMES, AT
from reuse.needs import discover
from reuse.interior import Live
from reuse.constraints import Shared
from reuse.tail import Index
from evolution.ledger import read


@pytest.mark.parametrize("name", ["pa", "trim-pa", "hol", "trim-hol", "ql", "set", "iset", "nf"])
def test_grafts_replay_in_each_configuration(name):
    g = load_base(PREV, name)
    stream = Graft(g, raw(g), 1237772, Limits(4, 112, 22, 0.32))
    used = 0
    for _ in range(1600):
        d = stream.advance()
        if d is not None:
            replay(g, g.blueprints, d)
            used += 1
            if used == 12:
                break
    assert used == 12


def test_cut_uses_disjoint_parameter_ids():
    arity = [2, 1, 0]
    left = (0, -1, 1, -1)
    right = (0, -1, -1)
    assert cut_end(left, arity, 2) == 4
    assert cross(left, right, arity, 2) == (0, -1, 0, -2, -2)
    with pytest.raises(ValueError):
        cut_end((0, -1), arity, 0)
    with pytest.raises(ValueError):
        cross(left, right, arity, 0)


def test_selection_uses_no_future_or_timing_fields():
    m = 3
    rand = np.random.default_rng(77)
    data = {n: rand.random((m, len(NAMES))) for n in ["left", "right", "both"]}
    for k in ("encoding", "info", "structure"):
        data[k] = rand.random((m, 4))
    first = features(data, "left")
    early = features(data, "left", False)
    data["right"] *= 100
    data["both"] *= 100
    assert np.array_equal(first, features(data, "left"))
    data["left"] *= 10
    assert np.array_equal(early, features(data, "left", False))
    assert not np.array_equal(first, features(data, "left"))
    assert np.array_equal(label(data, "right")[:, 3], data["right"][:, AT["repeat"]])


def test_conditioning_preserves_the_incumbent():
    cfg = {
        "variants": {
            "incumbent": {"installed": True},
            "increase": {"installed": True, "shelf": "add"},
            "single": {"shelf": "add"},
        }
    }
    masks = {"prior": 0, "incumbent": 3, "increase": 15, "single": 12}
    main = {"prior": [[[]]], "incumbent": [[[]]], "increase": [[[30, 32, 33]]], "single": [[[33]]]}
    assert list(requests(cfg, masks, main, 0, 30)) == [
        ("increase", "incumbent", 2, 11, 7),
        ("increase", "incumbent", 3, 7, 11),
        ("single", "prior", 3, 4, 8),
    ]

    def mock(mask, kind):
        return [[33]] if mask == 8 else [[]]

    table, long = expand_requests(cfg, masks, main, 0, 30, mock)
    assert set(long) == {"prior"} and set(table["increase"]) == {"2", "3"}
    main["incumbent"] = [[[30]]]
    assert [k[0] for k in requests(cfg, masks, main, 0, 30)] == ["single"]


def test_discovery_observer_changes_no_decisions():
    g = load_base(PREV, "ql")
    items = Frontier(g, raw(g), 428, Limits(), "pool").run(1000, 115)
    cfg = {**read(HERE / "plans/needs.json"), "guide": "none"}
    live = Live(g, None, items[:5], [], cfg)
    idx = Index(g, items[5:40])
    share = Shared(items[5:40])
    for item in items[40:92]:
        a = live.solve(item.q, 0)
        b, _, _ = discover(live, idx, share, item.q, cfg, Random(7))
        assert a == b


def test_replication_is_prospective_and_does_not_double_count():
    from dataclasses import replace
    from reuse.adjudicate import group
    from reuse.diagnostics import Event
    from reuse.evidence import unrelated

    g = load_base(PREV, "ql")
    items = Frontier(g, raw(g), 404, Limits(), "walk").run(850, 90)
    qs = [d.q for d in items]
    left = Event(0, 0, "one", (1, -2, 3), "a", False, False, False, True)
    right = next(
        candidate
        for k in range(1, len(qs))
        if unrelated(
            g, qs, left, (candidate := replace(left, target=k, batch=3, mode="two", context=(2, -2, 1)))
        )
    )
    entries = {k: [(left, True, False), (right, True, False)] for k in (1, 2)}
    credit, records, stats = group(g, qs, entries, 2)
    assert stats["raw_recurrent"] == stats["hard_recurrent"] == 2
    assert credit["hard"] == {right.target}
    assert records["1"]["sets"]["raw"]["matched"] == {right.target: 0}
    for a, b in (
        (replace(left, batch=2), right),
        (left, replace(right, context=left.context)),
        (left, replace(right, target=left.target)),
    ):
        assert not group(g, qs, {1: [(a, True, False), (b, True, False)]}, 2)[0]["raw"]
    for b in (replace(right, cycle=True), replace(right, prior=True)):
        uses = group(g, qs, {1: [(left, True, False), (b, True, False)]}, 2)[0]
        assert uses["raw"] and not uses["hard"]


def test_other_shelf_cannot_supply_a_retracted_rule():
    from reuse.adjudicate import verified_controls

    cfg = {"variants": {"new": {"shelf": "active"}}}
    masks = {"prior": 0, "new": 3}
    results = {"prior": [[[]]], "new": [[[4]]]}
    controls = [{"new": {"0": [[[]], [[4]]]}}, {"prior": [[[]], [[]]]}]
    assert len(verified_controls(cfg, masks, results, 0, 4, controls)) == 4
    with pytest.raises(ValueError):
        verified_controls(cfg, masks, results, 0, 4, [controls[0], {}])
