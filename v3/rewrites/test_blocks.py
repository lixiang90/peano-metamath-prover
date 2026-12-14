"""The proof solver must pay for both sides of each generated subgoal."""

from random import Random

import pytest
from v3.rewrites.algebra import expanded
from v3.rewrites.blocks import arrange, products, solve
from v3.rewrites.critic import value
from v3.rewrites.expansion import regroup
from v3.rewrites.generate import partition, question
from v3.rewrites.products import draw
from v3.rewrites.projection import borrow
from v3.rewrites.roots import partition_shapes, render
from v3.rewrites.terms import Question, group, advance
from v3.rewrites.witnesses import estimate, destinations


class Blind:
    def evaluate(self, qs, choices):
        return [[0.0] * len(row) for row in choices], [1.0] * len(qs)


def examples():
    rng = Random(6842)
    for root in ("+*ab*ac", "+*bb*aa", "++abc", "+a*bc", "+*ab*ba"):
        t = regroup(
            rng, "+", [regroup(rng, "*", m) for m in expanded("*" + root + root)]
        )
        yield Question("square", t)


def test_masks_charge_two_halves():
    batch = list(examples())
    for net in (Blind(), None):
        for select in (borrow, value(batch, net).__getitem__):
            for cap in (0, 1, 7, 25, 96):
                solved = solve(
                    batch, cap, net, local="balance" if net else "", selection=select
                )
                for q, r in zip(batch, solved, strict=True):
                    assert 0 <= r["expanded"] <= cap
                    if r["path"] is not None:
                        assert len(r["path"]) <= r["expanded"]
                        assert q.replay(r["path"]) == select(q)
                    if cap == 96 and net is None:
                        assert r["path"] is not None
    for q in batch:
        end = min(destinations(q), key=lambda e: estimate(q, e))
        j = arrange(q, end, 96)
        t = q.start
        for act in j.before:
            t = advance(t, act)
        assert t == j.left
        for i, sub in products(t, j.right):
            assert t[i : i + len(sub.start)] == sub.start
            assert expanded(sub.start) == expanded(sub.target)
        with pytest.raises(ValueError):
            j.finish(q, dict(path=None, expanded=97, edges=97), 96)
    with pytest.raises(ValueError):
        list(products("*ab", "*ac"))
    with pytest.raises(ValueError):
        arrange(batch[0], "*aa", 96)


def test_randomized_datasets_and_deduplication():
    rows = draw((10800001, 16))
    assert rows == draw((10800001, 16))
    for row in rows:
        q = question(row)
        assert q.replay(row["path"]) == q.target
        assert partition(group(q.start)) == "train"
        assert group(q.start) == group(q.target) == row["group"]
    shapes = partition_shapes(2, 5)
    for signature, components in list(shapes.items())[:7]:
        row = render(Random(4), signature, components)
        q = question(row)
        assert q.done(q.replay(row["path"]))
        assert group(q.start) == signature
