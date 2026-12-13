from collections import Counter
from pathlib import Path

import pytest

from v3.bridges.generator import sampler as previous
from v3.extraction.extract import build
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key, spans
from v3.reuse.assets import records

from v3.growth.fit import features, posterior
from v3.growth.policy import canonical, mixed_weights, sampler, shape
from v3.growth.report import DIVERSITY, high_value, independent, replay, screening_cost
from v3.growth.samples import distribution, protected, select, weights, spread
from v3.growth.study import study


HERE = Path(__file__).parent


@pytest.fixture(scope="module")
def pa(tmp_path_factory):
    folder = tmp_path_factory.mktemp("growth") / "pa"
    build(folder)
    return folder


@pytest.fixture(scope="module")
def credit():
    return read(HERE / "rates.json")["libraries"]["pa"]


def test_unchanged_baseline(pa, credit):
    old = previous(pa, "balanced", 15017)
    new = sampler(pa, "balanced", 15017, credit)
    assert old.generate(60) == new.generate(60)
    assert old.stats == new.stats


def test_feedback_ablation_and_budget(pa, credit):
    empty = dict(credit, tables={})
    left = sampler(pa, "efficient", 15013, credit)
    right = sampler(pa, "efficient", 15013, empty)
    ref = left.generate(80)
    assert ref == right.generate(80)
    g = sampler(pa, "feedback", 15013, credit)
    rows = g.generate(80)
    assert g.stats["value_lotteries"] == g.stats["attempts"] == 80
    assert g.stats["match_states"] <= 80 * 4000
    assert rows != ref
    assert sampler(pa, "feedback", 15013, empty).generate(80) == ref
    last = 0
    for row in rows:
        if row.assertion.expression[0] != "|-":
            continue  # Syntax productions are not supervised proof decisions.
        name = row.assertion.label
        link = g.links[name]
        assert last <= link["work"] <= g.stats["match_states"]
        assert 0 < link["attempt"] <= 80
        assert not any(k.startswith(("ug-", "xr-")) for k in g.support[name])
        last = link["work"]


def test_reject_calibration_leaks(tmp_path, pa, credit):
    with pytest.raises(ValueError, match="calibration"):
        study(tmp_path / "never", None, ["feedback"], [12007], 1)
    with pytest.raises(ValueError, match="library changed"):
        sampler(pa, "feedback", 15013, dict(credit, library="other"))
    with pytest.raises(ValueError, match="exposure"):
        sampler(pa, "feedback", 15013, dict(credit, exposure={}))


def test_smoothing_and_lottery():
    totals = {("final", "a"): (4.0, 3.0), ("final", "b"): (4.0, 0.0)}
    result = posterior(totals, [1, 0, 0, 0])
    assert result["final"]["a"][2] == 1
    assert result["final"]["b"][2] == -1
    assert posterior(totals, [0, 0]) == {}
    base = [1, 0.5, 0.1]
    w = mixed_weights(base, [3, -1, 0], 0.4)
    assert sum(w) == pytest.approx(sum(base))
    assert w[0] > base[0] and all(x >= 0.6 * y for x, y in zip(w, base, strict=True))
    assert mixed_weights(base, [0, 0, 0], 0.4) == pytest.approx(base)


def test_features_do_not_reward_local_names_or_repeated_steps():
    data = {"root": "end", "parents": ["ug-1", "ug-2", "fixed"]}
    graph = {k: {"root": "start"} for k in ("ug-1", "ug-2")}
    edges = {"edges": [("end", "start"), ("other", "start")]}
    fs = Counter(features(data, graph, edges))
    assert fs == {
        ("final", "end"): 1,
        ("parent", "fixed"): 1,
        ("parent", "start"): 1,
        ("join", "end/fixed"): 1,
        ("join", "end/start"): 1,
        ("earlier", "start"): 1,
    }


def test_novelty_signatures():
    types = {"a": "term", "b": "term", "c": "var"}
    assert canonical(("=", "a", "a"), types) == canonical(("=", "b", "b"), types)
    assert canonical(("=", "a", "a"), types) != canonical(("=", "a", "b"), types)
    assert canonical(("=", "a", "b"), types) != canonical(("=", "a", "c"), types)
    assert shape(("one", (0, ("leaf", ())))) == shape(("two", (2, ("other", ())))) == (None, ())
    assert shape(("one", (0, 1)), [(), None]) == ((), None)


def test_screening_and_work():
    trial = {
        "key": "k",
        "direct": {"work": 3},
        "reference": {"work": 2},
        "controls": [{"work": 5}],
        "twice": {"work": 100},
        "strict": True,
    }
    auto = {"k": {"controls": [{"work": 7}], "solved": True}}
    assert not high_value([trial], {"k": trial}, auto)
    auto["k"]["solved"] = False
    assert high_value([trial], {"k": trial}, auto) == [trial]
    assert screening_cost(trial, auto) == 17
    assert replay([(17, True, True)], 16)["cases"] == 0
    assert replay([(17, True, False)], 17)["high"] == 1
    assert replay([], 0)["work"] == 0


def test_distinct_training_subset():
    # All left nodes have degree two. The last requires moving an earlier match.
    edges = [("a", 1), ("a", 2), ("b", 1), ("b", 3), ("c", 1), ("c", 3)]
    rows = [dict(goal=g, topology=t, root="same", problem=str(i)) for i, (g, t) in enumerate(edges)]
    picked = independent(rows)
    assert len(picked) == len({r["goal"] for r in picked}) == len({r["topology"] for r in picked}) == 3
    assert independent([]) == []


def test_training_integrity():
    evidence = records(HERE / "evidence.jsonl")
    blocked = protected()
    rows, _ = select(evidence, blocked)
    train = records(HERE / "train.jsonl")
    core = records(HERE / "core.jsonl")
    ids = {r["problem"] for r in rows}
    assert len(ids) == len(train) == len(rows) > 0
    assert ids == {r["metadata"]["id"] for r in train}
    assert {r["metadata"]["id"] for r in core} <= ids
    assert len(core) == len(independent(rows))
    assert not ids.intersection(blocked)
    for r in train:
        obs, target = r["observation"], r["target"]
        assert set(obs) == {"goal", "premises", "variable_types", "disjoints", "proved_intermediates"}
        assert not target["spans"] and not spans(obs, target["formula"])
        assert auxiliary_key(obs, target["formula"]) not in blocked
    mass = weights(rows)
    assert mass == [r["metadata"]["weight"] for r in train]
    assert sum(mass) == pytest.approx(len(rows))
    old = distribution(rows, [1.0] * len(rows))
    new = distribution(rows, mass)
    for k in (*DIVERSITY, "root"):
        assert new[k]["effective"] >= old[k]["effective"]
    blocked_hint = auxiliary_key(rows[0]["observation"], rows[0]["hint"])
    assert select([rows[0]], {blocked_hint})[0] == []


def test_diverse_batch():
    rows, _ = select(records(HERE / "evidence.jsonl"), protected())
    chosen = spread(rows)
    assert [r["problem"] for r in chosen] == [r["metadata"]["id"] for r in records(HERE / "diverse.jsonl")]
    for key in DIVERSITY:
        assert len({r[key] for r in chosen}) == len(chosen)
    assert len({tuple(r["proof"]["path"]) for r in chosen}) == len(chosen)
    assert len({canonical(r["hint"].split(), r["observation"]["variable_types"]) for r in chosen}) == len(
        chosen
    )
