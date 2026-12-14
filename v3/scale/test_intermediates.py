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
