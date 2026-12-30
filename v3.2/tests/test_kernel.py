"""Kernel and search contracts. No question bank or training data is needed."""

from dataclasses import replace
from random import Random
from importlib import import_module
import sys
import subprocess

import pytest
from metamath_generator.token_mm import TokenDatabase
from discovery.audit import comparison
from discovery.core import Claim, Game, check_target, emit, export, well_typed, rename
from discovery.graph import Graph
from discovery.search import run
from discovery.records import dump, load, checksum, ROOT
from discovery.evaluate import panel
from discovery.finite import bind_fixed
from discovery.prune import parse, closure
from discovery.shards import blocks


def test_all_entry_points_import():
    for path in (ROOT / "v3.2/discovery").glob("*.py"):
        import_module("discovery." + path.stem)


def test_known_axiomatic_boundary(raw):
    assert raw.raw.verified_proofs == 0
    assert len(raw.labels) == 127
    assert len(raw.raw.assertions) == 242
    assert not any(a.expression[0] == "statement" for a in raw.raw.assertions.values())
    assert all(a.kind == "$a" for a in raw.raw.assertions.values())


def test_renaming_order_and_public_identity(raw):
    q = raw.rules_as_claims["ax-mp"]
    terms = {x: "else" + str(i) for i, (x, t) in enumerate(q.types)}
    alt = Claim(
        rename(q.goal, terms),
        tuple(reversed(rename(q.facts, terms))),
        tuple((terms[x], t) for x, t in q.types),
    )
    assert q.identity() == alt.identity()
    assert q.canonical()[0] == q
    q = raw.rules_as_claims["all_elim"]
    weaker = replace(q, distinct=())
    assert q.identity() == weaker.identity()
    assert q.identity(with_d=True) != weaker.identity(with_d=True)
    assert Game(raw, q).complete(["all_elim"])
    assert not Game(raw, weaker).complete(["all_elim"])


def test_reject_ill_typed_binder(raw):
    q = raw.rules_as_claims["all_elim"]
    bad = replace(q, types=tuple((x, "term" if t == "var" else t) for x, t in q.types))
    assert well_typed(raw, q)
    assert not well_typed(raw, bad)
    assert not Game(raw, bad).complete(["all_elim"])
    with pytest.raises(ValueError):
        emit(raw, bad, ["all_elim"], "rejected")
    assert not well_typed(raw, replace(q, types=q.types + q.types[:1]))
    assert not well_typed(raw, replace(q, distinct=(("lv0", "lv0"),)))


def test_graph_seed_and_replay(raw):
    def batch(seed):
        return list(Graph(raw, seed).grow(55))

    one = batch(90)
    assert one == batch(90)
    assert one != batch(91)
    assert len(one) > 10
    assert len({claim.identity() for _, claim, _, _ in one}) == len(one)
    for i, q, actions, body in one:
        assert all(parent < i for parent in (body.parents[0], body.parents[2]))
        assert well_typed(raw, q)
        assert Game(raw, q).complete(actions)
        assert not Game(raw, q).complete(actions[:-1])
        renamed, steps = q.shuffled(actions, Random(i))
        assert q.identity() == renamed.identity()
        assert Game(raw, renamed).complete(steps)


def test_round_trip_hypotheses(raw, tmp_path):
    items = list(Graph(raw, 55).grow(15))
    rows = [("fixture" + str(i), q, steps) for i, q, steps, _ in items]
    assert rows
    path = tmp_path / "all.mm"
    with pytest.raises(ValueError):
        emit(raw, rows[0][1], [], rows[0][0])
    report = export(raw, path, rows)
    assert report["proofs"] == len(rows)
    db = TokenDatabase.from_file(path)
    for n, q, s in rows:
        check_target(db.assertions[n], q)
    source = raw.text.encode("utf8")
    all_bytes = path.read_bytes()
    extracted, parents = parse(source, all_bytes)
    assert not any(parents.values())
    assert closure(extracted.keys(), parents) == extracted.keys()
    parts = list(blocks(source, all_bytes, 1))
    assert len(parts) == len(rows)
    assert source + b"".join(parts) == all_bytes
    for chunk in parts:
        assert TokenDatabase.from_text((source + chunk).decode("utf8")).verified_proofs == 1
    with pytest.raises(ValueError):
        parse(source, all_bytes + b"\nchanged")
    with pytest.raises(ValueError):
        parse(source, all_bytes + parts[0])
    with pytest.raises(ValueError):
        export(raw, tmp_path / "repeat.mm", [rows[0], rows[0]])


def test_fixed_side_match_agrees(raw):
    seen = 0
    for n in sorted(raw.labels):
        rule = raw.compile(n, 0)
        q = raw.rules_as_claims[n]
        game = Game(raw, q)
        for term in (q.goal, *q.facts):
            a, b = {}, {}
            found = game.unify(rule.conclusion, term, a, rule.types)
            assert bind_fixed(game, rule.conclusion, term, b, rule.types) == found
            if found:
                assert a == b
                seen += 1
    assert seen >= len(raw.labels)


def test_budget_is_charged(raw):
    q = raw.rules_as_claims["eq-refl"]
    for mode in ("heuristic", "short", "support"):
        assert not run(Game(raw, q), limit=0, mode=mode).won
        assert not run(Game(raw, q), work=0, mode=mode).won
        result = run(Game(raw, q), limit=2, work=16000, mode=mode)
        assert result.won and 0 < result.expanded <= 2 and result.work <= 16000
        assert Game(raw, q).complete(result.path)
    with pytest.raises(ValueError):
        run(Game(raw, q), mode="policy")


def test_panel_cannot_contain_solutions(raw, tmp_path):
    q = next(iter(raw.rules_as_claims.values()))
    r = dict(id=q.identity(), q=q.public())
    x = tmp_path / "public.jsonl.gz"
    for altered in ([r, r], [dict(r, action="leak")], [dict(r, id="wrong")]):
        dump(x, altered)
        with pytest.raises(ValueError):
            panel(x)
    dump(x, [r])
    assert panel(x) == [(r["id"], q)]
    y = tmp_path / "same.jsonl.gz"
    dump(y, load(x))
    assert checksum(x) == checksum(y)


def test_cluster_bootstrap():
    subjects = {str(i): dict(seed=i // 2) for i in range(18)}
    methods = {k: {s: dict(won=won) for s in subjects} for k, won in (("a", True), ("b", False))}
    stat = comparison(methods, subjects, list(subjects), ["a"], ["b"])
    assert stat["cluster_ci"] == [100.0, 100.0] and stat["clusters"] == 9
    assert stat["pairs"][0]["gained"] == 18


def test_declared_reads_only():
    script = """from discovery.records import guard,SOURCE,ROOT
guard(ROOT/'outputs/empty-research-test')
try:
    SOURCE.read_bytes()
except PermissionError:
    print("blocked")
else:
    raise ValueError("the source must be outside the input list")
"""
    import os

    cp = subprocess.run(
        [sys.executable, "-c", script],
        check=True,
        capture_output=True,
        text=True,
        env=dict(os.environ, PYTHONPATH=os.pathsep.join(sys.path)),
    )
    assert cp.stdout.strip() == "blocked"
