"""Regression tests use random axiom compositions, never a bank of example answers."""

import subprocess
import sys

import pytest

from evolution.board import Board, Problem
from evolution.ledger import key, read, seed_of, write
from evolution.proof import Derivation, replay
from evolution.search import Budget
from evolution.terms import Clause, replace

from reuse.common import HERE, PREV, load_base, raw, surface
from reuse.generate import grow, validate
from reuse.obstacles import request, run_queue


def generated(name, mode="walk"):
    g = load_base(PREV, name)
    cfg = read(HERE / "plans/smoke.json")
    stream = grow(g, raw(g), mode, seed_of("test", mode, name), cfg)
    return g, stream.run(230, 25)


@pytest.mark.parametrize("name", ["pa", "trim-pa", "hol", "trim-hol", "ql", "iset", "set", "nf"])
def test_renaming_and_proofs(name):
    g, items = generated(name)
    assert len(items) >= 8
    for deriv in items:
        replay(g, g.blueprints, deriv)
        q = deriv.q
        ids = list(reversed(range(len(q.sorts))))
        other = Clause(
            replace(q.goal, ids),
            tuple(replace(p, ids) for p in reversed(q.premises)),
            q.sorts[::-1],
            tuple(sorted((ids[b], ids[a]) for a, b in q.dv)),
        )
        g.validate(other)
        assert surface(g, other) == surface(g, q)
        assert surface(g, q) == surface(g, Clause(q.goal, q.premises, q.sorts))


@pytest.mark.parametrize("mode", ["pool", "walk", "branch", "splice", "closed"])
def test_stream_and_queue(mode):
    g, items = generated("pa", mode)
    _, again = generated("pa", mode)
    assert items == again
    solver = Board(g)
    b = Budget(9, 176, 9)
    observed = 0
    for item in items:
        q = item.q
        trace = []
        x = run_queue(Problem(solver, q, None, b), None, trace.append)
        assert x == solver.solve(q, b)
        assert x.expanded == len(trace)
        assert x.tested == sum(t.tested for t in trace)
        if x.path:
            replay(g, g.blueprints, Derivation(q, x.path))
        for turn in trace:
            clause = request(q, turn)
            g.validate(clause)
            if not turn.address:
                assert clause == q
            else:
                observed += 1
    assert observed


def test_generation_partition_and_tampering(tmp_path):
    out = tmp_path / "t"
    cfg = read(HERE / "plans/smoke.json")
    cfg["batches"] = 1
    cfg["quota"] = 4
    conf = tmp_path / "config.json"
    write(conf, cfg)
    cmd = [sys.executable, str(HERE / "run.py"), "generate", str(out), str(conf), "--systems", "pa"]
    subprocess.run(cmd, check=True)
    assert validate(out, "pa")["size"] == 20
    assert read(out / "complete.json")["plan"] == key(read(out / "plan.json"))
    assert not (out / "public/pa/witnesses.json.gz").exists()
    hidden = out / "hidden/pa/witnesses.json.gz"
    hidden.write_bytes(b"changed")
    assert validate(out, "pa", hidden=False)["size"] == 20
    with pytest.raises(ValueError, match="changed corpus"):
        validate(out, "pa")
    (out / "public/pa/questions.json.gz").write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed corpus"):
        validate(out, "pa", hidden=False)
