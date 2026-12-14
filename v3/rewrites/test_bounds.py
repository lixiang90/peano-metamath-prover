"""Check lower bounds against legal words and exact small graph distances."""

from collections import deque

from v3.rewrites.bounds import growth, lower, rank, strengthened, validate
from v3.rewrites.terms import Question, inverse, moves


def test_unit_changes_and_antisymmetric_rank():
    assert [growth(3, x) for x in (1, 3, 4, 6, 7, 13)] == [0, 0, 1, 1, 2, 3]
    assert rank([[0, 1, 0], [-1, 0, 0], [0, 0, 65537]], 65537) == 2
    for src, dest, quantity, n in [
        ("+ab", "+ba", "add_swap", 1),
        ("*ab", "*ba", "mul_swap", 1),
        ("++abc", "+a+bc", "add_rotation", 1),
        ("**abc", "*a*bc", "mul_rotation", 1),
        ("*a+bc", "+*ab*ac", "expand", 1),
        ("+*ab*ac", "*a+bc", "factor", 1),
        ("+*ab*cd", "+*ba*dc", "mul_swap", 2),
    ]:
        q = Question("equal", src, dest)
        assert lower(q)[quantity] == strengthened(q) == n


def test_bounds_on_reverse_neighborhoods():
    # The path reversed from every reached term is a genuine proof, not
    # necessarily shortest when a predicate has more than one witness.
    explored = 0
    for kind, end, dest in [
        ("equal", "*+ab+cd", "*+ab+cd"),
        ("divides", "*+ab*cd", "+ab"),
        ("square", "*+ab+ab", ""),
        ("even", "+*ab*ab", ""),
    ]:
        pending = deque([(end, [])])
        visited = {end}
        while pending:
            t, path = pending.popleft()
            q = Question(kind, t, dest)
            assert q.replay(path) == end
            assert validate(lower(q), path) <= strengthened(q) <= len(path)
            explored += 1
            if len(path) == 3:
                continue
            for code, new in moves(t):
                if new not in visited:
                    visited.add(new)
                    pending.append((new, [inverse(code), *path]))
    assert explored > 150
