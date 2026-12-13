from pathlib import Path
from types import SimpleNamespace

import pytest

from metamath_generator.token_mm import TokenDatabase
from v3.bridges.control import automatic
from v3.bridges.generator import POLICIES, RULES, outside, sampler
from v3.bridges.harvest import Harvest
from v3.bridges.search import chunk, setup, verify_results
from v3.extraction.extract import K2, build
from v3.extraction.study import generate, sampler as reference
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import records
from v3.rounds.data import public_state


@pytest.fixture(scope="module")
def pa(tmp_path_factory):
    folder = tmp_path_factory.mktemp("connections") / "pa"
    build(folder)
    return folder


def test_original_is_paired(pa):
    g = sampler(pa, "staged", 11003)
    old = reference(pa, RULES, 11003)
    assert g.generate(70) == old.generate(70)
    assert g.stats == old.stats
    assert not g.buckets


@pytest.mark.parametrize("arm", list(POLICIES))
def test_premise_accounting(pa, arm):
    g = sampler(pa, arm, 12007)
    rows = g.generate(52)
    assert rows and g.stats["attempts"] == 52
    for item in rows:
        a = item.assertion
        link = g.links[a.label]
        assert link["inherited"] + link["new"] == len(a.essential) <= POLICIES[arm].limit
        assert link["arity"] == link["reserved"] + link["missed"] + link["matched"]
        assert not link["fork"] or link["distinct_parents"]
        if link["filled"]:
            assert link["distinct_parents"] and link["arity"] == link["matched"]
        if g.policy.mode != "original":
            assert link["reserved"] == 0
    if arm in ("indexed", "balanced"):
        assert g.buckets
        for (typ, head), entries in g.buckets.items():
            assert all(r.expression[0] == typ and (head is None or r.expression[1] == head) for r in entries)


def test_real_forks_and_shared_ancestors(pa):
    g = sampler(pa, "balanced", 1)
    g.history = {"a": set(), "b": {"a"}, "c": {"a"}}
    g.rule_depths = {n: 2 for n in g.history}

    def paths(x, y, same=False):
        return {
            0: SimpleNamespace(proof=(x,), expression=("|-", "X")),
            1: SimpleNamespace(proof=(y,), expression=("|-", "X" if same else "Y")),
        }

    assert not g._independent(paths("a", "b"))
    assert not g._independent(paths("b", "b"))
    assert not g._independent(paths("b", "c", True))
    assert g._independent(paths("b", "c"))
    g.rule_depths["b"] = 1
    assert not g._independent(paths("b", "c"))


def test_no_copy_or_private_variables():
    public = [("|-", "and", "P", "Q"), ("|-", "R")]
    vs = {"P", "Q", "R", "S"}
    assert not outside(("|-", "P"), public, vs)
    assert not outside(("|-", "R"), public, vs)
    assert not outside(("|-", "implies", "P", "S"), public, vs)
    assert outside(("|-", "implies", "P", "R"), public, vs)


def test_certified_extra_cuts(pa):
    g = sampler(pa, "balanced", 12011)
    hook = Harvest(pa, g.variables)
    generate((pa, "balanced", 12011, 120, None), generator=g, rule_arm=RULES, refine_cut=hook)
    d = pa / "balanced" / "12011"
    db = TokenDatabase.from_file(d / "generated.mm")
    assert hook.extra
    for name in hook.extra:
        t, sub = db.assertions[name], db.assertions[name + "-cut"]
        assert not hook.one.check(t) and not hook.one.check(sub)
        assert [h.expression for h in t.essential] == [h.expression for h in sub.essential]
        assert sub.disjoints <= t.disjoints and sub.variable_types.items() <= t.variable_types.items()
    assert read(d / "run.json")["verification"] == "internal"


@pytest.mark.parametrize("solver", ["expanded", "original"])
def test_reproduce_a_real_rescue(pa, solver):
    # Hold out the proof. Only give the solver the published judgment and the proposed formula.
    q = next(
        q
        for q in records(Path(__file__).with_name("rescues.jsonl"))
        if q["phase"] == "confirmation"
        and q["family"] == "pa"
        and q["arm"] == "balanced"
        and q["seed"] == 12007
        and q["id"] == "ug-g72"
    )
    request = {k: q[k] for k in ("key", "problem", "observation", "hint")}
    rows, fragments = chunk((pa, solver, [request]))
    data, _, _ = setup(pa, solver)
    db = TokenDatabase.from_text(data.source.isolated_source() + "\n" + "\n".join(fragments.values()))
    verify_results(db, rows, [request])
    r = rows[0]
    assert r["strict"] and r["robust"] and len(r["controls"]) == 3
    assert r["reference"]["path"] == q["trials"][solver]["reference"]["path"]


def test_forward_control_eliminates_an_easy_reference(pa):
    _, parser, index = setup(pa, "expanded")
    obs = {
        "goal": "implies v0 v1",
        "premises": ["iff v0 v2", "implies v0 implies v2 v1"],
        "variable_types": {f"v{i}": "wff" for i in range(3)},
        "disjoints": [],
    }
    options = {
        (str(h.args[0]), where, name) for h, where, name in automatic(index, public_state(obs, parser, "q"))
    }
    assert ("implies v0 v2", "forward", "bi1") in options


def test_public_challenge_is_blind_and_controlled(pa, tmp_path):
    folder = Path(__file__).parent
    k2 = tmp_path / "k2"
    build(k2, K2)
    qs = records(folder / "questions.jsonl")
    answers = records(folder / "answers.jsonl")
    assert len({q["id"] for q in qs}) == len(qs) == 45
    for question, answer in zip(qs, answers, strict=True):
        assert set(question) == {"id", "observation"}
        obs = question["observation"]
        assert not obs["proved_intermediates"] and set(obs) == {
            "goal",
            "premises",
            "variable_types",
            "disjoints",
            "proved_intermediates",
        }
        assert question["id"] == answer["id"] == auxiliary_key(obs, obs["goal"])
        assert answer["certificate"]["consumed"]
        _, parser, index = setup(pa if answer["family"] == "pa" else k2, "expanded")
        t = public_state(obs, parser, answer["id"])
        options = {str(h.args[0]) for h, _, _ in automatic(index, t)}
        assert len(options) == answer["automatic_options"] and answer["formula"] not in options
