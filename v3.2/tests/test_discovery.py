"""Small tests exercise the public solver on randomly obtained cases."""

from random import Random
from types import SimpleNamespace
import pytest
from discovery.behavior import Sketch, draws, enrich, partitions, universe, sample
from discovery.bundle import safe, TRACKS
from discovery.cascade import expose
from discovery.core import Arena, Claim, Game, freeze, size
from discovery.finite import Agenda
from discovery.frame import constructors
from discovery.interfaces import Tools
from discovery.mutate import Sampler, Proposal
from discovery.official import confirmed
from discovery.paths import Renderer
from discovery.records import checksum, read, load, write
from discovery.revisit import solve_task
from discovery.rotation import rotations
from discovery.showcase import check
from discovery.search import legal
from discovery.features import Codec


def test_portable_certificate(evidence):
    path = evidence / "discoveries.mm"
    info = check(path)
    assert info["proofs"] == confirmed(path)["proofs"] == 88
    assert info["judgments"] == 127 and info["removed"] == 40
    report = read(path.with_suffix(".json"))
    assert len(report["roots"]) == 6
    for n in report["roots"]:
        origin = report["proof_dag"][n]["origin"]
        q = Claim.read(origin["q"])
        assert not q.facts and not q.distinct
        assert all(t == "term" for x, t in q.types)
        assert origin["closure"] > 1


def test_reject_modified_ledger(evidence, tmp_path):
    receipt = read(evidence / "discoveries.verified.json")
    dest = tmp_path / "altered.mm"
    dest.write_text("replaced", encoding="ascii")
    write(dest.with_suffix(".verified.json"), receipt)
    with pytest.raises(ValueError):
        confirmed(dest)


@pytest.mark.parametrize(
    "name",
    [
        "../file.json",
        "C:/run.mm",
        "/run.mm",
        "a\\b.json",
        "AUX.txt",
        "com1.mm",
        "a.exe",
        "root//b.mm",
        "x/./x.mm",
    ],
)
def test_reject_unsafe_archive_members(name):
    assert not safe(name)


def test_partition_and_shape_generator():
    assert set(partitions(5, 2)) == {(1, 4), (2, 3), (3, 2), (4, 1)}
    assert list(partitions(0, 0)) == [()]
    assert list(partitions(1, 0)) == []
    ops = [("c", 0), ("f", 1), ("r", 2)]
    terms = list(universe(ops, 6))
    assert len(terms) > 10 and len(set(terms)) == len(terms)
    assert all(size(t) <= 6 for t in terms)
    assert [size(t) for t in terms] == sorted(map(size, terms))
    assert list(universe(ops, 4, 5)) == terms[:5]
    assert list(universe([("q", 1)], 4)) == []
    a = list(draws(ops, ["v", "w"], Random(7), 500, 9))
    assert a == list(draws(ops, ["v", "w"], Random(7), 500, 9))
    assert len(set(a)) > 50 and max(map(size, a)) <= 9


def test_frozen_trajectories(study):
    baseline = confirmed(study / "autoBasis/relay.mm")["sha256"]
    assert not any(v.startswith("closed.") for v in read(study / "autoBasis/base.json")["paths"])
    for group in TRACKS:
        chain = read(study / group / "lineage.json")
        assert len(chain["rounds"]) == 6
        last = baseline
        earlier = set()
        for i, row in enumerate(chain["rounds"], 1):
            assert row["generation"] == i and row["input"] == last
            assert row["attempted"] == 75000
            assert len(row["kept"]) <= 12
            for lab in row["kept"]:
                entry = chain["retained"][lab]
                assert set(entry["earlier"]) <= earlier
                assert entry["generation"] == i
            earlier.update(row["kept"])
            last = row["output"]
            assert confirmed(study / group / f"shelf{i}/snapshot.mm")["sha256"] == last
        assert chain["retained"].keys() == earlier
        assert chain["depth"] >= 3


@pytest.fixture(scope="module")
def agenda(relay):
    return Agenda(Tools(relay))


def test_grammar_derived_proposals(agenda):
    for mode in ("grammar", "mutation", "shuffle", "wiring", "independent", "graft"):
        data = list(Sampler(agenda.tools, 42).sample(90, [mode]))
        assert data and data == list(Sampler(agenda.tools, 42).sample(90, [mode]))
        assert all(item.mode == mode for _, item in data)
        assert all(item.source in agenda.tools.lib.labels for _, item in data)


