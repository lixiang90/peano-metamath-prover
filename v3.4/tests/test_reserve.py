from dataclasses import replace

import pytest
from evolution.ledger import read
from evolution.proof import Derivation, replay, rules
from evolution.synthesis import Limits, Frontier
from reuse.common import HERE, PREV, load_base, raw
from reuse.interior import Live
from reuse.physical import renumber
from reuse.reserve import record, Reserve, branch
from reuse.roles import used
from reuse.reserve_physical import alternative
from reuse.tail import bitset


@pytest.mark.parametrize("name", ["ql", "trim-hol"])
def test_protected_restarts_preserve_old_programs_and_physical_ids(name):
    g = load_base(PREV, name)
    ds = Frontier(g, raw(g), 99914, Limits(), "pool").run(2600, 240)
    cfg = read(HERE / "plans/reserve.json")
    cfg = {**cfg, "guide": "none", "budget": {**cfg["budget"], "expansions": 4}}
    live = Live(g, None, ds[:5], ds[5:10], cfg)
    entries = ds[10:130]
    candidates = list(range(1, len(entries), 2))
    mask = bitset(candidates)
    large = Reserve(g, entries, live.offset + 5, cfg["cap"])
    small = Reserve(g, [entries[i] for i in candidates], large.offset, cfg["cap"])
    db = rules(g, ds[:10] + entries)
    hits = 0
    for item in ds[130:]:
        state = record(live, item.q, live.full)
        old = state[0]
        assert old == live.solve(item.q, live.full)
        traces = []
        new = large.attempt(state, mask, traces)
        actual = small.attempt(state, small.index.full)
        assert new == renumber(actual, large.offset, candidates)
        assert new == alternative(large, state, mask)
        assert new.expanded == old.expanded
        assert old.tested + sum(t[2] for t in traces) == new.tested <= cfg["budget"]["tests"]
        if old.path:
            assert old == new
        elif new.path:
            hits += 1
            replay(g, db, Derivation(item.q, new.path))
            j = traces[-1][1]
            solo = large.attempt(state, 1 << j)
            assert solo.path == new.path
            assert solo.tested <= new.tested
            assert large.offset + j not in large.attempt(state, mask ^ (1 << j)).path
            instances = used(g, db, item.q, entries[j], large.offset + j, new.path)
            assert instances and all(len(x.q.premises) <= len(entries[j].q.premises) for x in instances)
            no_spare = replace(old, tested=cfg["budget"]["tests"])
            assert not large.attempt((no_spare, state[1], state[2]), mask).path
    assert hits


def test_installed_bank_always_stays_intact():
    assert branch(0b1000, 3) == "prior"
    assert branch(0b1111, 3) == "incumbent"
    with pytest.raises(ValueError):
        branch(0b1101, 3)


def test_concrete_roles_may_identify_two_parameters():
    from reuse.roles import specialize
    from evolution.terms import normalize, kind

    g = load_base(PREV, "ql")
    ds = Frontier(g, raw(g), 4311, Limits(), "branch").run(3000, 220)
    # Search a real licensed program whose two premises have a common specialization.
    from evolution.terms import distinct, unify, subst

    for d in ds:
        q = d.q
        if len(q.premises) != 2:
            continue
        a, b = q.premises
        env = {}
        if kind(a, q.sorts, g.outputs) != kind(b, q.sorts, g.outputs) or not unify(
            a, b, env, q.sorts, g.outputs
        ):
            continue
        pairs = distinct(q.dv, env)
        if pairs is None or subst(q.goal, env) == subst(a, env):
            continue
        public, _ = normalize(
            subst(q.goal, env), tuple(subst(t, env) for t in q.premises), q.sorts, pairs
        )
        db = rules(g, [d])
        result = replay(g, db, Derivation(public, (len(g.blueprints), -1, -1)))
        local = specialize(g, public, d, 0, result)
        assert len(local.q.premises) == 1
        assert local.q == public
        break
    else:
        pytest.fail("no valid identification found")


def test_control_reader_compares_deserialized_programs_and_costs():
    from reuse.reserve_physical import score

    g = load_base(PREV, "ql")
    public = dict(timing=[], indices=[0], answers={"prior": [((), 3, 8, "limit")]})
    saved = dict(answers={"prior": [[[], 3, 8, "limit"]]})
    stats, _, compared = score(g, [], [], [raw(g)[0]], public, [[None]], saved)
    assert compared == 1 and stats["prior"]["tested"] == 8
    saved["answers"]["prior"][0][2] = 7
    with pytest.raises(ValueError):
        score(g, [], [], [raw(g)[0]], public, [[None]], saved)
