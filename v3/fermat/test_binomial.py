"""Check mixed differences numerically, then compile a two-variable PA proof."""

from math import gcd
from pathlib import Path

import pytest

from metamath_generator.parser import parse
from v3.boundary.recheck import contract
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE
from v3.rewrites.proof import compiler

from .binomial import (
    Bivariate,
    X,
    Z,
    derive_target,
    divide,
    import_algebra,
    mixed,
    modulus,
    split,
    target,
    vector,
)
from .boundaries import build
from .compact import Compact, prove_pair
from .compressed import export

HERE = Path(__file__).parent


def evaluate(a, x, z):
    return sum(
        c * x**i * z**j for i, p in enumerate(a) for j, c in enumerate(vector(p))
    )


def test_nested_mixed_differences():
    for n in range(2, 14):
        a = mixed(n)
        m = modulus(a)
        expected = 0
        for x in range(n + 1):
            for z in range(n + 1):
                v = (x + z) ** n - x**n - z**n
                assert evaluate(a, x, z) == v
                expected = gcd(expected, v)
        assert m == expected
        while True:
            border, c, r = split(a, m)
            assert c > 0 and m % c == 0 and len(r) < len(a)
            for z in range(8):
                edge = sum(v * z**i for i, v in enumerate(border))
                assert edge % m == 0
                for x in range(8):
                    step = evaluate(a, x + 1, z) - evaluate(a, x, z)
                    assert step == edge + c * evaluate(r, x, z)
                    assert evaluate(r, x, z) % (m // c) == 0
            if c == m:
                break
            a, m = r, m // c
    assert modulus(mixed(13)) == 2730
    with pytest.raises(ValueError):
        split(mixed(5), 60)
    with pytest.raises(ValueError):
        divide(mixed(5), 2)
    with pytest.raises(ValueError):
        split((0, 2), 2)


@pytest.mark.parametrize("staged", [False, True])
def test_boundaries_are_proved_and_goal_is_closed(tmp_path, staged):
    db = parse(SOURCE)
    prove_pair(db, tmp_path)
    t = target(3, 6)
    b = Compact(db, t.variable_types, t.d_constraints)
    lemmas = import_algebra(b, compiler(), read(HERE / "atoms.json"))
    calc = Bivariate(b, X, Z, lemmas)
    with pytest.raises(ValueError, match="unequal"):
        calc.prove_equal(X, Z)
    table = None
    if staged:
        table, chunks, info = build(tmp_path, db, lemmas, mixed(3), 6, split)
        assert len(info) == len(chunks) > 0 and all(b"$p" in chunk for chunk in chunks)
    history = []
    result = derive_target(b, lemmas, 3, 6, history, table)
    assert result.formula == t.conclusion.args[0] and not result.assumptions
    assert bool(history[0].get("proved_as")) == staged
    path = tmp_path / "mixed.mm"
    assert export(b, result, t, path) > 0
    contract(path.read_bytes(), t)
    with pytest.raises(ValueError):
        export(b, result, target(3, 12), path)
