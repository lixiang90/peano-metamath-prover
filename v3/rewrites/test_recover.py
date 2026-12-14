import pytest

from v3.rewrites.recover import overflow


def test_recognize_only_true_distribution_overflows():
    assert overflow("illegal rewrite 6 in *a+bc", 5) == dict(
        code=6, before=5, after=7, term="*a+bc"
    )
    assert overflow("illegal rewrite 6 in *a+bc", 7) is None
    assert overflow("illegal rewrite 1 in *a+bc", 5) is None
    assert overflow("different error", 5) is None
    with pytest.raises(ValueError, match="illegal rewrite"):
        overflow("illegal rewrite 6 in *ab", 5)
