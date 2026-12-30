"""Checks derived solely from the released data, without training or official binaries."""

from collections import Counter
from pathlib import Path

import pytest
from evolution.counteraudit import diagnostic, summarize
from evolution.demand import MASKS
from evolution.ledger import read
from evolution.release import hashes
from evolution.terms import Clause

ROOT = Path(__file__).resolve().parents[1] / "evidence"
DATA = ROOT / "results"


def test_file_hashes_and_no_machine_checkpoints():
    info = hashes(ROOT)
    assert read(ROOT / "integrity.json") == info
    for name in ("pt", "pth", "ckpt"):
        assert not list(ROOT.rglob("*." + name))
    assert set(read(ROOT / "inputs.json")) == {
        path.name for path in (ROOT / "core").iterdir() if path.is_dir()
    }


@pytest.mark.parametrize("study", ["fair", "testOpen", "stress", "reach"])
def test_every_public_question_is_accounted_for(study):
    source = ROOT / "benchmarks" / study
    batches = read(source / "batches.json")
    summary = read(DATA / (study + "Summary.json.gz"))
    total = Counter()
    assert set(batches) == set(summary["systems"]["all"])
    for n, rows in batches.items():
        q = read(source / (n + ".json.gz"))
        assert len(q) == len({Clause.read(x).tag() for x in q})
        assert len(q) == sum(count for seed, count in rows)
        samples = sorted([b for b in summary["samples"] if b["name"] == n], key=lambda b: b["seed"])
        assert [[b["seed"], len(b["samples"])] for b in samples] == rows
        for i, k in enumerate(summary["field_order"]):
            solved = sum(s["results"][i] for b in samples for s in b["samples"])
            totals = summary["systems"]["all"][n][k]
            assert (solved, len(q)) == (totals["solved"], totals["n"])
            total[k] += solved
    for k, wins in total.items():
        assert wins == summary["overall"]["all"][k]["solved"]


def test_allocation_always_uses_the_same_attempt_budget():
    strict = read(DATA / "openStrict.json.gz")
    columns = ["policywide_" + suffix for suffix in ("feedback", "uniform", "short", "scarce", "model")]
    assert [strict["total"][k]["complete"] for k in columns] == [428, 314, 195, 304, 293]
    for cell in strict["by_seed"].values():
        assert len({cell[k]["n"] for k in columns}) == 1
        assert len({cell["new_" + k]["n"] for k in columns}) == 1
        assert all(cell[k]["complete"] <= cell[k]["solved"] <= cell[k]["n"] for k in columns)


def test_open_cases_match_actual_test_questions():
    source = ROOT / "benchmarks" / "testOpen"
    catalog = read(ROOT / "discoveries/catalog.json")
    strict = read(DATA / "openStrict.json.gz")
    verified = set()
    for n, batches in read(source / "batches.json").items():
        public = read(source / (n + ".json.gz"))
        index = {}
        offset = 0
        for seed, count in batches:
            index[seed] = offset
            offset += count
        rows = read(ROOT / "discoveries" / n / "theorems.json.gz")
        assert len(rows) == catalog["system"][n]["check"]["proofs"]
        for t in rows:
            assert t["derivation"][0] == public[index[t["seed"]] + t["index"]]
            entry = n, t["seed"], t["index"], t["mechanism"]
            assert entry not in verified
            verified.add(entry)
    assert verified == set(map(tuple, strict["wins"]["policywide"]))


def test_counterfactual_upper_bounds_include_ties():
    # All singletons tie, but just one pair succeeds.
    x = diagnostic([0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0])
    assert x["additive60"] == 10
    assert x["oracle"] == x["best_tie"] == x["sometimes_better"] == 1
    assert x["always_better"] == 0
    # The highest singletons are in positions 0 and 1, but only pair 2+3 works well.
    x = diagnostic([0, 2, 2, 0, 0, 1, 1, 1, 1, 1, 3])
    assert x["always_better"] == 1 and x["oracle"] == 3 and x["additive60"] == 60
    with pytest.raises(ValueError):
        diagnostic([1, 1, 1])


@pytest.mark.parametrize("study", ["contact", "demand", "context"])
def test_intervention_commitments(study):
    detail = read(DATA / "crosscheck.json.gz")
    assert detail["masks"] == MASKS
    obj = read(DATA / (study + ".json.gz"))
    primary = obj["endpoints"]["0"] if study == "demand" else obj
    sets = detail["studies"][study]
    data = sets["second"]["records"]
    total = summarize(data)
    assert total == sets["second"]["totals"]
    for label, count in total.items():
        if label.startswith("policy_"):
            assert count == primary["totals"][label[7:]]
    assert total["oracle"] * 60 >= total["additive60"]
    assert total["best_tie"] <= total["oracle"]
    assert sum(row["n"] for row in primary["rows"]) == total["n"]
    assert len({len(v) for v in data.values()}) == 1
    for i, row in enumerate(primary["rows"]):
        combined = Counter()
        for group in data.values():
            chosen = group[i]
            combined["n"] += chosen["n"]
            for name, m in chosen["policy"].items():
                combined[name] += chosen["wins"][MASKS.index(m)]
        assert all(row[k] == v for k, v in combined.items())


def test_premise_counterexamples_recompile():
    from evolution.premises import audit

    study = read(DATA / "premises.json.gz")
    audit(ROOT, study)
    assert study["totals"]["redundant"] == 21
    assert study["totals"]["all_removed"] == 7
    assert study["totals"]["conditional"] == 514
