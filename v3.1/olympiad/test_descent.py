import pytest

from .audit import audited
from .book import mul, add, ONE
from .descent import core, bounded, general, public_claim, statement, VARS, DV
from .test_proof import EVIDENCE
from .theory import library


def test_descent_replay_and_refuse_shifted_root(tmp_path):
    folder = EVIDENCE / "imo1988p6"
    info = audited(folder, "o31_quotient_square", statement(), VARS, DV)
    assert info["count"] == 53
    book = library()
    with pytest.raises(ValueError, match="not a polynomial identity"):
        core(book, lambda y, q, r: add(mul(q, y), ONE))
    general(bounded(core(book, lambda y, q, r: mul(q, y))))
    result = public_claim(book)
    assert result == statement()
    assert (
        book.write(tmp_path / "test.mm").read_bytes()
        == (folder / "proofs.mm").read_bytes()
    )
