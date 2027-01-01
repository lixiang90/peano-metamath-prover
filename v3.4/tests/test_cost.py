from collections import Counter
from types import SimpleNamespace

import pytest

from evolution.ledger import read
from reuse.assemble import verify_prefix
from reuse.common import HERE, PREV, load_base, raw
from reuse.meter import Channel, mode_at
from reuse.harden import flags_after
from evolution.known import Inventory


def test_mode_permutations_are_balanced():
    cfg = read(HERE / "plans/meter.json")
    hist = Counter(mode_at(cfg, "x", j) for j in range(100))
    assert hist == {k: 20 for k in cfg["modes"]}


def test_unfinished_block_is_discarded(monkeypatch):
    g = load_base(PREV, "ql")
    cfg = read(HERE / "plans/meter.json")
    stream = Channel(g, "ql", "graph", cfg, Inventory(g, raw(g)), set(), [], [], None)
    times = iter([0.0, 109.0, 109.0, 212.0])
    monkeypatch.setattr("reuse.meter.process_time", lambda: next(times))
    stream.advance()
    before = stream.select()
    counts = stream.counts.copy()
    signatures = stream.surfaces.copy()
    assert before and not stream.complete
    stream.advance()
    assert stream.complete and stream.select() == before and stream.counts == counts
    assert stream.surfaces == signatures and stream.excess == [1, 103.0]
    receipt = dict(cpu=109.0, blocks=1, excess=stream.excess)
    verify_prefix(receipt, stream.blocks, 210.0)
    for r in (dict(cpu=1.0), dict(blocks=0), dict(excess=[1, 101.0])):
        with pytest.raises(ValueError):
            verify_prefix({**receipt, **r}, stream.blocks, 210.0)


def test_replay_checks_sequence_and_returns_same_prefix():
    g = load_base(PREV, "pa")
    cfg = read(HERE / "plans/meter.json")

    def stream():
        return Channel(g, "pa", "graph", cfg, Inventory(g, raw(g)), set(), [], [], None)

    a = stream()
    for _ in range(3):
        a.advance()
    b = stream()
    for _ in range(3):
        b.advance(a.blocks)
    assert b.complete and b.select() == a.select() and a.blocks[0][:6] == b.blocks[0][:6]
    with pytest.raises(ValueError):
        stream().advance(list(reversed(a.blocks)))


def test_stress_never_confuses_proof_zero_with_failure():
    e = SimpleNamespace(prior=False, cycle=False)
    test = dict(previous=None, deep=True, drop=[], subset=[], cycle=False, lemma_cycle=False)
    assert flags_after(e, test, True, True)["lean"]
    assert not flags_after(e, dict(test, drop=[[0]]), True, True)["combined"]
    assert not flags_after(e, dict(test, subset=[[0]]), True, True)["full"]
    assert not flags_after(e, dict(test, previous=0), True, True)["fresh"]
    assert not flags_after(e, test, False, True)["fresh"]
    assert not flags_after(e, test, True, False)["full"]
