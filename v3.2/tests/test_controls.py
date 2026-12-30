"""Checks on experimental controls. No user-specified mathematical goals."""

from types import SimpleNamespace

import pytest

from discovery.behavior import add_intermediates
from discovery.core import Arena, Claim, Game, size
from discovery.finite import Agenda
from discovery.frame import constructors
from discovery.interfaces import Tools
from discovery.lineage import screening
from discovery.paths import Renderer
from discovery.records import load, read
from discovery.sieve import lottery
from discovery.substitution import ends, inspect


def test_draw_is_independent_of_order_and_quota_limits():
    choices = [f"slot{i}" for i in range(23)]
    sample = lottery(choices, 8, 123)
    assert len(sample) == len(set(sample)) == 8
    assert sample == lottery(reversed(choices), 8, 123)
    assert lottery(choices, 0, 124) == []
    assert set(lottery(choices, 99, 123)) == set(choices)
    with pytest.raises(ValueError):
        lottery(choices, -1, 123)


def test_random_selection_is_opt_in_and_uses_a_seed_per_round():
    cfg = SimpleNamespace(quotas=None, seed=555, generations=2)
    assert screening(cfg, 0) == ["--limit", 12]
    cfg.quotas = [2]
    with pytest.raises(ValueError):
        screening(cfg, 0)
    cfg.quotas = [2, 3]
    assert screening(cfg, 1) == ["--limit", 3, "--lottery", 10_000_557]


def test_added_terms_are_not_new_conjectures(relay):
    agenda = Agenda(Tools(relay))
    op, typ = next(iter(agenda.relations.items()))
    renderer = Renderer(agenda, op)
    signatures = [
        (name, len(args))
        for name, out, args in constructors(relay)
        if out == typ and all(t == typ for t in args)
    ]
    from discovery.behavior import universe

    pool = dict.fromkeys(universe(signatures, 5))
    before = tuple(pool)
    extras = add_intermediates(relay, renderer, pool, (), 8)
    assert tuple(pool) == before
    assert len(extras) <= 8 and not set(extras).intersection(pool)
    assert all(size(x) <= 5 for x in extras)


def test_counterfactual_subtree_replays_without_its_own_rule(study):
    parent = Arena(study / "autoBasis", study / "autoBasis/relay.mm")
    batch = study / "corrected/batch1"
    row = next(load(batch / "selected.jsonl.gz"))
    path = row["steps"]
    q = Claim.read(row["q"])
    assert ends(parent, path)[0] == len(path)
    assert Game(parent, q).complete(path)
    assert inspect(parent, q, path, [])["alternative"] == []
    with pytest.raises(ValueError):
        ends(parent, ["@0", "@1"])
    child = Arena(study / "autoBasis", study / "corrected/shelf1/snapshot.mm")
    labels = read(study / "corrected/shelf1/summary.json")["kept"]
    case = next(t for t in load(batch / "selected.jsonl.gz") if t["label"] in labels)
    result = inspect(child, Claim.read(case["q"]), case["steps"], labels)
    assert result["saved"] == len(case["steps"]) - 1
    assert len(result["alternative"]) == 1
