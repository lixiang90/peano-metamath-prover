from unittest.mock import patch

import pytest
from v3.reuse.assets import checksum
from v3.rewrites.exhibits import limits
from v3.rewrites.product_report import Keys, summarize
from v3.rewrites.terms import Question


def test_keys_and_shared_exclusions(tmp_path):
    q = Question("equal", "**abc", "*a*bc")
    other = Question("equal", "*ab", "*ba")
    k = q.key()
    f = tmp_path / "keys.bin"
    f.write_bytes(bytes.fromhex(k))
    binary = Keys(f, checksum(f), 1)
    assert k in binary and other.key() not in binary
    assert Question("equal", "*m*ln", "**mln").key() in binary
    rows = [
        dict(
            intermediate="+" + item.start + "a",
            subgoal="+" + item.target + "a",
            proof=i == 1,
            expanded=1,
            overhead=0,
        )
        for i, item in enumerate((q, other))
    ]
    excluded = set()
    r = summarize(rows, {"view": binary}, excluded)
    assert excluded == {0} and r["without_any"] == r["solved_without_any"] == 1
    assert r["matches"]["view"] == dict(products=1, problems=1, solved_with_match=0)
    with pytest.raises(ValueError):
        Keys(f, "0" * 64, 1)


def test_width_bound_checks_reference(tmp_path):
    from v3.rewrites.generate import public
    from v3.rewrites.terms import advance
    from v3.rewrites.algebra import combine

    t = combine("*", list("abcd" * 6))
    q = Question("square", advance("*" + t + t, 11))
    assert len(q.start) == 95 and q.replay([11]) == "*" + t + t
    r = dict(public(q), path=[11], leaves=48)
    ref = dict(id=q.key(), results=dict(reference=dict(path=[11], proof="checked")))
    p = tmp_path / "data/limitTest.public.jsonl"
    p.parent.mkdir()
    p.write_bytes(b"example")
    plan = tmp_path / "runs/reference_limitTest/plan.json"
    plan.parent.mkdir(parents=True)
    plan.write_text('{"public":"' + checksum(p) + '"}')
    with patch("v3.rewrites.exhibits.approved", return_value=[ref]):
        rows, _ = limits(tmp_path, "limitTest", [r], {})
        assert rows[0]["limit"] <= 1
        for extra in [dict(leaves=47), dict(required={}), dict(path=[1])]:
            with pytest.raises(ValueError):
                limits(tmp_path, "limitTest", [dict(r, **extra)], {})
