"""Statistical and provenance tests. All proof examples come from fresh random sources."""

from itertools import combinations

import numpy as np
import pytest
from evolution.board import Board, Problem
from evolution.decks import Design, trajectories
from evolution.forks import Options, steps
from evolution.fusion import ancestry, propose
from evolution.intervention import collect, game, play, proof_set
from evolution.ledger import key
from evolution.match import bits
from evolution.outcomes import matrix
from evolution.proof import Derivation, Packet, replay
from evolution.search import Budget, Solver
from evolution.signals import crossfit, transforms
from evolution.slates import holm
from evolution.stats import auc, paired, signs
from evolution.synthesis import Frontier, Limits
from evolution.terms import unify


def test_credits_and_payload_order():
    rng = np.random.default_rng(44901)
    for k in range(2, 7):
        table, interaction = transforms(k)
        for _ in range(3):
            z = rng.normal(size=1 << k)
            v, p = game(z)
            assert np.allclose(v, table[:, 1] @ z)
            assert np.isclose(sum(v), z[-1] - z[0])
            assert np.allclose(p, interaction[:, 1] @ z)
            for row, (i, j) in enumerate(combinations(range(k), 2)):
                a, b = 1 << i, 1 << j
                assert np.isclose(interaction[row, 0] @ z, z[a | b] - z[a] - z[b] + z[0])
    with pytest.raises(ValueError):
        game([0, 1, 2])


def test_pair_signs_and_strata():
    assert signs(np.array([0, 0])) == 1
    assert signs([1, 1, 1]) == 0.25
    assert paired([4, 5], [2, 3], [2, 3])["flip"] == 1
    assert paired([0], [0], [0]) == dict(n=0, seeds=0)
    assert auc([0, 1, 1, 0], [1, 1, 1, 1]) == 0.5
    corrections = {"a": dict(flip=0.001), "b": dict(flip=0.025), "c": dict(flip=0.031)}
    holm(corrections)
    assert [r["holm"] for r in corrections.values()] == [0.003, 0.05, 0.05]
    # The compressed file stores dictionaries in sorted order, arrays in
    # original order. The explicit field order must survive this conversion.
    sample = dict(seed=7, name="opaque", samples=[dict(strata=["all"], results=[1, 0])])
    meta = dict(arms={"a": {}, "z": {}}, field_order=["z", "a"], samples=[sample])
    count, scored = matrix(meta, "all")
    assert count.tolist() == [1] and scored["a"].tolist() == [0] and scored["z"].tolist() == [1]


def test_no_credit_leakage():
    n = 12
    data = dict(
        seed=np.repeat(np.arange(n), 3),
        tag=np.array([[str(i)] * 4 for i in np.repeat(np.arange(n), 3)], dtype="S32"),
        y=np.ones((3 * n, 4, 6)),
        valid=np.ones((3 * n, 2)),
    )
    data["y"][:3] = 201.0
    _, before, fold = crossfit(data, 4)
    assert len(np.unique(fold[:3])) == 1 and np.all(before[:3, :, :6] == 1.0)
    assert not before[:, :, 6:].any()
    data["y"][:3] = -432.0
    _, after, _ = crossfit(data, 4)
    assert np.array_equal(before[:3], after[:3])


def test_index_preserves_possible_actions(pa):
    _, g = pa
    solver = Board(g)
    lib = solver.table.clauses
    for item in Frontier(g, lib, 739, Limits(), "walk").run(100):
        query = item.q.as_goal()
        allowed = solver.heads.mask(query.goal, (), query.sorts)
        for i, q in enumerate(lib):
            if unify(q.goal, query.goal, {}, q.sorts, g.outputs, query.sorts):
                assert allowed & (1 << i)
        if query.sorts:
            options = solver.heads.mask(-1, (), query.sorts)
            assert all(isinstance(lib[i].goal, int) for i in bits(options))


@pytest.mark.parametrize("mode", ["pool", "walk", "branch", "raw"])
def test_search_semantics_and_permissions(pa, mode):
    _, g = pa
    original = Solver(g)
    cap = Budget(9, 144, 8)
    base = original.table.clauses
    rows = Frontier(g, base, 617, Limits(), mode).run(92)
    assert len(rows) >= 7
    candidates = [x.q for x in rows[:4]]
    solver = Board(g, candidates, rigid=False)
    fast = Board(g, candidates)
    from evolution.proof import extra

    for item in rows[4:]:
        a = original.solve(item.q, cap)
        b = solver.solve(item.q, cap, mask=0)
        assert a.public()[:3] == b.public()[:3]
        c = fast.solve(item.q, cap, mask=5)
        assert c.expanded <= cap.expansions and c.tested <= cap.tests
        assert not any(i >= len(base) and i - len(base) in (1, 3) for i in c.path)
        if c.path:
            replay(g, [*g.blueprints, *map(extra, candidates)], Derivation(item.q, c.path))
    sample = rows[-1].q
    assert play(fast, sample, 0, 4, cap) == play(fast, sample, 0, 4, cap, collapse=False)


def test_generation_and_full_counterfactual_replay(trim, tmp_path):
    base, g = trim
    cfg = Design(rounds=2, background=4, extension=3, draws=100)
    x, _ = collect(g, 311, cfg)
    y, _ = collect(g, 311, cfg)
    assert key(x) == key(y)
    packet = proof_set(x, g, base)
    assert packet.n > 0
    packet.certify(tmp_path / "coalitions.mm", False)
    dark = x["outcomes"][0][0][0]
    dark["responses"].pop()
    with pytest.raises(ValueError):
        proof_set(x, g, base)


def test_colored_ancestry_and_teacher_legality(pa, tmp_path):
    base, g = pa
    lib = [x.statement for x in g.blueprints]
    stream = trajectories(g, 4403, Design(rounds=1))
    event = next(stream)
    chosen = [event["pool"][i] for i in event["chosen"]]
    packet = Packet(base, g)
    for x in chosen:
        packet.append(x, True)
    board = Board(g, [x.q for x in chosen])
    total = 0
    for mode in ("fusion", "walk"):
        rows, counts = propose(g, lib, chosen, Limits(), 5133, (), mode, 15, 160)
        assert counts["draws"] == 160 and counts["multi"] <= len(rows)
        for x in rows:
            total += 1
            assert ancestry(x.path, len(lib), 4) > 0
            packet.append(x)
            for turn, best, others in steps(
                Problem(board, x.q, None, Budget()),
                x.path,
                Options(),
                __import__("collections").Counter(),
            ):
                assert others and all(m.sig != best.sig for m in others)
                assert best in turn.moves
    assert total > 0
    packet.certify(tmp_path / "fusion.mm", False)
