"""Regression checks independent of cached graph batches, CUDA and external tools."""

import subprocess
from unittest.mock import patch

import pytest

from v3.scale.data import PLAN, branches, identity, public
from v3.scale.generate import flatten
from v3.scale.verify import verify


def test_tree():
    proof = ("r", ((("left", (0, 1))), ("right", (0, ("unit", ())))))
    word = list(flatten(proof))
    assert word == ["r", "left", "@0", "@1", "right", "@0", "unit"]
    assert branches(word, {"r": 2, "left": 2, "right": 2, "unit": 0}) == 1


def test_identities():
    obs = {
        "premises": ["a", "b"],
        "goal": "implies b a",
        "disjoints": [["a", "b"]],
        "variable_types": {"a": "wff", "b": "wff"},
        "proved_intermediates": [],
    }
    other = dict(
        obs,
        premises=["b", "k"],
        goal="implies b k",
        disjoints=[],
        variable_types={"b": "wff", "k": "wff"},
    )
    assert identity(obs) == identity(other)
    assert identity(obs) != identity(dict(other, goal="k"))
    assert set(
        public(dict(observation=obs, family="pa", id="a", steps=["r"], label="private"))
    ) == {"observation", "id", "family"}
    assert sum(2 * p["test_per_family"] for p in PLAN["panels"]) == 3584


def test_verify(tmp_path):
    path = tmp_path / "mock.mm"
    path.write_bytes(b"unchanged")
    exe = tmp_path / "test.exe"
    exe.write_bytes(b"mock")
    good = subprocess.CompletedProcess(
        [], 0, b"All proofs in the database were verified", b""
    )
    bad = subprocess.CompletedProcess([], 0, b"?Error", b"")
    with patch("subprocess.run", side_effect=[bad, good, good]):
        logs = verify(path, exe)["logs"]
        assert [k[-1] for k in logs] == [False, True, True]
    with (
        patch("subprocess.run", side_effect=[bad, good, bad]),
        pytest.raises(ValueError),
    ):
        verify(path, exe)
