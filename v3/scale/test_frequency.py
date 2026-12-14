"""Compare the fitted and inference contexts without reading any data files."""

from types import SimpleNamespace

import pytest

from v3.scale.frequency import Table, conditional, root_keys, transitions
from v3.scale.trial import driver, jobs


def test_context_depends_only_on_public_shape_and_past_actions():
    a = {
        "variable_types": {"v2": "term", "v3": "wff"},
        "premises": ["v3", "= v2 v2"],
        "goal": "= v2 v2",
    }
    b = {
        "variable_types": {"x": "term", "y": "wff"},
        "premises": ["= x x", "y"],
        "goal": "= x x",
    }
    assert root_keys(a) == root_keys(b)
    path = ("mp", "special", "@4", "zero", "@1")
    arities = {"mp": 2, "special": 2, "zero": 0}
    table = Table({})
    table.scope([SimpleNamespace(lib=SimpleNamespace(arities=arities))])
    keys = list(transitions(path, arities))
    assert keys[-1] == (
        "@",
        (
            ("one", "zero"),
            ("slot", "mp", 1),
            ("pair", "@", "zero"),
            ("tree", "mp", 1, "@", "zero"),
        ),
    )
    for j, (_, contexts) in enumerate(keys, 1):
        assert table.address(0, path[:j])[0] == contexts[1][1:]
    assert not table.address(0, path)
    with pytest.raises(ValueError, match="unfinished"):
        list(transitions(path[:-1], arities))


def test_lookup_backs_off_on_unknown_shapes_and_shares_premise_mass():
    data = {
        ("root",): (100, 560, {"@": 90, "deep": 10}),
        ("head", "Q", 3): (20, 200, {"deep": 20}),
    }
    values, cost = conditional([("head", "Q", 3), ("missing",)], data, "root")
    assert values["deep"] > values["@"] and cost == 7.8
    table = Table({"pa": data})
    table.keys = [("pa", [])]
    table.scope(
        [
            SimpleNamespace(
                lib=SimpleNamespace(labels=("deep", "absent")), hyp=("@0", "@1", "@2")
            )
        ]
    )
    scores = dict(table.ranking(0, ())[0])
    assert (
        scores["@0"] == scores["@1"] == scores["@2"] > scores["deep"] > scores["absent"]
    )


def test_frequency_table_is_an_additional_data_dependent_estimator(tmp_path):
    spec = dict(
        track="scale",
        prefix="test",
        weights={"counts": "model/last"},
        panels={
            "main": dict(
                split="test", batch=32, cap=[24, 16000], runs=dict(counts=["reserve10"])
            )
        },
    )
    job = next(jobs(spec))
    command = driver(tmp_path, job, spec, None, 1)
    assert "v3.scale.frequency" in command and "--weights" in command
    assert "--blend" not in command
