from collections import Counter
from pathlib import Path
from shutil import copyfile

import pytest
from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key, spans
from v3.pipeline.freeze import history
from v3.pipeline.measure import teacher
from v3.reuse.assets import SOURCE, checksum, records
from v3.reuse.credit import utility
from v3.reuse.search import Indexed
from v3.rounds.algebra import extend
from v3.rounds.audit_generation import legacy, shortcuts
from v3.rounds.data import PILOT, public_state
from v3.rounds.next_round import snapshot
from v3.rounds.promote import compare


RESULTS = Path(__file__).parent / "results"


def test_training_sources_exclude_template_panels():
    audit = read(RESULTS.parent / "generation-audit.json")
    primary = records(RESULTS / "train.jsonl")
    warmup = records(RESULTS / "warmup.jsonl")
    directed = records(RESULTS / "directed.jsonl")
    ids = {r["metadata"]["id"] for r in primary + warmup}
    assert len(ids) == audit["all_training_questions"]
    assert ids.isdisjoint(r["metadata"]["id"] for r in directed)
    assert shortcuts(directed) == audit["posthoc_shortcut_hits"]
    assert Counter(r["metadata"]["origin"] for r in primary) == audit["primary"]
    assert Counter(r["metadata"]["evidence"] for r in warmup) == audit["weak"]
    assert legacy([r for r in primary if r["metadata"]["origin"] == "arithmetic"]) == audit["legacy"]
    assert all(r["metadata"]["origin"] == "generic" for r in primary if r["task"] in ("gate", "retrieve"))


def test_published_hashes_and_no_supervised_holdout():
    s = read(RESULTS / "summary.json")
    for name, digest in s["files"].items():
        assert checksum(RESULTS / name) == digest
    ledger = records(RESULTS / "ledger.jsonl")
    held = {q["id"] for q in ledger}
    assert len(held) == len(ledger) == 816
    previous = history({"exclude_pilot": True})
    for name in ("review", "validation", "test"):
        assert {r["id"] for r in records(PILOT / (name + ".jsonl"))} <= previous
    for file in ("train", "warmup", "directed"):
        for r in records(RESULTS / (file + ".jsonl")):
            obs = r["observation"]
            assert set(obs) == {"variable_types", "goal", "premises", "proved_intermediates", "disjoints"}
            assert r["metadata"]["id"] not in held
            text = r["target"].get("formula", r.get("proposal"))
            if text:
                assert auxiliary_key(obs, text) not in held
            if r["task"] == "have":
                assert spans(obs, text) == r["target"]["spans"]
    assert Counter(r["task"] for r in records(RESULTS / "train.jsonl")) == {
        "gate": 242,
        "retrieve": 232,
        "have": 465,
    }


def test_induction_positions_after_numbering_and_witness_terms():
    rows = records(RESULTS / "directed.jsonl")
    assert len({r["metadata"]["id"] for r in rows}) == 72
    assert Counter(r["target"]["variable"] for r in rows if r["task"] == "induct") == {"v0": 24, "v1": 24}
    for r in rows:
        assert auxiliary_key(r["observation"], r["observation"]["goal"]) == r["metadata"]["id"]
        if r["task"] == "witness":
            assert r["target"]["op"] == "WITNESS"
            assert not spans(r["observation"], r["target"]["term"])


def test_replay_arithmetic_interfaces():
    old, new, body = extend(parse(SOURCE))
    assert len(old) == 27 and len(new) == 8
    assert "$a " not in body and body.count("$p ") == len(new)
    assert body == (RESULTS / "algebra/extension.mm").read_text(encoding="utf8")
    usage = read(RESULTS / "summary.json")["arithmetic"]["batches"]["new"]["usage"]
    assert {r.name for r in new.values()} == set(usage)


def test_snapshot_hides_support_and_rejects_edits(tmp_path):
    folder = RESULTS / "promote/k2"
    active, names = snapshot(folder)
    source = TokenDatabase.from_file(SOURCE)
    full = TokenDatabase.from_file(folder / "proofs.mm")
    assert len(names) == 33 and set(active.assertions) == set(source.assertions) | set(names)
    assert set(full.assertions) > set(active.assertions)
    assert names[:-1] == [r["name"] for r in read(RESULTS / "catalog.json")]
    info = read(RESULTS / "promote/results.json")
    assert public_key(active.assertions[names[-1]]) == info["credit"][names[-1]]["problem"]
    assert read(RESULTS / "summary.json")["next"]["k2"]["library"] == checksum(folder / "proofs.mm")
    copyfile(folder / "manifest.json", tmp_path / "manifest.json")
    (tmp_path / "proofs.mm").write_text("changed", encoding="ascii")
    with pytest.raises(ValueError, match="changed library"):
        snapshot(tmp_path)


def test_work_accounting_and_paired_report():
    a = {"won": True, "expanded": 4, "work": 1200}
    b = {"won": True, "expanded": 4, "checks": 900, "instances": 300}
    assert utility(a) == utility(b)
    assert compare([a], [b])["delta"] == 0
    ledger = records(RESULTS / "ledger.jsonl")
    summary = read(RESULTS / "summary.json")
    for panel in ("val2", "test", "confirm"):
        rows = [r for r in ledger if r["panel"] == panel]
        for r in rows:
            assert ("gate" in r["won"]) == (r["route"] in r["won"])
            assert max(r["work"].values()) <= 16000
        for arm, s in summary[panel]["against_full"].items():
            assert sum(arm in r["won"] for r in rows) == s["wins"]
            assert sum(arm in r["won"] and "full" not in r["won"] for r in rows) == s["gains"]
            assert sum(arm not in r["won"] and "full" in r["won"] for r in rows) == s["losses"]


def test_dynamic_pointer_and_grammar():
    torch = pytest.importorskip("torch")
    from v3.rounds.model import Codec, Decisions, WIDTH, preference_loss
    from v3.rounds.formula import grammar

    codec = Codec()
    model = Decisions(len(codec.tok)).eval()
    states = torch.randn(2, WIDTH)
    bank = torch.randn(33, WIDTH)
    shuffled = torch.randperm(33)
    scores = model.retrieve(states, bank)
    assert scores.shape == (2, 34)
    torch.testing.assert_close(
        model.retrieve(states, bank[shuffled]), scores[:, torch.cat([torch.tensor([0]), 1 + shuffled])]
    )
    logits = torch.tensor([[0.0, 1.0, 4.0]], requires_grad=True)
    loss = preference_loss(logits, torch.tensor([[False, True, False]]), torch.tensor([[True, False, False]]))
    loss.sum().backward()
    assert logits.grad[0, 2] == 0 and logits.grad[0, 0] > 0 and logits.grad[0, 1] < 0
    item = next(r for r in records(RESULTS / "ledger.jsonl") if "example" in r)
    obs = item["example"]["observation"]
    data, arms = teacher()
    parser = MetamathParser()
    parser.database = data.db
    t = public_state(obs, parser, item["id"])
    assert Indexed(arms["full"], t).accepts(t.conclusion.args[0], "wff")
    productions = grammar(arms["full"], t.variable_types)
    need = ["wff"]
    for token in item["example"]["formula"].split():
        need.extend(reversed(productions[need.pop()][token]))
    assert not need
    assert "v50" not in productions["term"]
