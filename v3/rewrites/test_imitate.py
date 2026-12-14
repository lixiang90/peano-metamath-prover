import pytest

from v3.rewrites.generate import public
from v3.rewrites.imitate import check_train, enhance, shorten
from v3.rewrites.terms import Question, group


def test_shorter_original_teacher_and_incomplete_path():
    q = Question("equal", "*a+bc", "+*ba*ac")
    walk = [6, 11, 0, 0]
    assert shorten(q, walk, None) == ([6, 11], "original_shortcut")
    assert shorten(q, walk, [6, 11]) == ([6, 11], "teacher")
    assert shorten(q, [6, 11], [6, 11]) == ([6, 11], "unchanged")
    with pytest.raises(ValueError, match="terminal"):
        shorten(q, walk, [6])
    with pytest.raises(ValueError, match="reserved"):
        check_train(dict(public(q), group="wrong"))
    stats, rows = enhance(
        [
            (
                dict(public(q), group=group(q.start), path=walk),
                dict(id=q.key(), path=[6, 11]),
            )
        ]
    )
    assert stats["saved"] == 2 and rows[0]["path"] == [6, 11]
    with pytest.raises(ValueError, match="trajectory"):
        enhance([(dict(public(q), path=walk), dict(id="wrong", path=None))])
