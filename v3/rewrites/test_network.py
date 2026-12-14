"""Small CPU-only network, masking and end-to-end search checks."""

import numpy as np
import pytest


torch = pytest.importorskip("torch")


def test_permitted_actions_and_close():
    from v3.rewrites.features import encode, FEATURES, legal_codes
    from v3.rewrites.network import Config, Policy
    from v3.rewrites.predict import Inference, solve, METHODS
    from v3.rewrites.terms import Question
    from v3.rewrites.train import Meter, forward

    torch.manual_seed(123)
    q = Question("divides", "+*ab*ac", "a")
    features = encode(q, q.start)
    xx = torch.from_numpy(np.frombuffer(features, np.uint8).reshape(1, -1, FEATURES))
    net = Policy(Config(32, 4, 2, 0)).eval()
    p, v = net(xx)
    assert torch.where(p[0] > -1e3)[0].tolist() == legal_codes(features)
    y = torch.nn.functional.pad(xx, (0, 0, 0, 6))
    p2, v2 = net(y)
    torch.testing.assert_close(p2[:, : p.size(1)], p, atol=1e-5, rtol=1e-4)
    torch.testing.assert_close(v, v2)
    meter = Meter(torch.device("cpu"))
    loss = forward(net, y, torch.tensor([[7, 1]]), meter, 0.35, mix=True)
    loss.backward()
    assert meter.stats()["n"] == 1
    out = solve([q], list(METHODS), 1, Inference(net, "cpu"))
    for answer in out[0]["results"].values():
        assert answer["expanded"] == 1 and answer["path"] == [7]
    harder = Question("equal", "*a+bc", "+*ca*ba")
    out = solve([harder], list(METHODS), 12, Inference(net, "cpu"))
    for answer in out[0]["results"].values():
        assert 1 <= answer["expanded"] <= 12
        if answer["path"] is not None:
            harder.replay(answer["path"])
