"""Protocol invariants for delayed value. Fixtures never enter training."""

from collections import Counter
from dataclasses import replace

import numpy as np
import pytest

from discovery.balance import paired
from discovery.chronicle import agenda_for, short_order
from discovery.compass import Graft, inference, propose
from discovery.core import Claim, size, tokens
from discovery.delayed import credit
from discovery.horizon import World, select
from discovery.peers import choose, validation
from discovery.surface import Surface, anonymous, undirected
from discovery.time_data import returns


def candidate(n):
    x, y = "X", "Y"
    t = x
    for _ in range(n + 1):
        t = ("f", t)
    q = Claim(("r", t, ("h", x, y)), (), ((x, "k"), (y, "k"))).canonical()[0]
    return dict(id=q.identity(), q=q.public(), mode="structural", steps=["a"])


def round_of(j, rows, kept=()):
    return dict(generation=j, seed=3500000 + j - 1, records=rows, kept=kept)


def test_only_real_exposed_mature_opportunities():
    a, b, c, d, e = (candidate(i) for i in range(5))
    label = "closed." + a["id"]
    censored = "closed." + d["id"]
    c["steps"] = [label, label]
    e["steps"] = [label]
    e["mode"] = "direct"
    world = [round_of(1, [a, b], [label]), round_of(2, [d], [censored]), round_of(3, [c, d, e])]
    births, flags, accrued, work, controls = credit(world, 2, 1)
    assert births == {label: 1, censored: 2}
    assert set(accrued) == controls == {label}
    assert flags[1, b["id"]] == dict(repeated=False, admitted=False, mature=False)
    assert flags[2, d["id"]] == dict(repeated=False, admitted=True, mature=False)
    assert not accrued[label][0]["cited"]
    later = accrued[label][1]
    assert later["cited"] == 1 and later["steps"] == 2 and later["opportunities"] == 1
    assert work[3, label] == [(c, True, True)]
    later["needed"] = 1
    y, counts = returns(dict(a, admitted=True, mature=True, returns=accrued[label]), None)
    assert y[1] == y[3] == y[5] == 1 and all(t < 0 for t in y[7:])
    assert counts[:5] == [1, 1, 1, 0, 2]


def test_absent_evidence_is_not_a_zero():
    a = candidate(0)
    for admitted in (False, True):
        y, c = returns(dict(a, admitted=admitted, mature=False, returns=None), None)
        assert y[0] == 1 and set(y[1:]) == {-1} and set(c) == {-1}
    y, c = returns(dict(a, admitted=True, mature=True, returns=[{}, dict(opportunities=2)]), None)
    assert y[1] == -1
    a.update(admitted=True, mature=True, returns=[{"opportunities": 2}, {"opportunities": 4}])
    y, c = returns(a, None)
    assert y[1] == y[3] == 0 and c[4] == 6
    a["returns"][1]["cited"] = 1
    with pytest.raises(ValueError, match="counterfactuals"):
        returns(a, None)


def test_peers_do_not_cross_folds_and_have_no_self_credit():
    a, b, c, d = (candidate(i) for i in range(4))
    rounds = [round_of(1, [a]), round_of(2, [b])]
    assert not validation(3500000) and validation(3500400)
    other = {3500000: [[], [b]], 3500100: [[], [a, c]], 3500400: [[], [d]]}
    assert choose(rounds, other, 9)[2] == [c]


def test_surface_has_no_private_inputs():
    rows = [candidate(i) for i in range(3)]
    altered = [
        dict(r, steps=["hidden"] * 20, mode="failed", index=881, seed=32, admitted=True)
        for r in rows
    ]
    for a, b in zip(Surface([], rows).matrix(), Surface([], altered).matrix(), strict=True):
        assert np.array_equal(a, b)
    q = Claim.read(rows[0]["q"])
    r = replace(q, goal=(q.goal[0], q.goal[2], q.goal[1]))
    assert undirected(q) == undirected(r)
    assert q.identity() != r.identity()
    assert anonymous(q) == anonymous(replace(q, goal=("s", ("g", "lv0"), ("j", "lv0", "lv1"))))


