from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random

import pytest

from metamath_generator.generic import GenericConfig, MatchBudget, SamplingFailure
from metamath_generator.token_mm import TokenDatabase, substitute
from v3.generic.joins import JoinGenerator, align
from v3.generic.report import compress, equal_size, topology
from v3.generic.study import check, inspect
from v3.generic.trace import Direct, apply_shape, profile
from v3.generic.transfer import attempt, evaluate


WORDS = """
$c word yes a b R Q result use T $.
$v x y $.
fx $f word x $. fy $f word y $.
wa $a word a $. wb $a word b $.
pair $a word x y $.
prod $a yes R x b $.
right $a yes Q a $.
${ h $e yes R a y $. out $a yes result y $. $}
${ left $e yes R x b $. other $e yes Q x $. link $a yes use x $. $}
${ $d x y $. separate $a yes T x y $. $}
${ same $e yes T x x $. combine $a yes Q x $. $}
"""


def test_two_sided_join_and_type_witnesses():
    db = TokenDatabase.from_text(WORDS)
    g = JoinGenerator(db)
    out, prod = db.assertions["out"], db.assertions["prod"]
    bound, parents, _ = next(g._join(out, 0, {}, prod, MatchBudget(4000)))
    assert bound["y"] == ("b",)
    assert parents[0].expression == ("yes", "R", "a", "b")
    witnesses = g._witnesses(out, bound, MatchBudget(4000))
    fact = g._construct(out, witnesses, parents)
    assert g._admit(fact, out, parents, 0)
    rigid = JoinGenerator(db, rigid=True, joint=False)
    assert not list(rigid._join(out, 0, {}, prod, MatchBudget(4000)))
    assert g._resolve_type(("word", "R"), MatchBudget(500), 5) is None
    assert not list(g._join(db.assertions["combine"], 0, {}, db.assertions["separate"], MatchBudget(4000)))


def test_late_binding_refines_an_earlier_parent():
    g = JoinGenerator(TokenDatabase.from_text(WORDS))
    link, prod, right = [g.assertions[k] for k in ("link", "prod", "right")]
    fixed, first, state = next(g._join(link, 0, {}, prod, MatchBudget(4000)))
    assert fixed["x"] != ("a",)
    assert not list(g._join(link, 1, fixed, right, MatchBudget(4000)))
    bound, parents, _ = next(g._join(link, 1, fixed, right, MatchBudget(4000), state))
    assert first[0].expression != parents[0].expression
    assert parents[0].expression == ("yes", "R", "a", "b")
    assert bound["x"] == ("a",)
    proof = g._construct(link, g._witnesses(link, bound, MatchBudget(4000)), parents)
    assert g._admit(proof, link, parents, 0)


def test_sequence_equations_may_be_empty_or_repeated():
    left, right = (0, "a", 0, 1), ("a", "b")
    solutions = list(align(left, right, {0: "word", 1: "word"}, {"word"}, MatchBudget(200), Random(2)))
    assert {0: (), 1: ("b",)} in solutions
    assert all(substitute(left, s) == substitute(right, s) for s in solutions)
    with pytest.raises(SamplingFailure, match="search_budget"):
        list(align((0,), (1,), {0: "word", 1: "word"}, set(), MatchBudget(1), Random(2)))


def test_direct_filter_excludes_only_after_complete_search():
    check_one = Direct(TokenDatabase.from_text(WORDS), "yes")
    goal = ("yes", "use", "a")
    premises = [("yes", "R", "a", "b"), ("yes", "Q", "a")]
    assert check_one.check(goal, premises) == "possible"
    assert check_one.check(goal, premises, limit=1) == "unknown"
    assert check_one.check(goal, premises[:1]) == "excluded"
    assert check_one.check(goal, [goal]) == "public"


def test_generated_rules_are_expanded_before_counting():
    rule = ("cut", (1, ("lift", (0,))))
    expanded = apply_shape(rule, [("a", ()), 5])
    assert profile(expanded)["shape"] == profile(("cut", (4, ("lift", (("b", ()),)))))["shape"]
    assert profile(expanded)["proof"] != profile(("cut", (4, ("lift", (("b", ()),)))))["proof"]
    assert topology(expanded) == topology(("other", (2, ("another", (("u", ()),)))))
    assert compress(("a", (("a", (1,)),))) == compress(("a", (2,)))
    assert equal_size(["x", "x", "y"], 2) == 1.67


def test_deterministic_and_proof_carrying_on_non_prefix_grammar(tmp_path):
    db = TokenDatabase.from_text(WORDS)
    a = JoinGenerator(db, GenericConfig(seed=77))
    b = JoinGenerator(db, GenericConfig(seed=77))
    a.generate(100)
    b.generate(34)
    b.generate(66)
    assert a.generated and a.generated == b.generated
    rows, fragments = inspect(a, "yes", tmp_path)
    assert rows and len(fragments) == sum(r["cut"] for r in rows)
    assert check(tmp_path, a, "yes", fragments, None)["verification"] == "internal"


def test_strict_transfer_requires_whole_context_and_a_real_instantiation():
    g = JoinGenerator(TokenDatabase.from_text(WORDS))
    specific = TokenDatabase.from_text(WORDS + """
    ${ ha $e yes R a b $. wanted $a yes result b $.
       extra $e yes Q a $. stronger $a yes result b $. $}
    """)
    rule = g.assertions["out"]
    assert attempt(g, rule, specific.assertions["wanted"])
    assert attempt(g, rule, specific.assertions["stronger"]) is None
    assert attempt(g, rule, rule) is None
    records = {"short": {"tokens": 1, "hits": [1], "timeouts": 0},
               "useful": {"tokens": 3, "hits": [0, 1, 2], "timeouts": 0}}
    result = evaluate(records, 1, 1)
    assert (result["short"], result["probe_then_short"], result["uniform_expected"]) == (1, 2, 1.5)


def test_checked_in_examples_cap_topologies_and_hide_certificates():
    folder = Path(__file__).parent
    info = json.loads((folder/"results.json").read_text())["systems"]["peano-pa-plus"]["archive"]
    raw = (folder/"pilot.jsonl").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == info["sha256"]
    rows = [json.loads(line) for line in raw.splitlines()]
    assert len(rows) == info["examples"]
    assert max(Counter(r["metadata"]["topology"] for r in rows).values()) <= 2
    for key in ("problem", "shape"):
        assert len({r["metadata"][key] for r in rows}) == len(rows)
    for r in rows:
        obs = r["observation"]
        assert set(obs) == {"goal", "premises", "variable_types", "disjoints"}
        assert r["target"]["formula"] not in [obs["goal"], *obs["premises"]]


def test_balanced_examples_limit_repetition_across_seeds():
    folder = Path(__file__).parent
    archive = json.loads((folder/"results.json").read_text())["systems"]["peano-pa-plus"]["archive"]
    raw = (folder/"balanced.jsonl").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == archive["balanced"]["sha256"]
    rows = [json.loads(line)["metadata"] for line in raw.splitlines()]
    assert len(rows) == archive["balanced"]["examples"]
    assert max(Counter((r["root"], r["producer"]) for r in rows).values()) <= 8
    assert max(Counter(r["topology"] for r in rows).values()) <= 2
    for key in ("problem", "compressed"):
        assert len({r[key] for r in rows}) == len(rows)
