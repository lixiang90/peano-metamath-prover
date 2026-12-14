"""Regression tests for typed proof programs, scope and search accounting."""

from random import Random
from types import SimpleNamespace

import pytest

from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from v3.generic.trace import public_key
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import SOURCE
from v3.reuse.certify import Certificates
from v3.reuse.search import Index
from v3.rounds.data import public_state
from v3.scale.calculus import Library, Problem, resolve, with_dummies
from v3.scale.permutation import permute, remap, reorder
from v3.scale.search import Frontier, STRATEGIES


@pytest.fixture(scope="module")
def pa():
    parser = MetamathParser()
    parser.database = parse(SOURCE)
    lib = Library(Index(parser.database, []))
    src = TokenDatabase.from_file(SOURCE)
    return (
        parser,
        lib,
        SimpleNamespace(db=parser.database, source=src, rules={}, includes=[]),
    )


def problem(pa, goal, assumptions, types=None, d=()):
    parser, lib, _ = pa
    types = types or {"v0": "wff", "v1": "wff"}
    obs = {
        "premises": assumptions,
        "goal": goal,
        "variable_types": types,
        "disjoints": list(d),
        "proved_intermediates": [],
    }
    return Problem(lib, public_state(obs, parser, "theorem")), obs


def test_unification(pa):
    p, _ = problem(pa, "v0", ["v1", "implies v1 v0"])
    t = {1: "term", 2: "var", 3: "BINPRED", 4: "wff"}
    env = {}
    assert p.unify(1, 2, env, t) and resolve(1, env) == 2
    assert not p.unify(1, "0", env, t)
    assert not p.unify(1, ("S", 1), {}, t)
    assert not p.unify(4, ("not", 4), {}, t)
    assert not p.unify(3, "not", {}, t)
    assert p.unify((3, "0", "0"), ("=", "0", "0"), env, t)
    assert env[3] == "="
    assert not p.unify("v0", "v1", {}, t)


def test_program_and_permutation(pa):
    p, obs = problem(pa, "v0", ["v1", "implies v1 v0"])
    proof = ["ax-mp", "@0", "@1"]
    assert not p.replay(proof[:-1])
    assert not p.replay(proof + ["@0"])
    assert not p.replay(["ax-mp", "@1", "@0"])
    assert not p.replay(["ug-g11"])
    a, depth, mid = p.replay(proof)
    assert [t.rule for t in a] == ["ax-mp"] and depth == 1 and not mid
    reversed_obs = permute(obs, [1, 0])
    assert reversed_obs["premises"] == ["implies v1 v0", "v1"]
    for seed in range(12):
        x = reorder({"observation": obs, "steps": proof}, Random(seed))
        q = Problem(pa[1], public_state(x["observation"], pa[0], "shuffled"))
        assert q.replay(x["steps"])[0] == a
    assert remap(proof, [1, 0]) == ["ax-mp", "@1", "@0"]


def test_distinct(pa):
    types = {"v0": "var", "v1": "wff", "v2": "wff"}
    p, _ = problem(pa, "implies v1 forall v0 v2", ["implies v1 v2"], types)
    assert not p.replay(["alpha_2", "@0"])
    q, _ = problem(
        pa, "implies v1 forall v0 v2", ["implies v1 v2"], types, [("v0", "v1")]
    )
    assert q.replay(["alpha_2", "@0"])
    r, _ = problem(pa, "implies = v0 v0 forall v0 v2", ["implies = v0 v0 v2"], types)
    assert not r.replay(["alpha_2", "@0"])


def test_optional_variable_keeps_statement(pa):
    # A dummy can appear in an instance of a closed axiom without becoming
    # a mandatory variable, an essential hypothesis or a new axiom.
    p, obs = problem(pa, "v0", ["v0"], {"v0": "wff"})
    from neural_prover.environment import Tactic
    from metamath_generator.model import Node

    actions = (Tactic.create("anything", {"x": Node("scale-dummy-0")}),)
    full = with_dummies(p.target, actions)
    assert full.variable_types == {"v0": "wff", "scale-dummy-0": "var"}
    assert full.d_constraints == {("scale-dummy-0", "v0")}
    assert full.hypotheses == p.target.hypotheses and not p.target.d_constraints
    cert = Certificates(pa[2])
    proof = cert.submit(full, (Tactic.create("<ASSUMPTION>"),), [])
    tokens = TokenDatabase.from_text(
        pa[2].source.isolated_source() + "\n" + cert.fragments[proof]
    )
    assert public_key(tokens.assertions["reuse_" + proof]) == auxiliary_key(obs, "v0")


def test_budget(pa):
    p, _ = problem(pa, "v0", ["v1", "implies v1 v0"])
    policy = STRATEGIES["greedy"]
    f = Frontier(p, policy, (3, 6))
    for t in ["ax-mp", "@0", "@1"]:
        f.expand([(t, 0.0)])
    result = f.result()
    assert result["won"] and result["work"] == 6 and result["expanded"] == 3
    for cap in [(2, 6), (3, 5)]:
        f = Frontier(p, policy, cap)
        for t in ["ax-mp", "@0", "@1"]:
            if f.live:
                f.expand([(t, 0.0)])
        assert not f.result()["won"]
