from collections import Counter

from v3.rewrites.minimum import interval
from v3.rewrites.practice import design, ordered_path, sample
from v3.rewrites.terms import Question


def test_disjoint_changes_can_reverse_order_and_update_offsets():
    # First commute c,d, then distribute a across b+e on the left.
    q = Question("equal", "+*a+be*cd", "++*ab*ae*dc")
    before = [61, 16]
    q.replay(before)
    path, swaps = ordered_path(q, before)
    assert swaps == 1 and path == [16, 81]
    assert q.replay(path) == q.target
    # An ancestor cannot move before its child.
    x = Question("equal", "++abc", "+c+ba")
    assert ordered_path(x, [10, 0]) == ([10, 0], 0)


def test_challenge_and_training_are_disjoint_and_matched():
    a, b, info = sample(("train", 10010212, 3, ()))
    assert info["changed"] and len(a) == len(b) == 6
    assert Counter(q["panel"] for q in a) == {"14_to_17": 3, "at_least_20": 3}
    for q, r in zip(a, b, strict=True):
        assert q["id"] == r["id"]
        assert interval(sum(q["required"].values())) == r["panel"]
        assert Counter(x % 10 for x in q["path"]) == Counter(x % 10 for x in r["path"])
    cfg = design()
    assert cfg["panels"]["primary"]["split"] == "practiceTest"
    assert set(cfg["weights"]) == {"model", "random", "prior"}
