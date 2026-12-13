import json
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest
from metamath_generator.parser import parse
from pa_prover_v21.kernel import N
from v3.research.induction import SOURCE
from v3.depth.certificates import Certificates
from v3.depth.divisibility import div, theorem
from v3.depth.panel import add, generate
from v3.depth.search import Step, proof_stats, public_terms, solve, vocabulary
from v3.depth.training import examples, wall_sequences
from v3.depth.wall import generating_proof, hints_for
from v3.depth.study import extend
from v3.depth.audit import expression


def test_layer_depth_and_premise_order():
    for order in ("forward", "reverse"):
        t = generate("horn", 8, order).target
        terms = set(public_terms(t))
        assert solve(t, terms, 7)[0] is None
        p, r = solve(t, terms, 8)
        assert p.goal == t.conclusion.args[0] and r["depth"] == 8
        assert solve(replace(t, hypotheses=t.hypotheses[1:]), terms)[0] is None


def test_branching_does_not_increase_proof_depth():
    for variant, should_close in (("plain", True), ("branching", False)):
        t = generate("relay", 8, variant).target
        terms = set(public_terms(t))
        p, r = solve(t, terms)
        assert r["depth"] == r["witness_depth"] == 16
        assert (solve(t, terms, max_firings=32)[0] is not None) == should_close


def test_new_term_is_never_an_extra_assumption():
    a, b, c, d = map(N, "abcd")
    # Taking d=2, a=b=1, c=1 satisfies the premise but falsifies the goal.
    t = theorem("invalid", [div(d, add(a, b))], div(d, c), dict.fromkeys("abcd", "var"))
    terms, _ = vocabulary(t, "feedback", 64)
    assert solve(t, terms | {c})[0] is None
    cert = Certificates(parse(SOURCE), t.variable_types)
    with pytest.raises(ValueError, match="unavailable premise"):
        cert.submit(t, Step(t.conclusion.args[0], "hyp", (0,)))


def test_teacher_hints_prove_the_original_with_public_premises():
    recipe = []
    t = generate("composed", 2, "mixed", 107, recipe=recipe).target
    truth = generating_proof(t, recipe)
    public = set(public_terms(t))
    assert solve(t, public)[0] is None
    hints = [expression(h, t.variable_types) for h in hints_for(t, truth)]
    recovered, _ = solve(t, extend(public, hints, t))
    assert recovered.goal == truth.goal
    assert proof_stats(recovered)["depth"] == proof_stats(truth)["depth"]


def test_training_rows_keep_future_proposals_out_of_observations():
    here = Path(__file__).parent
    result = json.loads((here/"results.json").read_text(encoding="utf-8"))
    pilot = [json.loads(s) for s in (here/"pilot.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = list(examples(result, pilot))
    assert Counter(r["target"]["op"] for r in rows) == {"HAVE": 210, "WITNESS": 4}
    for row in rows:
        obs, target = row["observation"], row["target"]
        assert set(obs) == {"premises", "goal", "proved_intermediates", "variable_types"}
        if target["op"] == "HAVE":
            assert target["formula"] not in [obs["goal"], *obs["premises"], *obs["proved_intermediates"]]
        else:
            assert obs["goal"].startswith("exists ")


def test_long_examples_require_a_repeated_equal_time_rescue():
    path = Path(__file__).with_name("wall-results.json")
    result = json.loads(path.read_text(encoding="utf-8"))
    for group in wall_sequences(result):
        record = result["cases"][group["metadata"]["id"]]
        assert len(group["targets"]) == record["hint_count"]
        assert all(x["formula"] != group["observation"]["goal"] for x in group["targets"])
