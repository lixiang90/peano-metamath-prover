"""Single-query CPU execution for a three-hidden-layer ReLU sector policy.

This is a separate inference variant, checked against the PyTorch scores.
Only the choice of a valid split can change with numerical roundoff.
"""

import numpy as np
from numba import njit


@njit(nogil=True)
def infer(s, w0, b0, w1, b1, w2, b2, w3, b3):
    x = np.empty(24, dtype=np.float32)
    for i in range(12):
        x[i] = np.sign(s[i])
        x[i + 12] = x[i] * np.log1p(np.float32(abs(s[i]))) * np.float32(0.25)
    u = np.maximum(w0 @ x + b0, np.float32(0))
    v = np.maximum(w1 @ u + b1, np.float32(0))
    t = np.maximum(w2 @ v + b2, np.float32(0))
    return w3 @ t + b3


def weights(model):
    if model.config.features != "compact" or model.config.layers != 3 or model.training:
        raise ValueError("three hidden ReLU layers in evaluation mode required")
    data = tuple(p.detach().cpu().numpy().copy() for p in model.parameters())
    if len(data) != 8:
        raise ValueError("wrong parameter count")
    return data


class Fast:
    def __init__(self, model):
        self.params = weights(model)

    def __call__(self, s):
        return int(infer(s, *self.params).argmax())


def agreement(model, x):
    import torch

    fast = Fast(model)
    with torch.inference_mode():
        p = model(torch.tensor(x)).float().cpu().numpy()
    z = np.stack([infer(tuple(row), *fast.params) for row in x.tolist()])
    return dict(
        n=len(x),
        same=int((p.argmax(1) == z.argmax(1)).sum()),
        max_delta=float(np.max(abs(p - z))),
    )
