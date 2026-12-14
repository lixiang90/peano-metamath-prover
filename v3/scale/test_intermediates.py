from v3.scale.intermediates import measure


def test_training_filter_keeps_formula_and_premises_together():
    rows = [
        dict(
            panel="primary",
            group="main",
            family="pa",
            proof="p",
            claims=[
                dict(signature="existing", reference=False, used=[0, 2]),
                dict(signature="new", reference=True, used=[0, 1]),
                dict(signature="new_single", reference=False, used=[0]),
            ],
        ),
        dict(panel="primary", group="main", family="k2", proof=None, claims=[]),
    ]
    summary = measure(rows, {"internal": {"existing"}})
    assert summary["unmatched"] == 2
    group = summary["panels"]["primary"]
    assert group["n"] == 2 and group["solved"] == 1
    assert group["unmatched_two_premises"] == group["unmatched_not_reference"] == 1
    assert group["unmatched_two_not_reference"] == 0


def test_conclusion_only_key_preserves_repetition_and_types():
    from v3.scale.formula_audit import key

    a = key("= x + x y".split(), {"x": "term", "y": "term"})
    assert a == key("= v + v u".split(), {"u": "term", "v": "term"})
    assert a != key("= v + u u".split(), {"u": "term", "v": "term"})
    assert a != key("= v + v u".split(), {"u": "term", "v": "var"})
    assert a != key("= v * v u".split(), {"u": "term", "v": "term"})


def test_subtree_tracks_premises_and_zero_arity():
    import pytest
    from v3.scale.impact import subtree

    program = ["root", "fork", "@1", "axiom", "@0"]
    arities = {"root": 2, "fork": 2, "axiom": 0}
    assert subtree(program, 1, arities) == ["fork", "@1", "axiom"]
    assert subtree(program, 4, arities) == ["@0"]
    with pytest.raises(ValueError):
        subtree(program[:-1], 0, arities)
