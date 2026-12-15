"""Propose a finite order symmetry, independent of proof reconstruction."""

from itertools import product
from time import perf_counter
from .lattice import CATALOGUE, LIMIT, table, affine, times, group, matches

CUBIC = {(3, 0): 1, (1, 2): -3, (0, 3): 1}


def evaluate(p, u, v):
    return sum(c * u**i * v**j for (i, j), c in p.items())


def hand():
    def cost(item):
        m, u, v = item
        return sum(map(abs, m)) + abs(u) + abs(v)

    return sorted(
        product(CATALOGUE, range(-LIMIT, LIMIT + 1), range(-LIMIT, LIMIT + 1)), key=cost
    )


def proposal(p, checkpoint=None, limit=128):
    start = perf_counter()
    x = table(p)
    if not 1 <= limit <= 10000:
        raise ValueError("bad proposal limit")
    kind = "size"
    frame = None
    if checkpoint is None:
        ranked = hand()
        digest = None
    else:
        from .coach import restore
        from .orbitfit import OrbitNet, decode
        from .fit import sha
        import torch

        torch.set_num_threads(2)
        from .framefit import FrameNet
        from .frames import recover

        kind = torch.load(checkpoint, weights_only=True, map_location="cpu")["config"][
            "features"
        ]
        if kind not in ("coeffs", "frame"):
            raise ValueError("expected an orbit checkpoint")
        model = restore(FrameNet if kind == "frame" else OrbitNet, checkpoint)
        digest = sha(checkpoint)
        # Same primitive normalization as in the generator.
        from .lattice import normalize
        import numpy as np

        with torch.inference_mode():
            inp = torch.as_tensor(normalize(np.asarray([x], dtype=np.int64)))
            out = model(inp)[0]
            if kind == "frame":
                frame = (-out.numpy()).argsort(kind="stable")
                ranked = [CATALOGUE[i] for i in frame[:limit]]
            else:
                ranked = list(decode(out, limit))
    tested = []
    choice = None
    for trial in ranked[:limit]:
        if frame is not None:
            uv = recover(x, trial)
            if uv is None or max(map(abs, uv)) > LIMIT:
                tested.append([trial, None, None])
                continue
            m, u, v = trial, *uv
        else:
            m, u, v = trial
        tested.append([m, u, v])
        if evaluate(p, u, v) > 0:
            continue
        if matches(x, m, u, v):
            choice = (m, u, v)
            break
    report = dict(
        method=kind,
        tested=len(tested),
        first=tested[0],
        limit=limit,
        choice=choice,
        checkpoint=digest,
        seconds=perf_counter() - start,
    )
    if choice:
        m, u, v = choice
        report.update(
            order=len(group(m)),
            first_map=affine(m, u, v),
            second_map=affine(times(m, m), u, v),
        )
    return choice, report
