from collections import defaultdict
from random import Random
from types import SimpleNamespace

import pytest

from metamath_generator.model import Node, Theorem
from metamath_generator.parser import MetamathParser
from metamath_generator.token_mm import TokenDatabase
from v3.generic.transfer import read
from v3.reuse.assets import records
from v3.reuse.certify import Certificates
from v3.reuse.credit import CAP, WORK, choose, fit
from v3.reuse.library import HERE, load_library, sample
from v3.reuse.report import aggregate, paired, work
from v3.reuse.search import Index, Indexed, match, solve
from v3.reuse.value import marginal


@pytest.fixture(scope="module")
def example():
    index, values = load_library()
    parser = MetamathParser()
    parser.database = index.database
    target = Theorem("add", [], parser.parse_expression("|- forall z = + x S y S + x y".split()),
                     d_constraints={("x", "z"), ("y", "z")}, variable_types={k: "var" for k in "xyz"})
    return index, values, target


def test_real_example_and_private_dependencies(example):
    index, values, target = example
    assert len(index.lemmas) == len(values) == 32
    assert sum(v["sampling_probability"] for v in values.values()) == pytest.approx(1)
    assert set(sample(values, Random(7), 50)) <= set(values)
    empty = Index(index.database, [])
    base, _ = solve(empty, target, CAP, work_limit=WORK)
    row, actions = solve(index, target, CAP, work_limit=WORK)
    assert not base["won"] and base["expanded"] == CAP
    assert row["path"] == ["ax-mp", "pa_ax4", "rl-d101-g126"]
    data = SimpleNamespace(db=index.database, rules={r.name: r for r in index.lemmas})
    cert = Certificates(data)
    key = cert.submit(target, actions, values)
    with pytest.raises(ValueError, match="absent"):
        cert.submit(target, actions, [])
    # Recompile exactly the selected path. The standalone library contains
    # the lemma's dependencies, but not necessarily every PA+ source axiom.
    source = TokenDatabase.from_file(HERE/"library.mm")
    assert len([r for r in source.assertions.values() if r.kind == "$p"]) > len(values)
    assert "rl-d101-g126" in cert.fragments[key]


def test_work_limit_and_distinctness(example):
    index, _, target = example
    row, _ = solve(index, target, CAP, work_limit=WORK)
    partial, actions = solve(index, target, CAP, work_limit=work(row)-1)
    assert not actions and partial["limited"] and work(partial) == work(row)-1
    assert solve(index, target, CAP, work_limit=work(row))[0]["won"]
    env = Indexed(index, target)
    rule = next(r for r in index.lemmas if r.name == "rl-d101-g126")
    mapping = dict(zip(rule.variable_types, map(Node, "xyz")))
    assert env.valid(rule, mapping)
    mapping["rl-d101-v5-0"] = Node("x")
    assert not env.valid(rule, mapping)


def test_shared_operators_are_rigid():
    def f(op, x):
        return Node(op, (Node(x),))
    env = {}
    assert match(f("F", "v"), f("S", "x"), {"F", "v"}, env)
    assert not match(f("F", "v"), f("S", "y"), {"F", "v"}, env)
    assert not match(f("F", "v"), f("T", "x"), {"F", "v"}, env)


def test_duplicate_rewards_and_negative_effects():
    profiles = {n: {"root": n, "shape": n, "edges": [], "tokens": 2} for n in "abcd"}
    events = [{"lemma": n, "id": q, "delta": d} for n, q, d in
              [("a", "q", 1.1), ("b", "q", 1), ("c", "r", .6), ("d", "s", -1)]]
    weights, credit = fit(profiles, events)
    assert credit["d"] == -1 and weights["root/d"] < 0
    assert choose(list("dcba"), profiles, weights, events, 2) == ["a", "c"]
    win = dict(won=True, expanded=2, checks=5, instances=1)
    fail = dict(won=False, expanded=24, checks=80, instances=3)
    assert marginal({"q": win}, {"q": fail})["gains"] == ["q"]
    assert marginal({"q": fail}, {"q": win})["losses"] == ["q"]


def test_frozen_evidence_and_costs():
    probes = read(HERE/"feedback.json")
    scores = read(HERE/"values.json")
    seen = set(probes["questions"])
    assert set(scores["questions"]) == seen
    assert list(scores["lemmas"]) == probes["selected"]
    for file, ledger in (("results.json", "paired.jsonl"), ("confirmation.json", "confirmation.jsonl")):
        result = read(HERE/file)
        meta = result["manifest"]
        assert meta["arms"]["feedback"] == probes["selected"]
        assert seen.isdisjoint(meta["seeds"])
        seen.update(meta["seeds"])
        groups = defaultdict(dict)
        for row in records(HERE/ledger):
            name, q = row["arm"], row["id"]
            assert q not in groups[name] and set(row["used"]) <= set(meta["arms"][name])
            assert work(row) <= WORK and row["expanded"] <= CAP
            assert bool(row["proof"]) == row["won"]
            groups[name][q] = row
        for name in meta["arms"]:
            assert groups[name].keys() == meta["seeds"].keys()
            if name != "base":
                assert result["versus_base"][name] == paired(groups["base"], groups[name])
            summary = aggregate(groups[name], meta["seeds"], CAP, WORK)
            assert result["arms"][name]["wins"] == summary["wins"]
            assert result["arms"][name]["mean_work"] == summary["mean_work"]
