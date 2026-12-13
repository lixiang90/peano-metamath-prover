from collections import Counter, defaultdict
from itertools import permutations
from time import perf_counter

import pytest

from pa_prover_v21.kernel import N
from pa_prover_v21.strategy import Action
from v3.research.induction import SOURCE, VARIABLES, cases, finish, normalize_equality, stress_cases, summarize


def test_split_keeps_mirrors_and_side_reversals_together():
    plan = cases()
    assert Counter(c.split for c in plan) == {"train": 18, "test": 24}
    splits, shapes = {}, defaultdict(list)
    for case in plan:
        sides = [tuple("var" if n.op in VARIABLES else n.op for n in side.walk()) for side in case.goal.args]
        shapes[tuple(sorted(sides))].append(case)
        versions = []
        for names in permutations(("A", "B")):
            rename = dict(zip(VARIABLES, names))
            versions.append(tuple(sorted(tuple(rename.get(n.op, n.op) for n in side.walk()) for side in case.goal.args)))
        key = min(versions)
        assert splits.setdefault(key, case.split) == case.split
    shared = [g for g in shapes.values() if len({c.split for c in g}) > 1]
    assert len(shared) == 1
    assert {c.id for c in shared[0] if c.split == "test"} == {"commute_double_0", "commute_double_1"}
    assert len({c.id for c in plan}) == len(plan)
    originals = {c.id: c for c in plan}
    for stress in stress_cases():
        base = originals[stress.id.removeprefix("suffix_")]
        left, right = base.goal.args
        assert stress.split == "stress" and base.split == "test"
        assert stress.goal.args[0] == left and stress.goal.args[1].args[0] == right
        neutral = stress.goal.args[1].args[1]
        assert neutral.op == "*" and neutral.args[0].op in VARIABLES and neutral.args[1] == N("0")


def test_normalized_proof_is_exported_for_the_original_equality(tmp_path, monkeypatch):
    from metamath_generator.model import Theorem
    from metamath_generator.parser import parse
    from pa_prover_v21.kernel import eq
    from pa_prover_v21.search import Classical, SearchConfig
    from pa_prover_v21.strategy import Session

    x, y, zero = N("x0"), N("x1"), N("0")
    goal = eq(x, N("+", x, N("*", y, zero)))
    target = Theorem("bridge_test", [], N("|-", goal), variable_types=dict.fromkeys(VARIABLES, "var"))
    session = Session(parse(SOURCE), target)
    cfg = SearchConfig(seconds=30)
    start = perf_counter()
    deadline = start + cfg.seconds
    state, bridges = normalize_equality(session, cfg, deadline)
    assert state.tasks[0].goal == eq(x, x)
    solved = Classical(session, cfg, deadline, tmp_path).close(state)
    # Capture the real exported assertion while exercising the verifier rejection path.
    monkeypatch.setattr("v3.research.induction.verify_bundle", lambda *args: {"status": "failed"})
    result = finish(session, solved, target, tmp_path, None, start, deadline, bridges)
    assert result["status"] == "verification_error"
    assert f"v21_result $p |- {goal} $=" in (tmp_path / "fragment.mm").read_text(encoding="utf-8")


def test_direct_and_unverified_branches_stay_in_denominator():
    rows = [
        {"id": "d", "family": "f", "root": {"status": "certified"}, "branches": {}},
        {"id": "s", "family": "f", "root": {"status": "open"},
         "branches": {"x0": {"status": "open"}, "x1": {"status": "certified"}}},
        {"id": "u", "family": "g", "root": {"status": "open"},
         "branches": {"x0": {"status": "verification_error"}, "x1": {"status": "deadline"}}},
    ]
    stats = summarize(rows, {"first": dict.fromkeys("dsu", "x0"), "second": dict.fromkeys("dsu", "x1")})
    assert stats["cases"] == 3 and stats["direct"] == 1 and stats["any_branch_or_direct"] == 2
    assert stats["top_one_or_direct"] == {"first": 1, "second": 2}
    assert stats["uniform_expected"] == 1.5 and stats["by_family"]["g"]["first"] == 0


def test_pointer_changes_reference_when_names_or_candidate_order_change():
    torch = pytest.importorskip("torch")
    from metamath_generator.parser import parse
    from v3.research.ranking import VariablePointer, encode_goal
    from v3.tokenization.pa_symbols import PASymbolTokenizer

    tokenizer = PASymbolTokenizer(parse(SOURCE))
    model = VariablePointer(len(tokenizer)).eval()
    twins = [c.goal for c in cases() if c.family == "successor_add" and c.parameter == "plain"]
    with torch.inference_mode():
        original = model(*encode_goal(twins[0], VARIABLES, tokenizer))
        renamed = model(*encode_goal(twins[1], VARIABLES, tokenizer))
        reordered = model(*encode_goal(twins[0], VARIABLES[::-1], tokenizer))
    torch.testing.assert_close(original.flip(0), renamed)
    torch.testing.assert_close(original.flip(0), reordered)


def test_live_adapter_only_swaps_ordinary_induction_at_the_root():
    torch = pytest.importorskip("torch")
    from v3.research.live import RootRanking

    goal = N("=", N("+", N("x0"), N("x1")), N("x1"))
    actions = [Action("INDUCT", 0, variable=v).text() for v in VARIABLES]
    actions += [Action("INDUCT", 0, variable="x0", generalize=("x1",)).text(), Action("HAVE", 0, statement="= 0 0").text()]
    obs = {"history": [], "goals": [{"active": True, "goal": str(goal), "id": 0}]}
    ranker = RootRanking(goal, None, "last_variable")
    root, value = ranker.distribution(obs, actions, 1.)
    later, _ = ranker.distribution({**obs, "history": [actions[0]]}, actions, 1.)
    expected = torch.log_softmax(-torch.arange(1, 5, dtype=torch.float64).log(), 0)
    torch.testing.assert_close(later, expected)
    torch.testing.assert_close(root, expected[[1, 0, 2, 3]])
    assert value == 1.
