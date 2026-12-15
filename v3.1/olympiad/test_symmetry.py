import numpy as np
import torch

from .book import N, mul
from .network import Config
from .symmetry import BASIS, TRAIN, exact, generate, symmetry
from .symfit import SymNet
from .discover import for_quotient, render, search


def test_normalized_public_equation_and_wrong_center():
    rows = for_quotient()
    assert len(rows) == 4
    good = exact(rows)
    assert good == search(rows, "hand")["center"]
    assert sum(good) == 1 and good[BASIS.index((1, 1, 0))] == 1
    assert render(good, N("b"), N("q"), N("r")) == mul(N("q"), N("b"))
    bad = tuple(v + int(i == 0) for i, v in enumerate(good))
    assert not symmetry(rows, bad)
    # Reading leading coefficients alone can be misleading in higher degree.
    assert exact([(1, 4, 0, 0, 0), (-2, 3, 0, 0, 0), (2, 1, 0, 0, 0)]) is None


def test_synthetic_symmetry():
    seen = set()
    for i, shape in enumerate(TRAIN):
        x, y = generate(440 + i, 48, *shape, seen)
        assert (np.count_nonzero(x[:, :, 0], axis=1) >= 6).all()
        for row, truth in zip(x, y):
            assert exact(row) == tuple(truth.tolist())


def test_monomial_order_and_padding_hidden():
    torch.manual_seed(3)
    net = SymNet(Config(width=64, layers=2)).eval()
    x = torch.tensor(generate(1, 12, 2, 2, 20, set())[0])
    with torch.inference_mode():
        a = net(x)
        more = torch.cat([x.flip(1), torch.zeros_like(x)], 1)
        torch.testing.assert_close(a, net(more), rtol=1e-5, atol=1e-5)
