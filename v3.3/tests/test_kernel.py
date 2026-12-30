"""Kernel and generator invariants. Theorems in these tests are sampled at run time."""

import itertools

import pytest
from evolution.closure import Closure
from evolution.features import Space
from evolution.grammar import Grammar
from evolution.ingest import SOURCES, base_db, export
from evolution.ledger import checksum, read, write
from evolution.lineage import LibraryCost
from evolution.match import Table
from evolution.narrow import verify
from evolution.proof import Derivation, Packet, replay
from evolution.synthesis import Frontier, Limits, action_count, atom, height
from evolution.terms import (
    Clause,
    distinct,
    leaves,
    normalize,
    replace,
    subst,
    unify,
)


def test_typed_occurs_rigid_and_dv():
    assert not unify(0, (0, 0), {}, [1], [1])
    assert not unify(0, (0,), {}, [1], [0])
    assert not unify(-1, -2, {}, [], [], [0, 0])
    assert not unify(-1, (0,), {}, [], [1], [1])
    env = {}
    assert unify(0, 1, env, [0, 0], [0])
    assert not unify(1, (0, 0), env, [0, 0], [0])
    assert unify(1, -1, env, [0, 0], [], [0])
    assert subst(0, env) == -1
    assert distinct([(0, 1)], env, set()) is None
    pairs = [(0, 1)]
    assert distinct(pairs, {0: (0, -1, -2), 1: -3}, {(-3, -2)}) is None
    assert distinct(pairs, {0: (0, -1, -2), 1: -3}, {(-3, -1), (-3, -2)}) == {(-3, -2), (-3, -1)}
    assert distinct(pairs, {0: 2, 1: -3}, set()) == {(-3, 2)}


def test_permutation_and_renaming():
    # Syntactic property test: interchangeable variables and repeated premises.
    target = (2, 0)
    facts = ((3, 1, 2), (3, 2, 1), (1, 0, 1), (1, 0, 1))
    sorts = (1, 1, 1)
    pairs = ((0, 1),)
    source, _ = normalize(target, facts, sorts, pairs)
    for ids in itertools.permutations(range(3)):
        for order in itertools.permutations(facts):
            form, where = normalize(
                replace(target, ids), tuple(replace(t, ids) for t in order), sorts, ((ids[0], ids[1]),)
            )
            assert form == source
            assert sorted(set(where)) == [0, 1, 2]
            assert form == Clause.read(form.public())


def test_public_base_and_cut(pa, trim):
    source, g = pa
    smaller, h = trim
    db, meta = base_db(source)
    assert not db.verified_proofs and meta["removed_metadata"] > 0
    assert "=" in g.symbols and "=" not in h.symbols
    assert 0 < len(h.blueprints) < len(g.blueprints)
    assert not h.skipped and not g.skipped
    packet = Packet(smaller, h)
    for i, b in enumerate(h.blueprints):
        packet.append(atom(b.statement, i))
    assert "record." not in (smaller / "axioms.mm").read_text("utf8")
    assert packet.n == len(h.blueprints)


def test_other_judgments(tmp_path):
    export(SOURCES["pi"], tmp_path)
    g = Grammar.load(tmp_path)
    assert not g.skipped and g.skeletons
    packet = Packet(tmp_path, g)
    for i, b in enumerate(g.blueprints):
        packet.append(atom(b.statement, i))
    out = tmp_path / "pi.mm"
    r = packet.certify(out, False)
    assert verify(out.read_text("utf8").split())["proofs"] == r["proofs"]


def test_renamed_symbols_do_not_change_generation(pa, tmp_path):
    root, g = pa
    target = tmp_path / "renamed"
    target.mkdir()
    words = (root / "axioms.mm").read_text("utf8").split()
    end = words.index("$.")
    names = {x: f"freshSymbol{i}" for i, x in enumerate(words[1:end]) if x != g.judgment}
    renamed = " ".join(names.get(x, x) for x in words)
    path = target / "axioms.mm"
    path.write_text(renamed + "\n", encoding="utf8")
    data = read(root / "origin.json")
    write(target / "origin.json", dict(data, sha=checksum(path)))
    h = Grammar.load(target)
    left, right = Space(g), Space(h)
    assert left.basis == right.basis and g.outputs == h.outputs
    a = Frontier(g, left.basis, 17291, Limits(), "walk").run(180)
    b = Frontier(h, right.basis, 17291, Limits(), "walk").run(180)
    assert len(a) > 5 and a == b
    assert [left.inspect(x.q).vector for x in a] == [right.inspect(x.q).vector for x in b]
    packet = Packet(target, h)
    for v in b:
        packet.append(v)
    result = packet.certify(target / "output.mm", False)
    assert result["proofs"] == len(a)


@pytest.mark.parametrize("mode", ["pool", "branch", "raw", "walk", "closed"])
def test_generated_proofs_and_negative_controls(pa, tmp_path, mode):
    root, g = pa
    library = [v.statement for v in g.blueprints]
    gen = (
        Closure(g, library, 9, Limits()) if mode == "closed" else Frontier(g, library, 9, Limits(), mode)
    )
    rows = gen.run(120)
    assert rows and gen.stats["draws"] == 120
    packet = Packet(root, g)
    table = Table(g)
    for item in rows:
        assert table.direct(item.q) is None
        assert set(v for t in item.q.expressions for v in leaves(t)) == set(range(len(item.q.sorts)))
        assert 2 <= height(item.path, library) <= action_count(item.path) <= 14
        assert len(item.q.premises) <= 4
        packet.append(item)
    target = tmp_path / "sample.mm"
    result = packet.certify(target, False)
    code = target.read_text("utf8").split()
    assert verify(code)["proofs"] == len(rows) == result["proofs"]
    code[code.index("$=") + 1] = "absent.label"
    with pytest.raises(ValueError):
        verify(code)
    v = rows[0]
    for impossible in (v.path[:-1], v.path + (0,), (len(library),), (-100,)):
        with pytest.raises(ValueError):
            replay(g, g.blueprints, Derivation(v.q, impossible))
    with pytest.raises(ValueError):
        g.validate(Clause(-1, (), (0,)))


def test_flatten_reused_knowledge(pa, tmp_path):
    root, g = pa
    base = [v.statement for v in g.blueprints]
    history = []
    packet = Packet(root, g)
    count = 0
    for s in range(5):
        gen = Frontier(g, base + [x.q for x in history], 418 + s, Limits(), "pool")
        samples = gen.run(160)
        book = LibraryCost(g, history)
        for x in samples:
            if not any(j >= len(base) for j in x.path):
                continue
            plain = book.unfold(x)
            assert all(j < len(base) for j in plain.path)
            assert height(plain.path, base) == book.compute(x).depth
            packet.append(plain)
            count += 1
        history.extend(samples[:5])
    assert count > 0
    packet.certify(tmp_path / "unfolded.mm", False)


def test_source_hash_prevents_changed_theory(tmp_path):
    export(SOURCES["pa"], tmp_path)
    with (tmp_path / "axioms.mm").open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError):
        Grammar.load(tmp_path)
