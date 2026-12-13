from pathlib import Path
from time import perf_counter

import pytest
from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq, replace
from pa_prover_v21.strategy import Session
from v3.research.induction import SOURCE
from v3.boundary.equations import Equations
from v3.boundary.panel import frozen_panel, panel
from v3.boundary.polynomials import identity, polynomial
from v3.boundary.recheck import contract
from v3.boundary.witness import WitnessBuilder, candidates, cases


@pytest.fixture(scope="module")
def db():
    return parse(SOURCE)


def test_frozen_targets_are_recoverable_and_classified_exactly(db):
    frozen = frozen_panel(Path(__file__).with_name("results.json"), db)
    assert len({c.name for c in frozen}) == 36
    for case in [*frozen, *panel()]:
        target = case.theorem()
        assert not target.hypotheses
        assert identity(case.goal, db, target.variable_types)
    x = N("x0")
    assert not identity(eq(N("*", x, x), x), db, {"x0": "var"})


def test_commutativity_intervention_reaches_both_independently_proved_laws(db):
    case = next(c for c in panel() if c.name == "add_comm")
    for names in [(), ("zero_add",), ("succ_add",), ("zero_add", "succ_add")]:
        e = Equations(Session(db, case.theorem()).b, perf_counter() + 60)
        p = e.prove(case.goal, names)
        if len(names) == 2:
            assert p.formula == case.goal and not p.assumptions
            assert e.used_laws(p) == ["succ_add", "zero_add"]
        else:
            assert p is None


def test_witness_requires_three_extra_constructors_and_correct_body(db):
    target = list(cases())[-1]
    var, body = target.conclusion.args[0].args
    for cost, term in candidates(body, var, target.variable_types, 3):
        left, right = replace(body, var, term).args
        if polynomial(left, target.variable_types) == polynomial(right, target.variable_types):
            break
    else:
        pytest.fail("witness grammar did not reach the solution")
    assert cost == 3 and str(term) == "S S S x0"
    b = WitnessBuilder(db, target.variable_types, target.d_constraints)
    with pytest.raises(ValueError, match="instantiated existential body"):
        b.exists_intro(var, body, term, b.refl(var))


def test_replay_rejects_a_stronger_public_disjointness_requirement():
    target = next(c for c in panel() if c.name == "add_comm").theorem()
    fragment = f"${{\n${{\nv21_result $p {target.conclusion} $= example $.\n$}}\n$}}\n".encode()
    contract(fragment, target)
    contract(fragment.replace(b"\n", b"\r\n"), target)
    with pytest.raises(ValueError, match="distinct-variable"):
        contract(fragment.replace(b"\n", b"\n$d x0 x1 $.\n", 1), target)
