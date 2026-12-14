"""Check the programs, PA endpoints and metalevel arithmetic separately."""

from pathlib import Path

import pytest
from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq
from v3.depth.panel import add, mul
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE
from v3.rewrites.proof import compiler, derive, goal
from v3.rewrites.terms import Question
from .binary import Binary, literal
from .compact import Compact, prove_pair
from .horner import increment
from .induction import ONE, claim, induction, nat, power
from .questions import equations
from .rows import equations as rows


HERE = Path(__file__).parent


def number(t):
    if t.op == "0":
        return 0
    if t.op == "S":
        return 1 + number(t.args[0])
    a, b = map(number, t.args)
    return a + b if t.op == "+" else a * b


def test_coefficient_divisibility_and_full_statement():
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23):
        coeffs = increment(p)
        assert len(coeffs) == p - 1
        for n in (0, 1, 3, 7):
            h = sum(k * n**i for i, k in enumerate(coeffs, 1))
            assert (n + 1) ** p == n**p + 1 + p * h
        x, y = map(N, ("x0", "x1"))
        body = eq(power(x, p), add(x, mul(nat(p), y)))
        target = claim(p)
        assert target.conclusion == N("|-", N("forall", x, N("exists", y, body)))
        assert target.d_constraints == {("x0", "x1")}
        assert not target.hypotheses
    for p in (0, 1, 4, 6, 8, 9, 15, 25, 49):
        with pytest.raises(ValueError):
            claim(p)
        with pytest.raises(ValueError):
            increment(p)


def test_lemma_programs():
    for file, table in (("cube", equations()), ("pascal", rows())):
        manifest = read(HERE / (file + ".json"))
        for k, entry in manifest["lemmas"].items():
            q = Question("equal", entry["start"], entry["target"])
            if k != "associate":
                assert q == table[k]
            assert derive(q, entry["path"]).goal == goal(q)
            with pytest.raises(ValueError):
                derive(q, entry["path"][:-1])


def builder(folder, p):
    target = claim(p)
    db = parse(SOURCE)
    raw = prove_pair(db, folder)
    assert b"fermat_pair $p " in raw and b" $a " not in raw
    b = Compact(db, target.variable_types, target.d_constraints)
    cert = compiler()
    spec = read(HERE / "pascal.json")
    rules = {}
    for name, q in rows().items():
        entry = spec["lemmas"][name]
        rules[name] = b.import_path(cert, q, entry["path"])
        assert rules[name] == entry["proof"]
    return target, b, rules


def test_binary_evidence(tmp_path):
    _, b, rules = builder(tmp_path, 3)
    arithmetic = Binary(b, N("x0"), rules)
    for n in (1, 2, 3, 6, 17, 32, 121, 65535):
        assert number(literal(n)) == n
    for i, j in ((1, 1), (3, 4), (2, 7), (11, 13), (7, 21), (8, 8)):
        for proof, formula in [
            (arithmetic.plus(i, j), eq(add(literal(i), literal(j)), literal(i + j))),
            (arithmetic.times(i, j), eq(mul(literal(i), literal(j)), literal(i * j))),
        ]:
            assert not proof.assumptions and proof.formula == formula
    assert arithmetic.numeral(7).formula == eq(literal(7), nat(7))
    assert literal(1) == ONE


def test_closed_induction(tmp_path):
    target, b, rules = builder(tmp_path, 3)
    proof, h = induction(3, target, b, rules, "binary")
    assert proof.formula == target.conclusion.args[0] and not proof.assumptions
    assert h.op == "*"
    with pytest.raises(ValueError, match="capture"):
        b.formula_subst(target.conclusion.args[0].args[1], N("x0"), N("x1"), None)
