"""Regression tests using randomly composed statements, including negative proof controls."""

from collections import Counter
from random import Random
from types import SimpleNamespace

import numpy as np
import pytest
from evolution.access import Access
from evolution.board import Board
from evolution.examine import certify_answers
from evolution.features import Space
from evolution.fragments import Extraction, fragments, generalize
from evolution.match import Table, subsumes
from evolution.mutation import propose
from evolution.narrow import verify
from evolution.predict import Portable
from evolution.proof import Derivation, Packet, replay
from evolution.prospect import fit_output
from evolution.search import Budget
from evolution.shelves import cover
from evolution.synthesis import Frontier, Limits
from evolution.triage import order
from evolution.validation import checked


def source(g, seed=79003):
    rules = [r.statement for r in g.blueprints]
    items = Frontier(g, rules, seed, Limits(), "pool").run(350)
    assert len(items) >= 25
    return rules, items


@pytest.mark.parametrize("mode", ["erase", "abstract"])
def test_unwitnessed_proposal(pa, mode):
    _, g = pa
    _, items = source(g)
    rng = Random(737)
    n = 0
    for item in items:
        ans = propose(g, item, mode, rng)
        if ans is None:
            continue
        candidate, info = ans
        assert candidate.tag() != item.q.tag()
        assert subsumes(item.q, candidate, g.outputs) is None
        if mode == "erase":
            assert -info["removed"] - 1 in item.path
            assert len(candidate.premises) + 1 == len(item.q.premises)
        else:
            assert info["replaced"] >= 0
        n += 1
    assert n >= 4


def test_reinduced_proofs_and_leaf_placement(pa, tmp_path):
    base, g = pa
    lib, items = source(g)
    arities = [len(r.premises) for r in lib]
    cfg = Extraction()
    seen = set()
    packet = Packet(base, g)
    for item in items:
        for pattern in sorted(fragments(arities, item.path, cfg)):
            if pattern in seen:
                continue
            seen.add(pattern)
            entry = generalize(g, lib, pattern, cfg)
            if entry is not None:
                replay(g, g.blueprints, entry)
                packet.append(entry)
    assert packet.n > 15
    packet.certify(tmp_path / "extracted.mm", False)
    text = (tmp_path / "extracted.mm").read_text(encoding="utf8")
    assert verify(text.split())["proofs"] == packet.n
    with pytest.raises(ValueError):
        generalize(g, lib, (-1,), cfg)
    with pytest.raises(ValueError):
        fragments(arities, (-1, -1), cfg)


@pytest.mark.parametrize("access", ["finish", "rigid", "smaller", "local", "index"])
def test_selective_library_respects_masks_and_action_cost(pa, access):
    _, g = pa
    lib, items = source(g)
    selected = items[:12]
    agent = Board(g, [x.q for x in selected])
    agent.access = Access(access)
    plain = Board(g)
    limit = Budget(expansions=9, tests=50)
    new = Frontier(g, lib + [x.q for x in selected], 4771, Limits(), "walk").run(160)
    for item in items[:16] + new[:16]:
        assert agent.solve(item.q, limit, 0) == plain.solve(item.q, limit)
        mask = 0b100000000101
        ans = agent.solve(item.q, limit, mask)
        assert ans.expanded <= 9 and ans.tested <= 50
        assert all(i < len(lib) or mask & (1 << (i - len(lib))) for i in ans.path)
        if ans.path:
            from evolution.proof import rules

            replay(g, rules(g, selected), Derivation(item.q, ans.path))


def test_no_free_retrieval_or_fake_success(pa):
    base, g = pa
    lib, items = source(g)
    q = items[0].q
    spec = dict(
        budget=dict(expansions=1, tests=2),
        decisions=dict(retrieve=1),
        arms=dict(x=dict(using="k", retrieve="effect", engine="stable")),
    )
    data = dict(k=items[:4])

    def check(path, used, mask, why):
        return certify_answers(g, base, spec, data, [q], dict(x=[((path, 1, used, why), mask)]))

    path = (len(lib), *(-i - 1 for i in range(len(q.premises))))
    assert check(path, 1, 1, "solved")[0].n == 5
    for params in [
        (path, 1, 2, "solved"),
        (path, 1, 3, "solved"),
        (path, 4, 1, "solved"),
        ((), 1, 1, "solved"),
    ]:
        with pytest.raises(ValueError):
            check(*params)


