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


def test_shared_meeting_budget():
    from v3.rewrites.network import Config, Policy
    from v3.rewrites.predict import Inference, solve
    from v3.rewrites.terms import Question

    q = Question("equal", "*a+bc", "+*ba*ac")
    oracle = Inference(Policy(Config(32, 4, 2, 0)), "cpu")
    for budget in (1, 2):
        rows = solve(
            [q], ["meet", "bridge", "cross", "chase", "balance"], budget, oracle
        )
        for v in rows[0]["results"].values():
            assert v["expanded"] == budget
            assert v["reverse"] == budget - 1
            if budget == 1:
                assert v["path"] is None
            else:
                assert len(v["path"]) == 2
                q.replay(v["path"])


def test_child_edges_stay_in_their_term_and_preserve_warm_start():
    from v3.rewrites.features import encode, FEATURES
    from v3.rewrites.network import Config, Policy, branches
    from v3.rewrites.terms import Question

    q = Question("equal", "*+aba", "+*aa*ba")
    x = torch.tensor(list(encode(q, q.start))).reshape(1, -1, FEATURES)
    x = torch.nn.functional.pad(x, (0, 0, 0, 5))
    left, right, internal = branches(x)
    assert list(
        zip(left[internal.squeeze(-1)].tolist(), right[internal.squeeze(-1)].tolist())
    ) == [(2, 5), (3, 4), (8, 11), (9, 10), (12, 13)]
    a = Policy(Config(32, 4, 3, 0))
    b = Policy(Config(32, 4, 3, 0, children=True))
    b.load_state_dict(a.state_dict(), strict=False)
    torch.testing.assert_close(a(x), b(x), rtol=0, atol=0)
    p, v = b(x)
    (v.sum() + p.max()).backward()
    for block in b.operands:
        assert block.mix[-1].weight.grad.abs().sum() > 0


def test_inner_witness_uses_absolute_addresses():
    from v3.rewrites.subgoal import focus
    from v3.rewrites.terms import Question, advance

    for q, t, u, c in (
        (Question("divides", "**bac", "*ab"), "*ba", "*ab", 11),
        (Question("square", "**ab*ba"), "*ab", "*ba", 11),
        (Question("equal", "+a*cb", "+a*bc"), "*cb", "*bc", 21),
    ):
        sub, offset = focus(q, q.start, "all")
        assert sub == Question("equal", t, u)
        assert q.done(advance(q.start, c))
        assert sub.done(advance(t, c - 10 * offset))
