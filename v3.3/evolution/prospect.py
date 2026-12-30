"""One additional output of the frozen state encoder estimates discovery yield.

Only unmodified, already generated training problems are used to fit this
readout. It never observes a premise-deletion or abstraction evaluation.
"""

import numpy as np

from .ledger import read, stop
from .predict import Portable, sigmoid
from .study import validate_receipt


def outcomes(run, name, arrays):
    targets = []
    order = []
    for task in read(run / "plan.json")["jobs"]:
        if task["name"] != name:
            continue
        stop()
        validate_receipt(run, task, True)
        data = read(run / name / str(task["seed"]) / "episode.json.gz")
        for row, games in zip(data["trace"], data["outcomes"], strict=True):
            for w, table in zip(row["windows"], games, strict=True):
                for (pop, _), item in zip(w["batch"], table, strict=True):
                    order.append((int(pop == "extension"), w["lag"]))
                    targets.append(float(item["responses"][0][0] >= 0))
    if not np.array_equal(order, arrays["qt"]) or len(targets) != len(arrays["qx"]):
        raise ValueError("bad training alignment")
    return np.array(targets, dtype=np.float64)


def fit_output(weights, data, targets, penalty=1.0):
    """Ridge-regularized logistic output on the common 64-dimensional representation."""
    model = Portable(weights)
    x = model.encode(data["qx"]).astype(np.float64)
    center = x.mean(axis=0)
    scale = x.std(axis=0).clip(0.1)
    features = np.column_stack(((x - center) / scale, np.ones(len(x))))
    y = np.asarray(targets, dtype=np.float64)
    if not (0 < y.mean() < 1) or not len(x) == len(y):
        raise ValueError("need observed gains and failures")
    w = np.zeros(features.shape[1], np.float64)
    reg = np.full_like(w, penalty)
    reg[-1] = 0.0

    def loss(u):
        z = features @ u
        return (np.logaddexp(0, z) - z * y).sum() + 0.5 * np.dot(u, reg * u)

    for _ in range(20):
        stop()
        p = sigmoid(features @ w)
        grad = features.T @ (p - y) + reg * w
        hess = (features.T * (p * (1 - p))) @ features + np.diag(reg)
        step = np.linalg.solve(hess, grad)
        if np.abs(step).max() < 1e-8:
            break
        before = loss(w)
        for _ in range(16):
            if loss(w - step) <= before:
                break
            step *= 0.5
        else:
            break
        w -= step
    v = w[:-1] / scale
    bias = w[-1] - center @ v
    weights["prospect.weight"] = v[None, :].astype(np.float32)
    weights["prospect.bias"] = np.array([bias], dtype=np.float32)
    expected = sigmoid(features @ w)
    actual = Portable(weights).prospect(data["qx"])
    error = np.abs(actual - expected)
    if not float(error.max()) < 1e-4:
        raise ValueError("forecast export failed")
    return dict(
        queries=len(y),
        successes=int(y.sum()),
        parameters=len(w),
        penalty=penalty,
        export=float(error.max()),
    )
