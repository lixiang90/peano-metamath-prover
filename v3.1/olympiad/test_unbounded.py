import json
import pytest

from .audit import audited
from .completion import datasets, complete, evaluation_filter, factors, convolve, search
from .test_proof import EVIDENCE
from .unbounded import statement, VARS, DV


def test_verified_unbounded_family():
    folder = EVIDENCE / "imo1969p1"
    report = audited(folder, "o31_unbounded", statement(), VARS, DV)
    assert report["count"] == 51
    data = json.loads((folder / "generated.json").read_text("utf-8"))
    s = data["search"]
    assert s["mode"] == "neural" and s["observed"] == [1, 0, 0, 0]
    assert s["methods"]["neural"]["tested"] == 2
    assert s["methods"]["neural"]["result"]["coefficient"] == 4
    assert search(s["observed"], 2, limit=1)["result"] is None
    assert search(s["observed"], 2, "wide", limit=1)["result"]["coefficient"] == 4


def test_specialization_filter_preserves_label():
    train, dev = datasets(333, 20, probe=12, augment=True)
    seen = set()
    for x, y in train + sum(dev.values(), []):
        for row, label in zip(x.tolist(), y.tolist(), strict=True):
            d, e = row[:2]
            prefix = tuple(row[2 : 2 + d + e])
            assert any(prefix[1:])
            assert prefix not in seen
            seen.add(prefix)
            p = (1, *label[:d])
            sol = complete(prefix, p)
            assert convolve(p, sol["right"])[:-1] == prefix
        p = tuple(p)
        bank = factors(d)
        for points in ((1, -1, 2, -2), (17, -17)):
            kept = evaluation_filter(prefix, d, points)
            assert any(tuple(bank[i]) == p for i in kept)


def test_certificate_rejects_illegal_factors():
    prefix = (1, 0, 0, 0)
    assert complete(prefix, (1, -8, 2)) is None
    assert complete(prefix, (1, 0, 2)) is None
    assert complete(prefix, (1, -2, 2))["right"] == (1, 2, 2)
    assert search((1, 0), 1, "wide")["result"] is None
    with pytest.raises(ValueError):
        search(prefix, 2, "neural", limit=0)
