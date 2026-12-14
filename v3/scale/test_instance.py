from random import Random
from types import SimpleNamespace

import pytest

from v3.scale.instance import draw, equal_sources, grammar, substitute


def test_library_quota_ignores_file_order():
    def source():
        return iter([{"family": "k2"}] * 8 + [{"family": "pa"}] * 3)

    picked = list(equal_sources(source, 6))
    assert sum(r["family"] == "pa" for r in picked) == 3 and len(picked) == 6
    with pytest.raises(ValueError, match="insufficient"):
        list(equal_sources(source, 8))


def test_expansion_respects_shared_variables_and_fresh_scope():
    obs = dict(
        variable_types={"v0": "wff", "v1": "var"},
        goal="forall v1 v0",
        premises=["v0"],
        disjoints=[["v0", "v1"]],
        proved_intermediates=[],
    )
    out = substitute(obs, "v0", "= + z0 z0 z1", {"z0": "term", "z1": "term"})
    assert out["goal"] == "forall v0 = + v1 v1 v2"
    assert out["premises"] == ["= + v1 v1 v2"]
    assert out["disjoints"] == [["v0", "v1"], ["v0", "v2"]]
    with pytest.raises(ValueError, match="fresh"):
        substitute(obs, "v0", "= v1 v1", {"v1": "var"})


def test_operator_sorts_and_reproducibility():
    fake = SimpleNamespace(
        syntax={"+": ("BINOP", ()), "0": ("term", ()), "not": ("wff", ("wff",))},
        operators={"BINOP": ("term", ("term", "term"))},
    )
    table = grammar(fake)
    assert table == {"term": [("+", ("term", "term"))], "wff": [("not", ("wff",))]}
    obs = dict(
        variable_types={"v0": "wff"},
        goal="v0",
        premises=["not v0"],
        disjoints=[],
        proved_intermediates=[],
    )
    result = draw(obs, table, Random(22), True)
    assert result and result == draw(obs, table, Random(22), True)
    assert result["premises"][0] == "not " + result["goal"]
