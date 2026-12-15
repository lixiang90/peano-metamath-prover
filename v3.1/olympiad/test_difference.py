import json
import pytest
from .audit import audited
from .difference import statement, VARS, DV, read_symmetry
from .discover import search
from .positive import delta, simple, witness
from .book import N, eq, mul, succ
from .theory import Theory, library
from .test_proof import EVIDENCE


def test_public_divisor_reduction():
    folder = EVIDENCE / "imo2007p5"
    result = audited(folder, "o31_divisor_square", statement(), VARS, DV)
    assert result["count"] == 55
    info = json.loads((folder / "interim.json").read_text("utf-8"))
    rows = read_symmetry()
    assert [list(t) for t in rows] == info["equation"]
    assert info["methods"]["model"]["first"] == list(search(rows, "exact")["center"])
    assert search(rows, "hand", limit=64)["center"] is None


def test_positive_search_constructs_a_contradiction():
    b = library().start(["a", "b"])
    a, c = N("a"), N("b")
    # If a=c and a²=c²+1, a combination with multipliers a and c can close.
    # Here a*c is used instead to need only one monomial.
    h = b.hyp(eq(a, c))
    k = b.hyp(eq(mul(a, a), succ(mul(a, c))))
    assert not simple([delta(k.formula)])
    w = simple([delta(p.formula) for p in (h, k)])
    assert len(w) == 2
    t = Theory(b)
    eqn, bad = witness(t, [h, k], w)
    assert bad.formula.args[0] == eqn.formula
    with pytest.raises(ValueError, match="no positive"):
        witness(t, [h, k], [(0, (), 1)])
