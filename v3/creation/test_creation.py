"""The archived comparison can be checked without the local checkpoints or new proof graphs."""

from collections import Counter
import pytest

from v3.creation.data import training, training_keys, PLAN, HERE, signature
from v3.creation.evaluate import within
from v3.creation.report import outcome, challenge_hit, paired, summarize
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key, spans
from v3.reuse.assets import records, checksum, write

RESULTS = HERE / "results"


def test_cohorts_and_initialization(tmp_path):
    info = read(RESULTS / "results.json")
    assert info["plan"] == PLAN
    assert info["models"]["plan"] == checksum(HERE / "plan.json")
    pools = training()
    assert {a: len(v) for a, v in pools.items()} == {
        "original": 49,
        "feedback": 144,
        "diverse": 54,
        "legacy": 465,
    }
    assert PLAN["encoder"] == read(HERE.parent / "rounds/results/summary.json")["val2"]["checkpoint"]
    for a, rows in pools.items():
        file = tmp_path / (a + ".jsonl")
        write(file, rows)
        assert checksum(file) == info["models"]["train"][a]["sha256"]
        if a != "legacy":
            assert all(not r["target"]["spans"] for r in rows)
    for seed in PLAN["seeds"]:
        group = [info["models"]["runs"][f"{a}-{seed}"] for a in pools]
        assert len({r["initial"] for r in group}) == 1
        assert {r["seen"] for r in group} == {PLAN["updates"] * PLAN["batch"]}
        assert len({r["parameters"] for r in group}) == 1
        assert all(r["distinct_examples"] == r["examples"] and r["updates"] == PLAN["updates"] for r in group)


def test_published_trials_and_never_train_on_holdout():
    info = read(RESULTS / "results.json")
    for file, h in info["hashes"].items():
        assert checksum(RESULTS / file) == h
    pools = training()
    blocked = training_keys(pools)
    public = records(RESULTS / "questions.jsonl")
    ledger = records(RESULTS / "ledger.jsonl")
    seen = set()
    for q, r in zip(public, ledger, strict=True):
        obs = q["observation"]
        assert set(q) == {"id", "family", "split", "observation"}
        assert set(obs) == {"goal", "premises", "variable_types", "disjoints", "proved_intermediates"}
        assert q["id"] == r["id"] == auxiliary_key(obs, obs["goal"])
        assert q["id"] not in seen and q["id"] not in blocked and not obs["proved_intermediates"]
        seen.add(q["id"])
        if q["split"] == "hard":
            assert auxiliary_key(obs, r["hint"]) not in blocked
            assert r["results"]["challenge"]["direct"]["won"] is False
        for policy, answers in r["results"].items():
            for method, decision in answers.items():
                assert within((decision["expanded"], decision["work"]), PLAN[policy + "_budget"])
                assert decision["won"] == bool(decision["proof"])
                if "-" in method and decision["formula"]:
                    assert not spans(obs, decision["formula"])
                if decision["used"]:
                    assert decision["won"] and decision["prepared"]
    assert all(k["verification"]["status"] == "passed" for k in info["verification"].values())
    for policy in ("primary", "secondary", "challenge"):
        qs = [r for r in ledger if policy in r["results"]]
        assert info[policy]["arms"] == summarize(qs, policy)["arms"]
        assert paired(qs, policy, "feedback", "original") == info[policy]["paired"]["feedback-original"]


def test_joint_budget_and_ranking():
    first = {"expanded": 16, "work": 10000, "won": False, "proof": None}
    hint = {"expanded": 8, "work": 6000, "won": True, "consumed": True, "proof": "x", "prepare": "y"}
    row = {
        "choices": {"model": ["f"]},
        "direct": {"primary_first": first, "primary_budget": first},
        "trials": {"primary": {"f": hint}, "challenge": {"f": hint}},
    }
    assert outcome(row, "primary", "model")["work"] == 16000
    assert challenge_hit(row, "model") == (1, "f")
    hint["work"] += 1
    with pytest.raises(ValueError):
        outcome(row, "primary", "model")
    hint["work"] = 6000
    hint["expanded"] += 1
    with pytest.raises(ValueError):
        outcome(row, "primary", "model")
    hint["consumed"] = False
    with pytest.raises(ValueError):
        challenge_hit(row, "model")


def test_shape_retains_variable_roles():
    obs = {"variable_types": {"v0": "term", "v1": "term", "v2": "var"}}
    assert signature(obs, "= v0 v1") == signature(obs, "= v1 v0")
    assert signature(obs, "= v0 v1") != signature(obs, "= v0 v0")
    assert signature(obs, "= v0 v1") != signature(obs, "= v0 v2")


def test_sampling_and_grammar():
    torch = pytest.importorskip("torch")
    from v3.creation.train import schedule
    from v3.creation.decode import tables, beam, proposals
    from v3.rounds.model import Codec
    from v3.reuse.search import Index
    from metamath_generator.parser import parse
    from v3.reuse.assets import SOURCE

    for size in [49, 54, 144, 465]:
        seq = schedule(size, 18013)
        counts = Counter(seq)
        assert len(seq) == PLAN["updates"] * PLAN["batch"]
        assert len(counts) == size and max(counts.values()) - min(counts.values()) <= 1
    codec = Codec()
    obs = {"goal": "= v0 0", "premises": [], "proved_intermediates": [], "variable_types": {"v0": "term"}}
    states = [obs]
    words, tab = tables(Index(parse(SOURCE), []), codec, states, "cpu")

    # A high-scoring legal equality must win over the illegal symbol and the visible goal.
    class Fixed:
        def generate(self, memory, mask, ids):
            nxt = ["=", "+", "v0", "0", "0"]
            x = torch.full((ids.size(0), 1, len(codec.tok)), -100.0)
            x[:, :, codec.ids["v1"]] = 10
            x[:, :, codec.ids[nxt[min(len(nxt) - 1, ids.shape[1] - 1)]]] = 8
            return x

    old = torch.get_num_threads()
    try:
        torch.set_num_threads(1)
        finals = beam(Fixed(), codec, torch.zeros((1, 1, 1)), torch.zeros(1, 1, dtype=torch.bool), tab, "cpu")
        candidates = proposals(states, words, finals)[0]
    finally:
        torch.set_num_threads(old)
    assert candidates[0] == "= + v0 0 0"
    assert all(not spans(obs, c) and "v1" not in c.split() for c in candidates)
