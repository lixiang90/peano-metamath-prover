import json
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pytest

from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq
from v3.depth.certificates import Certificates, proof_trace
from v3.depth.divisibility import div, theorem
from v3.depth.panel import add, mul
from v3.depth.search import Step
from v3.research.induction import SOURCE
from v3.synthesis.audit import replay, training_examples, validate_sampling
from v3.synthesis.closure import Closure, terms_for
from v3.synthesis.curriculum import balanced, technique
from v3.synthesis.grow import Generator, Reject
from v3.synthesis.metrics import problem_key, profile
from v3.synthesis.pipeline import group, recover, select
from v3.synthesis.quality import positive_model
from v3.synthesis.rules import schemas
from v3.synthesis.shortcuts import multiple_of, shortcut
from v3.synthesis.weights import joint_weights


@pytest.fixture(scope="module")
def library():
    db = parse(SOURCE)
    return db, schemas(db)


def test_fingerprints_hide_cosmetics_but_preserve_sharing(library):
    _, rules = library
    a, b, c, x, y, z = map(N, "abcxyz")
    first = theorem("a", [div(a, b), eq(a, add(b, c))], N("even", b), dict.fromkeys("abc", "var"))
    def variant(v):
        return theorem("b", [eq(add(z, y), x), div(x, y)], N("even", v), dict.fromkeys("xyz", "var"))
    assert problem_key(first, rules) == problem_key(variant(y), rules)
    assert problem_key(first, rules) != problem_key(variant(z), rules)
    one = Step(eq(a, b), "hyp", (0,))
    two = Step(eq(x, y), "hyp", (5,))
    def congr(left, right):
        return profile(Step(eq(a, b), "add_eq", (), (left, right)))
    assert congr(one, one)["dag"] == congr(two, two)["dag"]
    assert congr(one, one)["dag"] != congr(one, two)["dag"]
    assert congr(one, one)["family"] == congr(one, two)["family"]


def test_positive_witness_is_a_filter_and_terms_are_not_facts(library):
    _, rules = library
    a, b = map(N, "ab")
    typ = dict.fromkeys("ab", "var")
    bad = theorem("bad", [eq(a, add(a, b))], N("even", a), typ)
    assert positive_model(bad, rules) is None
    good = theorem("good", [eq(a, add(b, b))], N("even", a), typ)
    assignment = positive_model(good, rules)
    assert assignment["a"] == 2*assignment["b"] > 0
    invalid = theorem("invalid", [], N("even", a), typ)
    assert Closure(rules, terms_for(good, rules)).solve(invalid) is None


def test_replay_from_seed_and_certify_every_proposal(library):
    db, rules = library
    generator = Generator(rules)
    cert = Certificates(db, {f"sv{i}": "var" for i in range(128)})
    cert.rules.update(rules)
    cert.rules["refl"] = db.logical_assertions["eq-refl"]
    for index in range(256):
        try:
            target, route = generator.draw(991, index)
            ex = recover(target, route, rules, 991, index)
        except Reject:
            continue
        if not ex.actions:
            continue
        t2, proof2 = Generator(rules).draw(991, index)
        assert t2 == target and proof_trace(proof2) == proof_trace(route)
        cert.submit(target, route)
        cert.submit(target, ex.proof)
        actions, details = replay(ex, rules, cert.submit)
        assert actions and details["new_terms"] > 0
        assert all(a["certificate"] in cert.fragments for a in actions)
        assert details["root_proof"] in cert.fragments
        break
    else:
        pytest.fail("no intervention found in a deterministic sample")


def test_both_dags_and_tasks_are_unique_across_tiers():
    def item(i):
        return {"stage": "hinted", "core": 3, "depth": 3, "used_all": True, "actions": [str(i % 4)],
                "goal": str(i % 4), "family": f"{i % 8:08x}", "dag": f"d{i}", "initial_dag": f"g{i}",
                "problem": f"p{i}"}
    pool = [item(i) for i in range(100)]
    hard = select(pool, 16, 2)
    assert len(hard) == 16 and max(Counter(r["goal"] for r in hard).values()) == 4
    assert max(Counter(r["family"] for r in hard).values()) == 2
    extra = [dict(item(101), dag=hard[0]["initial_dag"], stage="one_rewrite"),
             dict(item(102), problem=hard[0]["problem"], stage="one_rewrite"),
             dict(item(103), stage="one_rewrite")]
    process = select(extra, 16, 2, stage="one_rewrite", prior=hard)
    assert process == [extra[2]]
    info = {"limit": 16, "process_limit": 16, "family_cap": 2}
    validate_sampling(hard + process, info)
    with pytest.raises(ValueError, match="duplicate"):
        validate_sampling(hard + extra, info)
    assert group(item(0)) == group(item(8))


