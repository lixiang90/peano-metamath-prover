"""Small CPU-only checks of the learned sequence policy."""

import pytest

torch = pytest.importorskip("torch")


def test_causality_and_padding():
    from v3.scale.model import Config, Policy
    from v3.scale.train import lr_factor

    assert lr_factor(0, 100, 10) == 0.1 and lr_factor(10, 100, 10) == 1
    torch.manual_seed(10)
    net = Policy(Config(64, 16, width=32, heads=4, encoder=1, decoder=1)).eval()
    x = torch.tensor([[[1, 0, 0, 0], [3, 1, 0, 0], [17, 1, 2, 1]]])
    y = torch.tensor([[1, 9, 4]])
    u = net(x, y)
    v = net(torch.nn.functional.pad(x, (0, 0, 0, 2)), y)
    torch.testing.assert_close(u, v, atol=1.0e-5, rtol=1.0e-4)
    torch.testing.assert_close(u[:, :2], net(x, y[:, :2]), atol=1.0e-5, rtol=1.0e-4)


def test_reference_equivariance():
    from v3.scale.model import Config, Policy

    torch.manual_seed(11)
    model = Policy(
        Config(
            40,
            20,
            width=32,
            heads=4,
            encoder=2,
            decoder=1,
            pointer=True,
            local_layers=1,
        )
    ).eval()
    x = torch.tensor(
        [
            [
                [1, 0, 0, 0],
                [3, 1, 0, 0],
                [17, 1, 1, 1],
                [3, 2, 0, 0],
                [12, 2, 2, 1],
                [3, 3, 0, 0],
                [17, 3, 1, 1],
                [12, 3, 2, 2],
            ]
        ]
    )
    y = x[:, [0, 1, 2, 5, 6, 7, 3, 4]].clone()
    y[:, 3:6, 1] = 2
    y[:, 6:, 1] = 3
    p = model(x, torch.tensor([[1, 10, 2, 3]]))
    q = model(y, torch.tensor([[1, 10, 3, 2]]))
    expected = p.clone()
    expected[:, :, [2, 3]] = p[:, :, [3, 2]]
    torch.testing.assert_close(expected, q, atol=1.0e-5, rtol=1.0e-4)
    assert (q[:, :, 4:10] < -1000).all()
