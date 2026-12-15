import numpy as np
import torch
from .frames import isotropy, projections, recover, search
from .framefit import FrameNet
from .orbit import CUBIC
from .network import Config
from .lattice import CATALOGUE, KNOWN, NEW, datasets, table


def test_recover_from_next_degree_and_compare_priorities():
    _, dev = datasets(410201, 5, probe=50)
    for [(x, y)] in dev.values():
        for row, f in zip(x, y, strict=True):
            m = tuple(map(int, f[:4]))
            assert recover(row, m) == tuple(f[4:])
            idx = CATALOGUE.index(m)
            assert abs(isotropy([row])[0, idx]) < 1e-5
    row = table(CUBIC)
    first = search(row, (-isotropy([row])[0]).argsort(), 1)
    assert first["choice"] == ((0, -1, 1, -1), 0, 0)
    assert recover(table({(0, 1): 1}), KNOWN[0]) is None


def test_matrices_absent_from_training_loss():
    tr, _ = datasets(41, 10, probe=10)
    net = FrameNet(Config(width=16, layers=2))
    inp = torch.from_numpy(tr[0][0])
    held = torch.tensor([CATALOGUE.index(m) for m in NEW])
    assert (net(inp)[:, held] == -10000).all()
    assert (net.eval()(inp)[:, held].abs() < 1000).all()
    y = projections(tr[0][0])
    np.testing.assert_allclose((y * y).sum(2), 1)
