"""Regression tests for proof extraction, sampler visibility and diversity accounting."""

from collections import Counter
from pathlib import Path

import pytest

from metamath_generator.token_mm import TokenDatabase, TokenMMError
from v3.extraction.diversity import OneStep, expand, templates
from v3.extraction.extract import JOIN, K2, build
from v3.extraction.report import matched, rare, stratified
from v3.extraction.study import generate, library, sampler, visible
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE


@pytest.fixture(scope="module")
def pa(tmp_path_factory):
    path = tmp_path_factory.mktemp("extraction") / "pa"
    build(path)
    return path


def test_derived_rules(pa):
    db, meta = library(pa)
    original = TokenDatabase.from_file(SOURCE)
    assert {k: r for k, r in db.assertions.items() if r.kind == "$a"} == original.assertions
    assert len(set(visible(meta, "multi")) - set(meta["source"])) == 58
    assert len({r["key"] for r in meta["rules"].values()}) == len(meta["rules"])
    for name, r in meta["rules"].items():
        rule = db.assertions[name]
        parent = original.assertions[r["source"]]
        assert rule.kind == "$p" and rule.disjoints == parent.disjoints
        assert rule.variable_types == parent.variable_types
        assert [h.expression for h in rule.essential[: len(parent.essential)]] == [
            h.expression for h in parent.essential
        ]

    def judgment(label):
        a = db.assertions[label]
        return [" ".join(h.expression) for h in a.essential], " ".join(a.expression)

    assert judgment("xr-eq-trans-imp") == (["|- = s t", "|- = t u"], "|- = s u")
    assert judgment("xr-df-between-reverse") == (["|- le a b", "|- le b c"], "|- between a b c")
    assert judgment("xr-alpha_1-reverse") == (
        ["|- implies phi iff psi chi", "|- phi", "|- quant x chi"],
        "|- quant x psi",
    )
    assert len(db.assertions["xr-induction-imp"].disjoints) == 2


@pytest.mark.parametrize(
    "before,after",
    [
        (
            "xr-eq-trans-imp-e0 xr-eq-trans-imp-e1 xr-and-intro",
            "xr-eq-trans-imp-e1 xr-eq-trans-imp-e0 xr-and-intro",
        ),
        ("xr-induction-imp-f2 $f wff phi $.\n$d phi x $.", "xr-induction-imp-f2 $f wff phi $."),
    ],
)
def test_corruption_rejected(pa, before, after):
    mm = (pa / "rules.mm").read_text(encoding="utf8")
    assert mm.count(before) == 1
    with pytest.raises(TokenMMError):
        TokenDatabase.from_text(mm.replace(before, after))


def test_expansion_and_shortcuts(pa):
    db, meta = library(pa)
    label = "xr-eq-trans-imp"
    t = db.assertions[label]
    assert not OneStep(db, visible(meta, "base")).check(t)
    assert OneStep(db, visible(meta, "multi")).check(t)
    trees = templates(db)
    short = expand(trees, set(visible(meta, "multi")))(label, 2)
    long = expand(trees, set(meta["source"]))(label, 2)
    assert short.rules == {label} and short.topology != long.topology
    assert long.root == "ax-mp" and "eq-trans" in long.rules
    assert not any(k.startswith("xr-") for k in long.rules)


def test_staged_generation(pa):
    _, meta = library(pa)
    g = sampler(pa, "staged", 9029)
    assert not any(set(f.proof) & meta["rules"].keys() for f in g.pool)
    assert JOIN not in g.assertions
    assert sampler(pa, "unseeded", 9029).pool == g.pool
    assert any(set(f.proof) & meta["rules"].keys() for f in sampler(pa, "multi", 9029).pool)
    baseline = sampler(pa, "base", 9029).generate(30)
    rows = g.generate(60)
    assert g.stats["attempts"] == 60
    assert rows[: len(baseline)] == baseline
    assert any(set(r.proof) & meta["rules"].keys() for r in rows)
    assert not any(JOIN in r.proof for r in rows)
    generate((pa, "staged", 10009, 30, None))
    path = pa / "staged" / "10009"
    assert read(path / "run.json")["verification"] == "internal"
    assert TokenDatabase.from_file(path / "generated.mm").verified_proofs > meta["verified"]


def test_archive_visibility(tmp_path):
    folder = tmp_path / "k2"
    build(folder, K2)
    db, meta = library(folder)
    before = set(visible(meta, "base"))
    assert len([k for k in before if db.assertions[k].kind == "$p"]) == 33
    hidden = set(db.assertions) - set(visible(meta, "all"))
    assert len(hidden) == 28 and JOIN in hidden
    assert not hidden.intersection(sampler(folder, "multi", 9029).assertions)
    added = set(visible(meta, "staged")) - set(visible(meta, "staged_axioms"))
    assert len(added) == 40
    assert set(visible(meta, "staged_axioms")) == set(visible(meta, "axioms"))
    assert set(visible(meta, "staged")) == set(visible(meta, "unseeded"))
    assert Counter(meta["rules"][k]["arity"] for k in added) == {2: 10, 3: 20, 4: 10}
    assert all(meta["rules"][k]["source"] in before and meta["rules"][k]["kind"] == "$p" for k in added)
    with (folder / "rules.mm").open("a", encoding="utf8") as out:
        out.write("\n")
    with pytest.raises(ValueError, match="modified"):
        library(folder)


def test_equal_size_and_matched_counts():
    rows = [
        dict.fromkeys(("goal", "topology", "kernel", "axiom_set"), v) | {"problem": i, "hypotheses": h}
        for i, (v, h) in enumerate([("a", 0), ("a", 1), ("b", 1)])
    ]
    assert rare(rows, "goal", 2) == 1.67
    assert stratified(rows, {0: 1, 1: 1}, "goal") == 1.5
    data = matched(rows + [rows[2]], rows[:2])
    assert data["draw"] == 2 and data["arm"]["goal"] == 1.5 and data["base"]["goal"] == 1
    assert rare([], "goal", 0) == 0
    with pytest.raises(ValueError):
        rare(rows, "goal", 4)


def test_published_certificates(pa):
    root = Path(__file__).parent
    results = read(root / "results.json")
    assert not set(results["discovery"]["seeds"]) & set(results["confirmation"]["seeds"])
    assert results["confirmation"]["libraries"]["pa"]["library"] == library(pa)[1]["sha256"]
    for example in read(root / "examples.json"):
        run, family, arm, seed = example["batch"].split("/")
        phase = results[run]
        proofs = phase["libraries"][family]["arms"][arm]["proofs"]
        assert proofs[phase["seeds"].index(int(seed))] == example["sha256"]
        assert example["metadata"]["id"] == example["metrics"]["id"] == example["trace"]["id"]
        assert example["metrics"]["typed"] and example["metrics"]["novel"]
