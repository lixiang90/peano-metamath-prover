from pathlib import Path
import pytest

from .audit import audited, check_claim
from .book import N, ZERO, ONE, eq, add, mul, nat
from .eliminate import coprime_claim, public_example, prove_coprime, matrix, search
from .ring import numeral, Normalize
from .theory import library


EVIDENCE = Path(__file__).resolve().parents[1] / "evidence"


def test_public_target_and_exact_weights():
    x, a, c = public_example()
    table = matrix([a, c], ONE)
    assert table.tolist() == [[4, 21], [3, 14], [1, 0]]
    assert search(table, "exact") == ((-2, 3), 1)
    assert search(table, "size") == ((-2, 3), 50)
    assert search(table, "size", 49) == (None, 49)
    goal = coprime_claim(x, a, c)
    label = "o31_coprime_result_0"
    info = audited(EVIDENCE / "imo1959p1", label, goal, ["x0"], [])
    assert info["count"] == 48
    data = (EVIDENCE / "imo1959p1/proofs.mm").read_bytes()
    for bad in (
        data.replace(b"$p", b"$a", 1),
        b"$e |- phi $.\n" + data,
        data.replace(label.encode(), b"o31_other"),
        data.replace(str(goal).encode(), b"= 0 0"),
    ):
        with pytest.raises(ValueError):
            check_claim(bad, label, goal, ["x0"], [])


def test_elimination_rebuild_and_invalid_proposals(tmp_path):
    book = library()
    b = book.start(["x0"])
    h = b.hyp(eq(N("x0"), ZERO))
    with pytest.raises(ValueError, match="eigenvariable"):
        b.forall_intro(N("x0"), h)
    with pytest.raises(ValueError, match="open proof"):
        b.lower(h)
    with pytest.raises(ValueError):
        b.ax("df-divides", dict(a=N("x0"), b=ZERO, x0=N("x0")))
    r = Normalize(b)
    for i, j in ((0, 1), (1, 2), (2, 2), (3, 7), (15, 17), (31, 32), (50, 73)):
        assert r.product(i, j).formula == eq(
            mul(numeral(i), numeral(j)), numeral(i * j)
        )
        assert r.sum(i, j).formula == eq(add(numeral(i), numeral(j)), numeral(i + j))
    assert r.prove(nat(21), numeral(21)).formula == eq(nat(21), numeral(21))
    with pytest.raises(ValueError, match="not a polynomial identity"):
        prove_coprime(book, *public_example(), (-2, 2))
    prove_coprime(book, *public_example(), (-2, 3), "coprime_result_0")
    data = book.write(tmp_path / "proofs.mm").read_bytes()
    assert data == (EVIDENCE / "imo1959p1/proofs.mm").read_bytes()