def test_distinct_case_coverage():
    data = [
        dict(cases=[1, 2, 3], count=5, fail=3),
        dict(cases=[2, 3], count=3, fail=2),
        dict(cases=[4], count=1, fail=1),
    ]
    assert cover(data, None, [0, 1, 2], 3) == [0, 2, 1]
    data[0]["cases"] = [1, 1, 2]
    with pytest.raises(ValueError):
        cover(data, None, [0, 1, 2], 3)


def test_prospect_shared_encoding_is_readonly():
    rng = np.random.default_rng(341)
    x = rng.standard_normal((240, 7), dtype=np.float32)
    weights = dict(input_avg=np.zeros(7, np.float32), input_sd=np.ones(7, np.float32))
    for k in ("enc1", "enc2"):
        weights[k + ".weight"] = np.eye(7, dtype=np.float32)
        weights[k + ".bias"] = np.zeros(7, np.float32)
    old = Portable(weights).encode(x)
    fit = fit_output(weights, {"qx": x}, x[:, 0] > 0.5)
    assert fit["parameters"] == 8
    a = Portable(weights)
    assert np.array_equal(a.encode(x), old)
    assert np.mean((a.prospect(x) > 0.5) == (x[:, 0] > 0.5)) > 0.91
    with pytest.raises(ValueError):
        fit_output(weights, {"qx": x}, np.ones(len(x)))


def test_equal_quota_uses_only_public_clauses(pa):
    _, g = pa
    _, items = source(g)
    qs = [item.q for item in items[:17]]
    model = SimpleNamespace(prospect=lambda vectors: np.arange(len(vectors)) * 0.02)
    table = Table(g)
    choices = order(Space(g), model, table, qs, 1, 4)
    assert choices["quota"] == 4
    for ids in choices["ranking"].values():
        assert sorted(ids) == list(range(17))
    assert choices["ranking"]["model"][:4] == [16, 15, 14, 13]


def test_official_retry_does_not_accept_changed_bytes(pa, tmp_path, monkeypatch):
    base, g = pa
    _, items = source(g)
    packet = Packet(base, g)
    packet.append(items[0])
    folder = tmp_path / "results"
    from evolution.ledger import write

    write(folder / "rejected.json", dict(sha="bad"))
    with pytest.raises(ValueError, match="changed replay bytes"):
        checked(packet, folder, "observed", True)
    with pytest.raises(ValueError, match="downgrade"):
        checked(packet, folder, "observed", False)


def test_file_guard_blocks_hidden_metadata(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    folder = Path(__file__).resolve().parents[1]
    code = f"""
from pathlib import Path
import sys
sys.path.insert(0,{str(folder)!r})
from evolution.ledger import guard
root=Path({str(folder)!r})
guard(root / 'run.py')
assert (root/'run.py').read_bytes()
try:
    (root/'intent.md').read_bytes()
except PermissionError:pass
else:raise AssertionError("guard missed an undeclared read")
"""
    subprocess.run([sys.executable, "-c", code], check=True)


def test_fast_statistics_equal_the_observations_seen_in_training(pa):
    from evolution.board import Problem, representatives
    from evolution.branching import attributes, surroundings
    from evolution.forks import Options, steps
    from evolution.rapid import COLUMNS, lightweight

    _, g = pa
    rules, items = source(g)
    solver = Board(g)
    n = 0
    for item in items[:64]:
        problem = Problem(solver, item.q, None, Budget())
        for turn, _, _ in steps(problem, item.path, Options(), Counter()):
            visible = surroundings(problem, turn)
            for m in representatives(turn):
                old = attributes(visible, turn, m)
                fast = lightweight(visible, turn, m)
                assert np.allclose(fast[:-1], [old[i] for i in COLUMNS])
                n += 1
    assert n > 32


def test_public_parser_preserves_meaning_and_rejects_side_channels(pa):
    from evolution.prove import as_text, parse

    _, g = pa
    _, items = source(g)
    # Ambiguous grammar may choose a different syntax derivation, but it
    # must preserve exactly the statement that the user supplied.
    for item in items[:35]:
        public = as_text(g, item.q)
        q = parse(g, public)
        assert as_text(g, q) == public
    with pytest.raises(ValueError):
        parse(g, dict(public, solution=[1, 2]))
    with pytest.raises(ValueError):
        parse(g, dict(public, goal="unknown.token"))
    with pytest.raises(ValueError):
        parse(g, dict(public, distinct=[["v0", "v0"]]))