def test_ground_sketch_only_ranks(agenda):
    lib = agenda.tools.lib
    candidates = [(h, t) for h, t in agenda.relations.items() if Renderer(agenda, h).ready]
    assert candidates
    for h, t in candidates:
        rel = Renderer(agenda, h)
        ops = [
            (op, len(args))
            for op, out, args in constructors(lib)
            if out == t and all(v == t for v in args)
        ]
        ground = Sketch(lib, rel, universe(ops, 6), ())
        if not ground.best:
            continue
        after = enrich(ground, agenda, rel, h, t, 3)
        assert after.brief["added"] >= 0
        assert len(ground.best) >= 2 and len(ground.best) < len(ground.values)
        for item in ground.values:
            assert ground.lookup(item) == ground.lookup(ground.values[ground.lookup(item)])
        assert set(ground.values) <= set(after.values)
        domain = set(ground.values)
        assert not any(isinstance(n, Claim) for n in domain)
        break
    else:
        pytest.fail("no finite probe domain")


def test_reproduce_first_independent_discovery(agenda, study):
    state = read(study / "corrected/batch1/summary.json")
    config = SimpleNamespace(**state)
    tables, cases = sample(agenda, config, state["seed"])
    expected = [
        r for r in load(study / "corrected/batch1/ledger.jsonl.gz") if r["seed"] == state["seed"]
    ]
    assert tables[0]["ground"]["added"] > 0
    assert [r["id"] for r in cases] == [r["id"] for r in expected]
    row = next(r for r in expected if r["trials"][-1]["mode"] == "structural")
    proposal = row["trials"][0]["source"]
    item = Proposal(**{k: freeze(v) for k, v in proposal.items()})
    assert next(rotations(item, agenda.tools.lib)) == item
    q = Claim.read(row["q"])
    assert expose(agenda, item)[0] == q
    case = dict(
        q=row["q"], source=proposal, config={k: state[k] for k in ("cap", "rounds", "preference")}
    )
    result = solve_task(agenda, case)
    assert list(result["steps"]) == row["trials"][-1]["steps"]
    assert Game(agenda.tools.lib, q).complete(result["steps"])
    assert not Game(agenda.tools.lib, q).complete(result["steps"][1:])


def test_dynamic_rule_bank_and_mask(study, relay, evidence):
    import torch
    import numpy as np
    from discovery.fit import fingerprint
    from discovery.evaluate import Model
    from discovery.network import restore
    from discovery.features import allocate, insert
    from discovery.network import prepare

    global_lib = Arena(study / "autoBasis", study / "corrected/shelf6/snapshot.mm")
    old = Codec(relay)
    new = Codec(global_lib)
    assert old.fingerprint == new.fingerprint and old.vocab == new.vocab
    assert len(new.labels) == len(old.labels) + 12
    assert new.schema.shape[0] == len(new.labels) + 1
    assert not any(n.startswith("closed.") for n in old.labels)
    path = evidence / "F.npz"
    info = read(path.with_suffix(".json"))
    assert checksum(path) == info["sha256"]
    with pytest.raises(ValueError):
        restore(path, "cpu", "bad-codec")
    model = Model(global_lib, path, "cpu")
    assert fingerprint(model.net) == info["source"]["hash"]
    case = next(load(study / "joint/panel.jsonl.gz"))
    game = Game(global_lib, Claim.read(case["q"]))
    opts, work, cut = legal(game, game.root, 16000, shortcuts=True)
    assert opts and 0 < work <= 16000 and not cut
    entry = model.codec.features(game, game.root, opts)
    digits = model.scores([(entry, opts)])[0]
    assert len(digits) == len(opts) and np.isfinite(digits).all()
    x = allocate(1, len(entry[0]), len(opts) + 2)
    insert(x, 0, entry)
    with torch.inference_mode():
        logits, _, _ = model.net(**prepare(x, model.device), bank=model.bank)
    assert torch.all(logits[0, -2:] <= -9000)
    assert torch.allclose(logits[0, :-2], torch.tensor(digits), atol=1e-4)


def test_survey_integrity(study):
    for panel in ("survey", "joint", "scale"):
        meta = read(study / panel / "summary.json")
        rows = list(load(study / panel / "panel.jsonl.gz"))
        assert meta["queries"] == checksum(study / panel / "panel.jsonl.gz")
        assert len(rows) == len({v["id"] for v in rows}) == meta["n"] > 0
        if panel == "scale":
            assert min(len(Claim.read(row["q"]).types) for row in rows) >= 4
        for label in meta["libraries"]:
            attempts = list(load(study / (panel + "Run") / (label + ".jsonl.gz")))
            assert [c["id"] for c in rows] == [r["id"] for r in attempts]
            assert not any("direct" in r["trials"] for r in attempts)
