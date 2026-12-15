"""Regression checks for the exact arithmetic skill."""

import numpy as np
import pytest
import torch

from .combine import LIMIT, Shape, check, keys, ranked, sample
from .network import Combine, Config


def test_generation_and_exactness():
    x, y = sample(np.random.default_rng(28), Shape(4, 6, 9), 256)
    assert len(x) > 64 and check(x, y).all()
    bad = y.copy()
    bad[:, 0] += 1
    assert not check(x, bad).any()
    with pytest.raises(ValueError):
        check(x, y.astype(float))
    assert np.array_equal(keys(x), keys(x[:, [2, 0, 3, 1, 4], ::-1]))


def test_permutation_and_rank():
    torch.manual_seed(1)
    net = Combine(Config(width=32, layers=2, heads=2)).eval()
    x = torch.randint(0, 52, (4, 5, 6))
    with torch.no_grad():
        a = net(x)
        b = net(x[:, [2, 0, 3, 1, 4]].flip(2))
    torch.testing.assert_close(a[:, [2, 0, 3, 1]], b, atol=1e-5, rtol=1e-5)
    logits = a[0].numpy()
    proposals = list(ranked(logits, 100))
    scores = [
        sum(float(logits[i, j + LIMIT]) for i, j in enumerate(p)) for p in proposals
    ]
    assert scores == sorted(scores, reverse=True)
    assert len(set(proposals)) == 100
