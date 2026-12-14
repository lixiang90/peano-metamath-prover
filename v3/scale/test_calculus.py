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


def test_overlap_rebuilds_used_hypotheses(pa):
    from v3.scale.data import identity
    from v3.scale.overlap import dimensions, familiar, project, subclaims

    types = {f"v{i}": "wff" for i in range(4)}
    facts = ["v1", "implies v1 v2", "implies v2 v0", "v3"]
    p, obs = problem(pa, "v0", facts, types)
    path = ["ax-mp", "ax-mp", "@0", "@1", "@2"]
    sub = project(["v2"], facts[:2], types)
    full = project(["v0"], facts[:3], types)
    dims = {dimensions(r) for r in (sub, full)}
    assert subclaims(p, obs, path, dims) == [
        ("internal", identity(sub)),
        ("used_context", identity(full)),
    ]
    assert subclaims(p, obs, path, set()) == []
    assert subclaims(p, obs, path[:-1], dims) is None
    assert identity(full) != identity(obs)
    assert familiar(["implies", "v1", "v0"], types) == familiar(
        ["implies", "v2", "v3"], types
    )
    assert familiar(["implies", "v0", "v0"], types) != familiar(
        ["implies", "v0", "v3"], types
    )
    assert project(["=", "scale-dummy-1", "scale-dummy-1"], [], types)[
        "variable_types"
    ] == {"scale-dummy-1": "var"}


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


def test_redundant_facts_only_hidden_from_policy(pa):
    from v3.scale.filter import prepare, restore
    from v3.scale.certify import exact_statement
    from v3.scale.compose import raw_statement

    p, obs = problem(pa, "v0", ["= 0 0", "v1", "implies v1 v0"])
    full, small, order, cost = prepare({"observation": obs}, p)
    assert len(full["observation"]["premises"]) == 3
    assert order == [1, 2, 0] and cost["checks"] >= cost["instances"] == 1
    assert small["observation"]["premises"] == ["v1", "implies v1 v0"]
    answer = {"program": ["ax-mp", "@0", "@1"]}
    restore({"results": {"solver": answer}}, order, 1)
    assert p.replay(answer["program"])
    assert exact_statement(raw_statement(obs), obs)
    assert not exact_statement(raw_statement(obs), full["observation"])


def test_prune_by_remaining_expansions(pa):
    p, _ = problem(pa, "v0", ["v1", "implies v1 v0"])
    f = Frontier(p, STRATEGIES["feasible"], (3, 100))
    f.expand([("ax-mp", 0.0)])
    assert f.live
    f.expanded += 1  # A competing branch used the last spare expansion.
    assert not f.live and not f.result()["won"]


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


def test_flexible_sibling_order(pa):
    from v3.scale.hand import Buckets, Lookahead

    p, _ = problem(pa, "v0", ["v1", "implies v1 v0"])
    solver = Lookahead(p, Buckets(p.lib), (24, 16000), "focus")
    result = solver.result()
    assert result["won"] and result["expanded"] <= 24 and result["work"] <= 16000
    solved = p.replay(result["program"])
    assert solved[1] == 1 and solved[0][0].rule == "ax-mp"


def test_structured_first_restores_order(pa):
    from v3.scale.ordering import rearrange

    lib = Library(Index(pa[0].database, []), major=True)
    assert lib.order["ax-mp"] == (1, 0)
    direct, _ = problem(pa, "v0", ["v1", "implies v1 v0"])
    major = Problem(lib, direct.target)
    path = ["ax-mp", "@0", "@1"]
    swapped = rearrange(path, lib.order)
    assert swapped == ["ax-mp", "@1", "@0"]
    assert major.replay(swapped) == direct.replay(path)
    deep = ["ax-mp", "ax-mp", "@1", "@2", "ax-mp", "@3", "@0"]
    assert lib.original(rearrange(deep, lib.order)) == deep
    solver = Frontier(major, STRATEGIES["greedy"], (3, 6))
    for t in swapped:
        solver.expand([(t, 0.0)])
    assert solver.result()["program"] == path


def test_synthetic_composition_replays(pa):
    from v3.scale.compose import Composer, Target, distinct, raw_statement

    assert distinct([(1, 2)], {1: ("not", 3), 2: 3}) is None
    assert distinct([(1, 2)], {1: ("not", 3)}) == {(2, 3)}
    parser, lib, db = pa
    gen = Composer(lib, Random(713))
    ids = set()
    cert = Certificates(db)
    claims = []
    for _ in range(60):
        result = gen.draw(Target(4, 17), parser, None, ids)
        if not result:
            continue
        q, p, (actions, depth, _) = result
        assert depth >= 4 and len(q["steps"]) <= 17
        assert public_key(raw_statement(q["observation"])) == q["id"]
        key = cert.submit(with_dummies(p.target, actions), actions, db.rules)
        claims.append(("reuse_" + key, q["id"]))
        if len(claims) >= 4:
            break
    assert len(claims) >= 2
    batch = TokenDatabase.from_text(
        "\n".join([db.source.isolated_source(), *cert.fragments.values()])
    )
    for name, key in claims:
        assert public_key(batch.assertions[name]) == key
