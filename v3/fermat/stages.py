"""Export one checked theorem per induction instead of holding the full text.

All stages are appended in dependency order. Each later stage imports only the
previous proved statement. The final file must pass a full Metamath replay.
"""

from dataclasses import asdict
import gc

from metamath_generator.model import Hypothesis
from pa_prover_v21.kernel import N
from v3.boundary.recheck import contract
from .compact import Compact
from .differences import X, Y, derive, horner, statement


def segment(db, lemmas, label, step, expr, prior, folder, index, compress=False):
    target = statement(label, step.target, expr)
    b = Compact(db, target.variable_types, target.d_constraints)
    previous = None if prior is None else b.ax(prior, dict(x0=X, x1=Y))
    proof, formula = derive(b, lemmas, step, expr, previous)
    path = folder / f"stage_{index}.mm"
    if compress:
        from .compressed import export as closed

        count = closed(b, proof, target, path)
    else:
        count = b.export(proof, target, path)
    b._instance.cache_clear()
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    contract(raw, target)
    if label in db.logical_assertions:
        raise ValueError("reused induction label")
    prefix = f"s{index}_"
    raw = raw.replace(b"v21_result", label.encode("ascii")).replace(
        b"v21_", prefix.encode("ascii")
    )
    target.floating = tuple(
        Hypothesis(f"{prefix}f{i}", N("var", v)) for i, v in enumerate([X, Y])
    )
    db.logical_assertions[label] = target
    return raw, dict(
        plan=asdict(step),
        conclusion=str(proof.formula),
        increment=formula,
        statements=count,
        dependency=prior,
        label=label,
    )


def export(db, lemmas, target, t, steps, folder, file, compress=False):
    history = []
    prior = None
    for i in reversed(range(len(steps))):
        step = steps[i]
        expr = t if i == 0 else horner(X, step.target.polynomial)
        label = target.name if i == 0 else target.name + "_aux" + str(i)
        raw, info = segment(db, lemmas, label, step, expr, prior, folder, i, compress)
        file.write(raw)
        print("stage", label, len(raw), info["statements"], flush=True)
        history.append(info)
        prior = label
        del raw
        gc.collect()
    if history[-1]["conclusion"] != str(target.conclusion.args[0]):
        raise ValueError("wrong exported root")
    return history, sum(s["statements"] for s in history)
