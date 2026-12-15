import pytest
from .book import N, div, mul, imp, lt, ZERO
from .difference import discover, statement, VARS
from .lifts import Lift, candidates, extract, seek
from .euclid import congruence, prime, prime_product
from .theory import library


def test_discover_gap_without_answer():
    for m in (2, 3, 4, 5):
        step, rows, log = discover(m)
        a, b = map(N, "ab")
        assert step.instantiate(VARS[:2], (a, b)) == (b, a, a, b)
        assert log[-1]["accepted"] and (-m, 1, 1, 1, 0) in rows
        claim = statement(m).args[1].args[1].args[1].args[0]
        with pytest.raises(ValueError, match="budget"):
            seek(claim, tuple(map(N, VARS)), 0)
        u, v, e = extract(claim)
        assert e == 2
        with pytest.raises(ValueError, match="invalid"):
            Lift(step.a, step.b, {}).check(u, v)


def test_cubic_reductions_and_direct_check():
    u = {("m", "n"): 1, (): -1}
    v = {("n",) * 3: 1, (): 1}
    data = list(candidates(u, v, 3))
    assert any(t.r == {("n", "n"): 1, ("m",): 1} for t in data)
    assert any(t.r == {("m", "m"): 1, ("n",): 1} for t in data)
    assert any(t.r == {("m",) * 3: 1, (): 1} for t in data)
    for t in data:
        t.check(u, v)


def test_prime_rule_has_all_side_conditions():
    b = prime_product(congruence(library()))
    p, a, y = map(N, "abc")
    assert b.entries["primeProduct"].formula == imp(
        prime(p), imp(lt(ZERO, a), imp(lt(a, p), imp(div(p, mul(a, y)), div(p, y))))
    )
