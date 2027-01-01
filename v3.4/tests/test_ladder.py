from dataclasses import replace

from evolution.ledger import read
from evolution.proof import Derivation, replay, rules
from evolution.synthesis import Frontier, Limits

from reuse.common import PREV, HERE, load_base, raw
from reuse.diagnostics import Event
from reuse.four import four
from reuse.ladder import Levels, measure, partitions
from reuse.tail import bitset


def test_successor_charge_and_parent_promotion():
    g = load_base(PREV, "ql")
    pieces = Frontier(g, raw(g), 44177, Limits(), "pool").run(2500, 231)
    history = [d.public() for d in pieces[:4]]
    installed = [d.public() for d in pieces[4:9]]
    before = dict(
        prior=history, installed=installed, bank=[dict(derivation=d.public()) for d in pieces[9:41]]
    )
    kids = dict(
        prior=history,
        installed=installed,
        bank=[
            dict(derivation=d.public(), method=["context", "neighbor", "fusion"][i % 3])
            for i, d in enumerate(pieces[41:126])
        ],
    )
    cfg = read(HERE / "plans/cumulative.json")
    cfg.update(guide="none", installed_size=len(installed), budget=dict(cfg["budget"], expansions=3))
    x = partitions(before, kids, {"count": [1, 2, 3], "reuse": [2, 4]}, cfg)
    old, peers, masks, ids, cut = x
    qs = [d.q for d in pieces[126:]]
    log, _ = measure(g, qs, "tiny", cfg, *x, None)
    from reuse.ladder_repeat import compare

    checks, _ = compare(Levels(g, None, old, peers, cut, cfg), qs, masks, cfg, log, "tiny")
    assert checks["main"] > 0
    engine = Levels(g, None, old, peers, cut, cfg)
    full = rules(g, old + peers)
    extra = Levels(g, None, old, peers, cut, cfg, [peers[6], peers[12]])
    for i, q in enumerate(qs):
        main = log["answers"]
        b = main["prior"][i]
        c = main["incumbent"][i]
        r = main["reuse"][i]
        assert (not b[0] or b == c) and (not c[0] or c == r)
        assert b[1] == c[1] == r[1] and b[2] <= c[2] <= r[2] <= cfg["budget"]["tests"]
        for variant in ("prior", "incumbent", "reuse", "context", "young"):
            got = engine.solve(q, masks[variant])
            assert got.public() == main[variant][i]
            if got.path:
                replay(g, full, Derivation(q, got.path))
        enhanced = extra.solve(q, masks["reuse"] | bitset([len(peers), len(peers) + 1]))
        if enhanced.path:
            extra.checked(q, enhanced.path)


def test_four_way_evidence_cannot_stitch_two_incompatible_pairs():
    g = load_base(PREV, "ql")
    ds = Frontier(g, raw(g), 815, Limits(), "pool").run(1400, 111)
    qs = [d.q for d in ds]
    from reuse.evidence import unrelated

    rows = []
    for j in range(len(qs)):
        x = Event(j, j, "m", (j, -2), str(j), False, False, False, False)
        if all(unrelated(g, qs, x, r) for r in rows):
            rows.append(x)
        if len(rows) == 4:
            break
    assert four(g, qs, [[t] for t in rows], True) == rows
    parts = [[x] for x in rows]
    parts[2] = [replace(rows[2], context=rows[0].context)]
    assert four(g, qs, parts) is None
    parts[2].append(rows[2])
    assert four(g, qs, parts) == rows
    parts[3] = [replace(rows[3], instance=rows[1].instance)]
    assert four(g, qs, parts, True) is None
    assert four(g, qs, parts)
