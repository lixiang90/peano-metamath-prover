"""Infix parsing preserves the submitted goal, including order of division."""

from pathlib import Path

import pytest
from v3.generic.transfer import read

from v3.rewrites.algebra import witness
from v3.rewrites.generate import public
from v3.rewrites.solve import parse_goal, trace
from v3.rewrites.terms import pretty


def test_input_and_replay():
    for s, code, dest in [
        ("x + y = y+x", 0, "(y+x)"),
        ("x | x*y+x*z", 7, "(x*(y+z))"),
        ("even(x*y+y*x)", 41, "((x*y)+(x*y))"),
        ("square(x*y+x*y)", None, None),
    ]:
        q, names = parse_goal(s)
        if code is None:
            with pytest.raises(ValueError):
                witness(q)
        else:
            assert trace(q, names, [code])[-1]["term"] == dest
            with pytest.raises(ValueError):
                trace(q, names, [])
    q, _ = parse_goal("square((a+b)^2)")
    assert q.done(q.start)
    assert parse_goal("2*(a*b)=(a*b)+(a*b)")[0].start == "+*ab*ab"
    assert parse_goal("(x+y)^2=x*x+2*(x*y)+y*y")[0].start == "*+ab+ab"
    assert parse_goal("z+b=b+z")[1] == {"z": "a", "b": "b"}


@pytest.mark.parametrize(
    "s",
    [
        "x-1=y",
        "a=0",
        "u=v=w",
        "a|b=c",
        "x**50=x",
        "x^0=x",
        "(x^20)^20=y",
        "even(__import__('os'))",
        "x=exec(x)",
        "square(xx)",
        "x+y=3",
        "x**y=z",
        " ",
    ],
)
def test_reject_invalid(s):
    with pytest.raises(ValueError):
        parse_goal(s)


def test_round_trip_published_problem():
    ex = read(Path(__file__).with_name("exhibits.json"))["theorems"][
        "minimumTest_equal"
    ]
    raw = ex["public"]
    q, names = parse_goal(pretty(raw["start"]) + "=" + pretty(raw["target"]))
    assert public(q) == raw
    steps = trace(q, names, ex["path"])
    assert len(steps) == 56 and steps[-1]["term"] == pretty(raw["target"])


@pytest.mark.parametrize(
    "profile,artifact,expected,control,cap",
    [
        ("long", "extend_exhibit", "farPair/last", "moving", 128),
        ("square", "root_exhibit", "factorPaired/last", "similarFactor", 96),
    ],
)
def test_replay_locked_profiles(profile, artifact, expected, control, cap):
    from v3.rewrites.solve import configuration

    (case,) = read(Path(__file__).with_name(artifact + ".json"))["theorems"].values()
    raw = case["public"]
    start = pretty(raw["start"])
    text = (
        f"square({start})"
        if profile == "square"
        else start + "=" + pretty(raw["target"])
    )
    q, names = parse_goal(text)
    lock, role, method, baseline, budget = configuration(q, profile, None)
    assert public(q) == raw
    assert lock["spec"]["weights"][role] == expected
    assert case["policy"] == f"{role}.{method}"
    assert baseline == control and budget == case["cap"] == cap
    assert len(trace(q, names, case["path"])) == len(case["path"]) + 1
    assert configuration(q, profile, 7)[-1] == 7


def test_check_solver_profile():
    from v3.rewrites.solve import configuration, solve_one

    q = parse_goal("a=a")[0]
    assert configuration(q, "standard", None)[1:] == ("model", "parts", "moving", 64)
    answers, ranked = solve_one(q, "parts", "moving", 64, None)
    assert not ranked and answers["results"]["parts"]["path"] == []
    for problem, profile, cap in [
        ("a=a", "missing", None),
        ("a=a", "square", None),
        ("square((a+b)^2)", "square", None),
        ("even(a+a)", "long", None),
        ("a=a", "long", 0),
        ("a=a", "standard", 4097),
        ("a=b", "long", None),
    ]:
        with pytest.raises(ValueError):
            configuration(parse_goal(problem)[0], profile, cap)
