"""Test coefficient calculations and the PA proof object independently."""

from copy import deepcopy
from dataclasses import replace
from math import factorial, gcd
from pathlib import Path

import pytest
from metamath_generator.parser import parse
from pa_prover_v21.kernel import N
from v3.depth.panel import add, mul
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE
from v3.rewrites.proof import compiler
from .compact import Compact, prove_pair
from .differences import (
    Goal,
    X,
    derive,
    discover,
    example,
    import_algebra,
    plan,
    statement,
)
from .induction import ONE, ZERO
from .polynomial import Normalizer, coefficients, difference, horner

HERE = Path(__file__).parent


def value(poly, x):
    return sum(c * x**i for i, c in enumerate(poly))


def test_general_difference_search():
    for kind in ("power", "product"):
        for degree in range(2, 14):
            t, carry = example(kind, degree)
            rows = discover(t, carry)
            polynomial = coefficients(t, X)
            direct = gcd(
                *(value(polynomial, n) - n * carry for n in range(1, degree + 2))
            )
            assert rows[0].target.modulus == direct
            if kind == "product":
                assert direct == factorial(degree)
            for i, row in enumerate(rows):
                assert row.auxiliary == (
                    rows[i + 1].target if i + 1 < len(rows) else None
                )
                p = row.target.polynomial
                m = row.target.modulus
                assert len(row.quotient) < len(p)
                for n in range(9):
                    delta = value(p, n + 1) - value(p, n)
                    assert delta == value(difference(p), n)
                    assert (
                        delta - int(row.target.carry)
                        == row.factor * value(row.quotient, n) + m * row.shift
                    )
                    assert value(p, n) % m == (n * row.target.carry) % m
    assert [s.target.modulus for s in discover(*example("power", 5))] == [30, 6, 3]
    for goal in [Goal((0, 0, 1), 4, False), Goal((2, 3), 3), Goal((0, 1), 1)]:
        with pytest.raises(ValueError):
            plan(goal)
    with pytest.raises(ValueError):
        discover(*example("power", 5), modulus=60)
    with pytest.raises(ValueError):
        discover(*example("power", 2), modulus=4)


def test_evidence_checks_and_wrong_goals(tmp_path):
    t, carry = example("power", 3)
    steps = discover(t, carry)
    target = statement("trial", steps[0].target, t)
    db = parse(SOURCE)
    prove_pair(db, tmp_path)
    b = Compact(db, target.variable_types, target.d_constraints)
    manifest = read(HERE / "atoms.json")
    broken = deepcopy(manifest)
    broken["lemmas"]["times"]["path"] = []
    with pytest.raises(ValueError):
        invalid = Compact(parse(SOURCE), target.variable_types, target.d_constraints)
        import_algebra(invalid, compiler(), broken)
    lemmas = import_algebra(b, compiler(), manifest)
    calc = Normalizer(b, X, lemmas)
    calc.prove_equal(add(mul(X, ZERO), ONE), ONE)
    calc.prove_equal(mul(X, add(ONE, X)), add(mul(X, X), X))
    calc.prove_equal(N("S", X), add(ONE, X))
    with pytest.raises(ValueError, match="unequal"):
        calc.prove_equal(X, add(ONE, X))
    other = steps[-1]
    expr = horner(X, other.target.polynomial)
    with pytest.raises(ValueError):
        derive(b, lemmas, replace(other, quotient=(77,)), expr, None)
    proof, _ = derive(b, lemmas, other, expr, None)
    result, _ = derive(b, lemmas, steps[0], t, proof)
    assert not result.assumptions and result.formula == target.conclusion.args[0]

    from v3.boundary.recheck import contract
    from v3.fermat.compressed import export

    file = tmp_path / "proof.mm"
    assert export(b, result, target, file) > 0
    contract(file.read_bytes(), target)
    assert b"$= (" in file.read_bytes() and b"Z" in file.read_bytes()
    with pytest.raises(ValueError):
        export(b, proof, target, file)
    with pytest.raises(ValueError):
        export(b, b.hyp(result.formula), target, file)


def test_compressed_steps():
    from v3.fermat.compressed import Graph, number

    assert [number(k) for k in (1, 20, 21, 120, 121, 620, 621)] == [
        "A",
        "T",
        "UA",
        "YT",
        "UUA",
        "YYT",
        "UUUA",
    ]
    with pytest.raises(ValueError):
        number(0)
    g = Graph()
    x = g.add(["f"])[0]
    y = g.add([x, "succ"])[0]
    assert y == g.add([x, "succ"])[0]
    z = g.add([y, y, "both"])[0]
    assert g.serialize(z, ["f"]) == "( both succ )\nACZDB"
    with pytest.raises(ValueError):
        g.add([99, "missing"])


def test_deep_shared_compressed_proof(tmp_path):
    from v3.boundary.recheck import contract
    from v3.depth.divisibility import theorem
    from .compressed import export

    b = Compact(parse(SOURCE), {"x0": "var"})
    p = b.refl(X)
    same = b.identity(p.formula)
    target = theorem("deep", [], p.formula, b.types)
    for _ in range(13000):
        p = b.mp(p, same)
    path = tmp_path / "deep.mm"
    assert export(b, p, target, path) == 13006
    contract(path.read_bytes(), target)
    p.parents = (p, same)
    with pytest.raises(ValueError, match="cyclic"):
        export(b, p, target, path)
