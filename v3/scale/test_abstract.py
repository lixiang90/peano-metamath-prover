from copy import deepcopy
from types import SimpleNamespace as NS

import pytest

from v3.scale.abstract import abstract, candidate


def example():
    obs = dict(
        goal="= + v0 v1 v2",
        premises=["< + v0 v1 v2"],
        proved_intermediates=[],
        variable_types={v: "term" for v in ["v0", "v1", "v2"]},
        disjoints=[["v0", "v2"], ["v1", "v2"]],
    )
    plus = ("+", "v0", "v1")
    problem = NS(
        root=NS(goals=(("=", plus, "v2"),)),
        facts=(("<", plus, "v2"),),
        public=obs["variable_types"],
        lib=NS(outputs={"BINOP": "term"}),
        types={"+": "BINOP", "=": "wff", "<": "wff", **obs["variable_types"]},
    )
    return dict(observation=obs, family="pa", id="unchanged"), problem


def test_opaque_expression_controls_no_symbolic_decisions():
    item, p = example()
    before = deepcopy((item, p))
    out = abstract(item, p)
    assert before == (item, p) and out["id"] == item["id"]
    obs = out["observation"]
    assert obs["goal"] == "= v0 v1" and obs["premises"] == ["< v0 v1"]
    assert obs["variable_types"] == dict(v0="term", v1="term")
    assert obs["disjoints"] == [["v0", "v1"]]
    item["observation"]["disjoints"].pop()
    assert not abstract(item, p)["observation"]["disjoints"]
    p.facts += (("<", "v1", "v2"),)
    assert candidate(p) is None and abstract(item, p) is item


def test_logits_mix_only_selected_rows():
    torch = pytest.importorskip("torch")
    from v3.scale.predict import Neural

    model = object.__new__(Neural)
    model.torch = torch
    model.device = torch.device("cpu")
    model.codec = NS(ids={"act": 2}, actions=["pad", "begin", "act"])
    model.calls = model.tokens = model.extra = 0
    model.views = {1: 2}
    model.blend = 0.6
    model.encoded = (torch.tensor([1.0, 2.0, 7.0]),)

    def decode(memory, x, with_remaining=False):
        v = memory[0][:, None].expand_as(x)
        return torch.stack([v * 0, v * 0, v], -1), v / 10

    model.net = NS(config=NS(horizon=True), decode=decode)
    results = [dict(r) for r in model.predict([(0, ()), (1, ("act",)), (1, ())])]
    assert model.calls == 1 and model.tokens == 3 and model.extra == 2
    assert results[1] == results[2]
    for i, v in enumerate((1.0, 5.0, 5.0)):
        assert results[i]["act"] - results[i]["pad"] == pytest.approx(v)
        assert model.estimates[i] == pytest.approx(
            torch.expm1(torch.tensor(v / 10)).item()
        )

    model.confidence = True
    ranked = [dict(r) for r in model.predict([(0, ()), (1, ("act",))])]
    assert ranked[0] == results[0]
    assert 5.0 < ranked[1]["act"] - ranked[1]["pad"] < 7.0
    assert model.calls == 2 and model.extra == 3