def test_public_budget_is_matched_after_cross_graph_duplicates():
    rows = [candidate(i) for i in range(6)]
    short = World("a", 3501000, graphs=2, budget=2, pool=4)
    groups = [rows[:4], [rows[1], rows[2], rows[4], rows[5]]]
    scores = {r["id"]: [0.2 + i / 10] * 10 for i, r in enumerate(rows)}
    ref = select(groups, short, 3501000, {})
    assert ref == rows[:3]
    for name in ("random", "mixed", "delayed", "needed", "blend", "guarded"):
        s = replace(short, proposal=name, config="" if name in {"random", "mixed"} else "fixture")
        chosen = select(groups, s, 3501000, scores)
        assert len(chosen) == len({r["id"] for r in chosen}) == len(ref)
    assert propose("delayed", scores, rows, ref)[0] == rows[-1]


def test_graft_remains_typed_and_preserves_cost():
    rows = [candidate(i) for i in range(4)]
    mutation = Graft(rows, {}, "uniform").mutator(19, 1.0)
    t = ("h", "u", "v")
    assert mutation(t, "another", ["u", "v"]) == t
    for _ in range(20):
        result = mutation(t, "k", ["u", "v"])
        assert size(result) == size(t)
        assert not ({"lv0", "lv1"} & set(tokens(result)))


def test_bootstrap_resamples_whole_paired_worlds():
    report = paired({i: Counter(n=4, won=2, reference=1, gain=1, loss=0) for i in range(4)})
    assert report["delta"] == 0.25 and report["ci"] == [0.25, 0.25]
    assert report["sign_flip"] == 0.125 and report["clusters"] == 4
    tied = paired({0: Counter(n=4, gain=1, loss=1)})
    assert tied["sign_flip"] == 1 and tied["ci"] is None


def test_cpu_export_matches_shared_model():
    import torch
    from discovery.forecaster import Forecaster

    rows = [candidate(i) for i in range(5)]
    x, z, mask = Surface([], rows).matrix()
    torch.manual_seed(3)
    model = Forecaster(x.shape[-1], z.shape[-1]).eval()
    with torch.no_grad():
        out = model(*map(torch.as_tensor, (x, z, mask))).sigmoid().numpy()
    state = {name: t.detach().numpy() for name, t in model.state_dict().items()}
    state.update(mean_x=0.0, mean_z=0.0, sd_x=1.0, sd_z=1.0)
    with torch.no_grad():
        clipped = (
            model(
                torch.as_tensor(x.clip(-5, 5)),
                torch.as_tensor(z.clip(-5, 5)),
                torch.as_tensor(mask),
            )
            .sigmoid()
            .numpy()
        )
    assert out.shape == (len(rows), 10)
    np.testing.assert_allclose(clipped, inference(state, x, z, mask), atol=1.0e-6)


def test_atomic_cost_cannot_overrun_hard_limit():
    from discovery.limits import Meter, Exhausted

    meter = Meter(13)
    meter["queries"] += 2
    meter["pops"] += 1
    meter["finite_nodes"] += 8
    with pytest.raises(Exhausted):
        meter["finite_nodes"] += 3
    assert meter.closed and meter.work == 11 and sum(meter.values()) == 11
    with pytest.raises(Exhausted):
        meter["queries"] += 1


def test_inference_uses_only_current_public_anchors(relay):
    from discovery.time_data import anchor_claim

    agenda = agenda_for(relay)
    names = {n for rows in agenda.anchor.values() for n, *_ in rows}
    rebuilt = {n for n, q in relay.rules_as_claims.items() if anchor_claim(q, agenda.relations)}
    assert names == rebuilt


def test_sorting_and_reversal_do_not_override_exposure_masks():
    from discovery.compass import screen

    a, b = candidate(0), candidate(2)
    scores = {a["id"]: [0.1] * 10, b["id"]: [0.9] * 10}
    assert sorted([a, b], key=short_order) == [a, b]
    assert screen("needed", scores, [a, b]) == [b, a]
    assert screen("ties", scores, [a, b]) == [a, b]
