import json
import pytest

from .audit import audited
from .norm import pairs
from .nonnegative import Certificate
from .quotient import statement, VARS, DV
from .maximum import claim
from .test_proof import EVIDENCE


def test_full_quotient_classification_and_search():
    assert pairs(1009) == [(15, 28)]
    assert pairs(0) == [(0, 0)]
    assert pairs(25) == [(0, 5), (3, 4)]
    assert pairs(7) == []
    folder = EVIDENCE / "imo1977p5"
    solution = [(7, 50), (37, 50), (50, 7), (50, 37)]
    info = json.loads((folder / "generated.json").read_text())
    assert [tuple(x) for x in info["solutions"]] == solution
    assert (
        audited(folder, "o31_quotientPairs", statement(1977, solution), VARS, DV)[
            "count"
        ]
        == 79
    )
    assert all(divmod(x * x + y * y, x + y) == (44, 41) for x, y in solution)
    for log in info["certificates"]:

        def read(p):
            return {tuple(w): k for w, k in p}

        cert = Certificate(
            log["bound"],
            [read(w) for w in log["multipliers"]],
            read(log["squares"]),
            log["columns"],
        )
        rows = [read(p) for p in log["rows"]]
        assert cert.check(rows) == read(log["slack"])
        cert.weights = [{} for p in rows]
        with pytest.raises(ValueError):
            cert.check(rows)


def test_network_policy_really_supplies_cell_proof():
    folder = EVIDENCE / "neural1981"
    info = json.loads((folder / "generated.json").read_text())
    goal = claim((0, 0, 0, -1, -1, 1), 1, (1, 1), (1981, 1981), 3, 5034507976)
    assert (
        audited(folder, "o31_maximum", goal, ("x0", "x1"), {("x0", "x1")})["count"]
        == 98
    )
    log = json.loads((EVIDENCE / "t05.json").read_text())
    assert info["search"]["checkpoint"] == log["best"]["sha"]
    assert info["search"]["nodes"] == 130
    for k in ("t02", "t03", "t04"):
        entry = json.loads((folder / (k + ".json")).read_text())
        checked = json.loads((folder / (k + ".verified.json")).read_text())
        assert checked["last_statement"] == str(goal) == entry["goal"]
        assert checked["hashes"]["proofs.mm"] == entry["sha256"]
