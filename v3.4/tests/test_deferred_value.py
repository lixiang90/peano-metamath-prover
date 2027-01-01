from dataclasses import replace
from itertools import combinations
import json
import numpy as np
import pytest

from evolution.ledger import read
from evolution.match import Table, subsumes
from evolution.proof import Derivation, replay, rules
from evolution.synthesis import Frontier, Limits
from reuse.common import PREV, HERE, load_base, raw
from reuse.balance import portfolio, marginal
from reuse.diagnostics import Event
from reuse.evidence import unrelated
from reuse.four import clique
from reuse.gallery import render
from reuse.strengthen import challenges, reduce_proof
from reuse.transfer import library


@pytest.fixture(scope="module")
def environment():
    g = load_base(PREV, "ql")
    return g, Frontier(g, raw(g), 78816, Limits(), "pool").run(3300, 230)


def test_weighted_utility_matches_exhaustive_reranking(environment):
    g, entries = environment
    rng = np.random.default_rng(48220)
    scores = rng.uniform(0.0, 35.0, size=(len(entries), 2))
    masks = [(int(x), int(x & y)) for x, y in rng.integers(0, 1024, size=scores.shape)]
    actual = portfolio(g, entries, scores, masks, 19, 0.98)
    table = Table(g, [])
    seen = [0, 0]
    total = [0, 0]
    for selected in actual:
        choices = []
        for j, entry in enumerate(entries):
            if table.direct(entry.q) is not None:
                continue
            rewards = [
                v * (1 - 0.98 * (h & s).bit_count() / max(1, h.bit_count()))
                for v, h, s in zip(scores[j], masks[j], seen, strict=True)
            ]
            after = (1 + total[0] + rewards[0]) * (1 + total[1] + rewards[1])
            choices.append((-after, j, rewards))
        _, idx, rewards = min(choices)
        assert selected == idx
        table.add(entries[selected].q)
        for i in (0, 1):
            seen[i] |= masks[idx][i]
            total[i] += rewards[i]
    assert marginal((8, 8), (1, 2)) < marginal((4, 6), (1, 2))
    with pytest.raises(ValueError):
        portfolio(g, entries, -scores, masks, 19, 0.98)


def test_eight_cohorts_must_all_be_present_and_pairwise_unrelated(environment):
    g, ds = environment
    qs = [d.q for d in ds]
    rows = []
    for i in range(len(qs)):
        item = Event(i, i, "pool", (i, -2), str(i), False, False, False, False)
        if all(unrelated(g, qs, item, y) for y in rows):
            rows.append(item)
        if len(rows) == 8:
            break
    assert len(rows) == 8
    batches = [[r] for r in rows]
    assert clique(g, qs, batches, True) == rows
    bad = replace(rows[-1], instance=rows[0].instance)
    assert clique(g, qs, batches[:-1] + [[bad]], True) is None
    bad = replace(rows[-1], context=rows[2].context)
    assert clique(g, qs, batches[:-1] + [[bad]]) is None
    picked = clique(g, qs, batches[:-1] + [[bad, rows[-1]]])
    assert picked == rows and all(unrelated(g, qs, x, y) for x, y in combinations(picked, 2))
    assert clique(g, qs, batches + [[]]) is None


def test_strengthening_is_checked_in_the_right_direction(environment):
    g, entries = environment
    d = next(d for d in entries if len(d.q.premises) >= 2)
    examples = dict(challenges(g, d.q))
    assert examples["complete"] == d.q and not examples["all"].premises
    for i in range(len(d.q.premises)):
        shorter = examples[str(i)]
        assert len(shorter.premises) == len(d.q.premises) - 1
        assert subsumes(shorter, d.q, g.outputs) is not None
    # A proof projecting one of several premises can shed the rest.
    from evolution.terms import normalize

    q, where = normalize(d.q.premises[-1], d.q.premises, d.q.sorts, d.q.dv)
    loose = Derivation(q, (-1 - where[len(d.q.premises) - 1],))
    replay(g, g.blueprints, loose)
    result = reduce_proof(g, loose)
    assert len(result.q.premises) == 1
    assert result.q.goal == result.q.premises[0]
    replay(g, g.blueprints, result)


def test_label_rejects_a_directly_available_application(environment):
    from evolution.known import Inventory
    from reuse.rolemodel import admissible

    g, entries = environment
    idx = len(g.blueprints)
    d = next(t for t in entries if len(t.q.premises) > 0)
    path = (idx, *(-1 - i for i in range(len(d.q.premises))))
    db = rules(g, [d])
    assert not admissible(g, db, Inventory(g, [d.q]), d.q, d, idx, path)
    with pytest.raises(ValueError):
        admissible(g, db, Inventory(g, []), d.q, d, idx, d.path)


def test_revised_and_product_shelves_are_bound_to_their_manifests():
    cfg = read(HERE / "plans/balance.json")
    bank = HERE / "evidence/future"
    _, _, masks, _, cut = library(bank, "nf", cfg)
    assert masks["prior"] == 0
    assert masks["prospect"].bit_count() == cfg["quota"]
    assert masks["book"] == masks["prospect"] | ((1 << cut) - 1)
    for key in ("revised", "balance"):
        with pytest.raises(ValueError):
            library(bank, "nf", {**cfg, key: "incorrect"})


def test_inline_gallery_treats_formulas_as_inert_data():
    rows = [dict(statement="</script><script>void 0</script>")]
    encoded = render(rows).split('id="dataset">', 1)[1].split("</script>", 1)[0]
    assert "<" not in encoded
    assert json.loads(encoded) == rows
