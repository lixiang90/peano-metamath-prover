import pytest

from v3.scale.comparison import paired

PLAN = {"bootstrap_seed": 362013, "bootstrap_replicates": 1000}


def test_paired_stats_on_unequal_seed_sizes():
    # The two observations from the same seed are always resampled together.
    cases = {
        "model": [True, True, False],
        "old": [True, False, True],
        "new": [False, False, True],
    }
    result = paired([7, 7, 9], cases, "model", ["new", "old"], PLAN)
    assert result["best_fixed"] == "old"
    assert result["vs_best"]["ci_pp"] == [-100, 50]
    assert result["vs_best"]["difference_pp"] == 0
    assert result["vs_best"]["both"] == result["vs_best"]["control_only"] == 1
    assert result["clusters"] == 2
    assert result["all_controls_union"] == 2
    assert result["policy_beyond_union"] == 1
    assert result == paired([7, 7, 9], cases, "model", ["new", "old"], PLAN)


def test_best_comparator_is_not_a_free_per_row_oracle():
    result = paired(
        [1, 2],
        {"m": [True, True], "a": [True, False], "b": [False, True]},
        "m",
        ["a", "b"],
        PLAN,
    )
    assert result["best_ties"] == ["a", "b"]
    assert result["reselected_best_ci_pp"] == [0, 50]
    assert result["vs_best"]["difference_pp"] == 50
    assert result["all_controls_union"] == 2


def test_requires_real_pairs():
    with pytest.raises(ValueError):
        paired([0, 1], {"m": [True], "h": [False, True]}, "m", ["h"], PLAN)
    with pytest.raises(ValueError):
        paired([0, 0], {"m": [True, False], "h": [False, True]}, "m", ["h"], PLAN)