def test_supervision_hides_future_hints_and_balances_problems(tmp_path):
    rows = [{"id": "case", "tier": "hinted", "family": "xyz", "split": "train",
             "public": {"goal": "g", "premises": ["p"], "variable_types": {}},
             "hints": [{"formula": f, "certificate": "private"} for f in ("A", "B")]}]
    counts = training_examples(rows, tmp_path)
    assert counts == {"train": 2, "validation": 0, "test": 0}
    data = [json.loads(line) for line in (tmp_path/"train.jsonl").read_text().splitlines()]
    assert [r["observation"]["proved_intermediates"] for r in data] == [[], ["A"]]
    assert sum(r["metadata"]["weight"] for r in data) == 1
    assert all("private" not in str(r["observation"]) for r in data)


def test_semantic_probe_finds_disguised_squares_and_equations(library):
    _, rules = library
    a, b, c = map(N, "abc")
    typ = dict.fromkeys("abc", "var")
    t = theorem("square", [eq(a, b)], N("square", mul(mul(a, c), mul(c, b))), typ)
    assert shortcut(t, rules) == "square_monomial"
    t = theorem("eq", [eq(a, add(b, c))], eq(mul(c, a), add(mul(c, b), mul(c, c))), typ)
    assert shortcut(t, rules) == "identity"
    assert multiple_of(Counter({("a", "b"): 1, ("a", "c"): 1}), Counter({("b",): 1, ("c",): 1}))
    assert not multiple_of(Counter({("a",): 2, ("b",): 1}), Counter({("a",): 1, ("b",): 1}))


def test_actual_training_quotas_after_shortcut_filtering():
    assert technique("mul_eq") == technique("add_eq")
    assert technique("mul_assoc") == technique("regroup")
    rows = [{"id": str(i), "stage": "hinted", "split": "train", "technique": str(i % 4),
             "goal": str(i % 4), "core": 3, "depth": 3, "used_all": True, "dag": f"d{i}",
             "initial_dag": f"p{i}", "family": f"f{i}", "problem": f"q{i}"} for i in range(16)]
    assert len(balanced(rows)) == 16
    rows[0]["split"] = "test"
    rows[4]["technique"] = "1"
    picked = balanced(rows)
    assert len(picked) == 8 and max(Counter(r["technique"] for r in picked).values()) == 2
    assert all(r["split"] == "train" for r in picked)


def test_joint_weights_reject_infeasible_or_held_out_input():
    row = {"id": "a", "technique": "scale", "goal": "even", "split": "train"}
    assert joint_weights([row]) is None
    with pytest.raises(ValueError, match="train only"):
        joint_weights([dict(row, split="test")])


def test_released_curriculum_splits_proofs_and_bounds_loss():
    folder = Path(__file__).with_name("data")
    info = json.loads((folder/"curriculum.json").read_text(encoding="utf-8"))
    report = json.loads((folder.parent/"results.json").read_text(encoding="utf-8"))
    assert info["certified_sha256"] == report["artifacts"]["certified.jsonl"]
    assert [entry["status"] for entry in report["official_checks"]] == ["passed", "passed"]
    for name, digest in info["sha256"].items():
        if not name.startswith("warmup/"):
            assert sha256((folder/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
    diagnostics = {r["id"]: r for r in map(json.loads, (folder/"diagnostics.jsonl").read_text().splitlines())}
    seen, groups, loss, heads, techniques = {}, {}, Counter(), Counter(), Counter()
    for split, count in info["rows"].items():
        rows = [json.loads(line) for line in (folder/f"{split}.jsonl").read_text().splitlines()]
        assert len(rows) == count
        for row in rows:
            meta, obs = row["metadata"], row["observation"]
            diag = diagnostics[meta["id"]]
            assert diag["split"] == split and diag["all_needed"] and diag["shortcut"] == "miss"
            assert not diag["extra64"] and not diag["same_term_count"]
            assert groups.setdefault(diag["skeleton"], split) == split
            prior = seen.setdefault(meta["id"], [])
            assert obs["proved_intermediates"] == prior
            assert row["target"]["formula"] not in [obs["goal"], *prior, *obs["premises"]]
            prior.append(row["target"]["formula"])
            if split == "train":
                loss[meta["id"]] += meta["weight"]
                heads[obs["goal"].split()[0]] += meta["weight"]
                techniques[diag["technique"]] += meta["weight"]
    assert len(seen) == info["coarse_split"]["cases"]
    assert len(loss) == info["weighting"]["train_cases"]
    assert sum(loss.values()) == pytest.approx(len(loss))
    assert min(loss.values()) >= .5 and max(loss.values()) <= 3
    assert max(*heads.values(), *techniques.values()) <= len(loss)/3 + 1e-7
