from collections import Counter
from hashlib import sha256
from random import Random

import pytest

from metamath_generator.model import Hypothesis, Theorem
from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, records
from v3.reuse.certify import Certificates
from v3.tokenization.pa_symbols import PASymbolTokenizer
from v3.pipeline.control import propose
from v3.pipeline.dataset import auxiliary_key, epoch, gate, have_grade, preferences, spans, tokens
from v3.pipeline.freeze import HERE, history, pick
from v3.pipeline.measure import teacher, try_have


PILOT = HERE/"pilot"


def test_split_rejects_repeats_and_insufficient_supply():
    rows = [{"id": k, "shape": s} for k, s in zip("12334", "ababb")]
    selected = pick([rows], {"4"}, 2, 1)
    assert {r["shape"] for r in selected} == {"a", "b"}
    assert len({r["id"] for r in selected}) == 2
    with pytest.raises(ValueError, match="short cohort"):
        pick([[{"id": "old", "shape": "x"}]], {"old"}, 1, None)


def test_preferences_are_conditional_and_multi_positive():
    failed = {"won": False, "used": [], "work": 800, "expanded": 24}
    won = {"won": True, "used": [], "work": 500, "expanded": 6}
    labels = ["a", "b", "c"]
    arms = {"base": failed, "a": failed, "b": failed, "c": failed}
    assert preferences(arms, labels, .2) == (None, "unresolved")
    arms.update(a=dict(won, used=["a"]), b=dict(won, used=["b"]))
    assert preferences(arms, labels, .2) == ({"prefer": [1, 2], "over": [0, 3]}, "rescue")
    arms["base"] = won
    assert preferences(arms, labels, .2) == ({"prefer": [0], "over": [3]}, "skip")
    arms["a"]["work"] = 400
    assert preferences(arms, labels, .2) == ({"prefer": [1], "over": [0, 3]}, "save")
    # Equal success, but the preparation step puts the total over the threshold.
    visible = {"prepare": dict(won, work=310), "finish": dict(won, work=100), "consumed": True}
    assert have_grade(visible, won, .2) == "reference"
    assert gate(won, visible) is None and gate(failed, visible) == 1
    assert gate(won, {"prepare": failed}) == 0 and gate(won, {}) is None
    visible["consumed"] = False
    assert have_grade(visible, failed, .2) == "reference"


def test_certified_have_is_discharged_without_new_assumptions():
    # A real training problem. Both the proposal and the original goal are proved
    # starting from just the public hypotheses and the same frozen library.
    data, arms = teacher()
    parser = MetamathParser()
    parser.database = data.db
    types = {f"v{i}": "wff" for i in range(4)}
    data.db.variable_types.update(types)
    def expr(body):
        return parser.parse_expression(["|-", *body.split()])
    facts = ["iff v1 v2", "v3", "iff implies implies v1 v2 v0 v3"]
    case = Theorem("trial", [Hypothesis(str(i), expr(s)) for i, s in enumerate(facts)],
                   expr("v0"), variable_types=types)
    cert = Certificates(data)
    assert propose(arms["full"], case) is not None
    trial = try_have(arms["full"], cert, case, expr("implies v1 v2"), 24, 16000)
    assert trial["consumed"]
    assert trial["prepare"]["expanded"]+trial["finish"]["expanded"] <= 24
    assert trial["prepare"]["work"]+trial["finish"]["work"] <= 16000
    text = "\n".join([data.source.isolated_source(), *data.includes, *cert.fragments.values()])
    proof = TokenDatabase.from_text(text).assertions["reuse_"+trial["finish"]["proof"]]
    assert [" ".join(h.expression[1:]) for h in proof.essential] == facts
    assert proof.expression == ("|-", "v0")
    limited = try_have(arms["full"], cert, case, expr("implies v1 v2"), 2, 16000)
    assert limited["prepare"]["won"] and not limited["finish"]["won"]


def test_pilot_isolation_and_label_accounting():
    report = read(PILOT/"manifest.json")
    for name, digest in report["sha256"].items():
        assert sha256((PILOT/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    blocked = history()
    held_out = set()
    for split in ("validation", "test"):
        questions = records(PILOT/f"{split}.jsonl")
        assert len(questions) == report["cohorts"][split]["size"]
        for q in questions:
            assert set(q) == {"observation", "id"} and q["id"] not in blocked
            blocked.add(q["id"])
            held_out.add(q["id"])
    reviews = {r["id"]: r for r in records(PILOT/"review.jsonl")}
    assert len(reviews) == report["cohorts"]["train"]["size"] and blocked.isdisjoint(reviews)
    rows = records(PILOT/"train.jsonl")
    for r in rows+records(PILOT/"warmup.jsonl"):
        formula = r["target"].get("formula", r.get("proposal"))
        if formula:
            assert auxiliary_key(r["observation"], formula) not in held_out
    assert Counter(r["task"] for r in rows) == report["samples"]["by_task"]
    weights = Counter()
    for r in rows:
        m = r["metadata"]
        assert m["id"] not in blocked and m["evidence"] != "reference"
        weights[m["id"]] += m["weight"]
        if r["task"] == "have":
            assert r["target"]["spans"] == spans(r["observation"], r["target"]["formula"])
        if m["origin"] == "arithmetic":
            assert m["evidence"] == "term_deletion"
            continue
        audit = reviews[m["id"]]
        assert r["observation"] == audit["observation"]
        if r["task"] == "retrieve":
            assert not set(r["target"]["prefer"]) & set(r["target"]["over"])
            for i in r["target"]["prefer"]:
                if i:
                    proof, _, _, used = audit["singles"][i-1]
                    assert proof and used
        elif r["task"] == "gate":
            assert gate(audit["full"], audit["visible"]) == r["target"]["choose"]
        else:
            assert audit["have"]["consumed"] and audit["have"]["finish"]["proof"] == m["proof"]
    assert len(weights) == report["samples"]["distinct_primary"]
    assert all(w == pytest.approx(1) for k, w in weights.items() if k in reviews)
    # Arithmetic keeps the published joint weighting over goal and method.
    arithmetic_weights = [w for k, w in weights.items() if k not in reviews]
    assert sum(arithmetic_weights) == pytest.approx(len(arithmetic_weights))
    assert all(.5 <= w <= 3 for w in arithmetic_weights)


def test_tokenization_and_catalog_permutation():
    tokenizer = PASymbolTokenizer(parse(SOURCE))
    rows = records(PILOT/"train.jsonl")
    assert len(list(epoch(PILOT, tokenizer, 5))) == len(rows)
    assert len(list(epoch(PILOT, tokenizer, 5, warmup=True))) == read(PILOT/"manifest.json")["samples"]["warmup"]
    row = next(r for r in rows if r["task"] == "retrieve" and 0 not in r["target"]["prefer"])
    catalog = read(PILOT/"catalog.json")
    a, b = (tokens(row, catalog, tokenizer, Random(seed)) for seed in (1, 2))
    assert a["inputs"]["state"] == b["inputs"]["state"]
    assert a["inputs"]["candidates"] != b["inputs"]["candidates"]
    assert "rl-" not in tokenizer.decode(a["inputs"]["state"])
    def chosen(example):
        return {tuple(example["inputs"]["candidates"][i-1]) for i in example["target"]["prefer"]}
    assert chosen(a) == chosen(b)
    bad = dict(row, observation=dict(row["observation"], proof="teacher leak"))
    with pytest.raises(ValueError, match="observation"):
        tokens(bad, catalog, tokenizer, Random(3))
