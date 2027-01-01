from dataclasses import replace
from random import Random

import pytest

from evolution.ledger import read
from evolution.synthesis import Frontier, Limits
from reuse.common import HERE, PREV, load_base, raw
from reuse.deeper import bounds
from reuse.diagnostics import Event, classify, embeds
from reuse.evidence import unrelated
from reuse.release import check


def test_credits_require_one_joint_pair():
    g = load_base(PREV, "pa")
    seq = Frontier(g, raw(g), 7829, Limits(), "walk").run(680, 60)
    qs = [d.q for d in seq]
    e = Event(0, 0, "alpha", (1, 2, -2), "u", False, False, False, True)
    for j in Random(78).sample(range(1, len(qs)), len(qs) - 1):
        b = replace(e, target=j, batch=3, mode="beta", context=(2, 1, -2), instance="v")
        if unrelated(g, qs, e, b):
            break
    assert "disparate" in classify(g, qs, [e, b], 2)
    for override in (dict(batch=0), dict(context=e.context), dict(target=0)):
        assert not classify(g, qs, [e, replace(b, **override)], 2)
    for override in (
        dict(batch=1),
        dict(mode="alpha"),
        dict(instance="u"),
        dict(prior=True),
        dict(cycle=True),
        dict(context=(2, -2)),
    ):
        assert "strong" not in classify(g, qs, [e, replace(b, **override)], 2)
    assert "detour" not in classify(g, qs, [e, replace(b, overlap=True)], 2)
    # Same target cannot stand in for two problems just because it has two events.
    x = classify(g, qs, [e, replace(b, batch=1), replace(b, mode="alpha")], 2)
    assert {"replicated", "cross"} <= x.keys() and "diverse" not in x


def test_connected_program_overlap():
    branch = (1, ((4, ()), (3, ())))
    witness = (9, (branch,))
    assert embeds((1, ((-1, ()), (-1, ()))), witness)
    assert not embeds((1, ((3, ()), (-1, ()))), witness)


def test_depth_and_unifications_both_count():
    caps = [dict(expansions=9, tests=176), dict(expansions=10, tests=196)]
    rows = [[[[5], 9, 176], 1], [[[5], 9, 177], 1], [[[5], 10, 175], 1], [[[], 0, 0], 0]]
    assert bounds(rows, caps) == [[1, 0, 0, 0], [1, 1, 1, 0]]


def test_distribution_is_bound_to_its_precommitment(tmp_path):
    root = HERE / "evidence"
    manifest = read(root / "first/manifest.json")
    check(root / "frozen/lock.json", manifest["lock"])
    for name, digest in manifest["files"].items():
        check(root / "first" / name, digest)
    f = tmp_path / "broken"
    f.write_bytes(b"_")
    with pytest.raises(ValueError):
        check(f, manifest["lock"])
