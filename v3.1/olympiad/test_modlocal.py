import pytest
import torch
from .modfit import ModNet
from .network import Config


@pytest.mark.parametrize("features", ["local", "sieve"])
def test_local_scores_ignore_equation_order_and_common_offsets(features):
    torch.manual_seed(23)
    net = ModNet(Config(width=48, layers=2, features=features)).eval()
    raw = torch.randint(25, (7, 4, 2, 5))
    changed = raw.clone()
    changed[:, :, :, 0] += torch.randint(30, (7, 4, 1))
    with torch.inference_mode():
        first = net(raw)
        second = net(changed.flip(1))
    for a, b in zip(first, second, strict=True):
        torch.testing.assert_close(a, b, rtol=1e-5, atol=1e-5)
        assert a.shape == (7, 18)


def test_modular_power_folding_only_on_equal_columns():
    from .residues import MODS

    p = ModNet(Config(width=48, layers=2, features="sieve")).local
    for i, m in enumerate(MODS):
        for j in range(9):
            row = p.fold[i, j]
            assert row.sum() == 1
            k = int(row.argmax())
            assert (k <= 4) == (j <= 4)

            def power(h):
                return h if h <= 4 else h - 4

            assert all(pow(x, power(j), m) == pow(x, power(k), m) for x in range(m))
