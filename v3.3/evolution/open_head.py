"""Calibrate an additional output of the existing encoder on fresh proof attempts.

The only label is whether the fixed prover produced a certificate reading all
assumptions. Source proofs, generator modes and downstream tests stay hidden.
"""

from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

import numpy as np

from .experiment import cohort, input_info, network
from .harness import float_array
from .ledger import checksum, guard, key, read, stop, write
from .lineage import LibraryCost
from .predict import sigmoid
from .prospect import fit_output
from .strict_eval import complete
from .study import basis
from .terms import Clause


def predict(model, readout, inputs):
    w = np.asarray(readout["weight"], dtype=np.float32)
    b = np.asarray(readout["bias"], dtype=np.float32)
    return sigmoid((model.encode(inputs) @ w.T + b)[..., 0])


def load_head(folder, name, parent):
    result = read(folder / "complete.json")
    path = folder / name / "feedback.json"
    if checksum(path) != result["systems"][name]:
        raise ValueError("readout changed")
    spec = read(path)
    if spec["parent"] != parent:
        raise ValueError("wrong encoder")
    return spec


def calibrate(model, inputs, labels, penalty):
    # Keep earlier outputs intact, reuse the very same hidden representation.
    w = dict(model.w)
    if min(labels) == max(labels):
        w["prospect.weight"] = np.zeros_like(w["prospect.weight"])
        w["prospect.bias"] = np.zeros_like(w["prospect.bias"])
        note = dict(
            constant=True, queries=len(labels), successes=sum(labels), parameters=65, penalty=penalty
        )
    else:
        note = fit_output(w, dict(qx=inputs), labels, penalty=penalty)
    return dict(weight=w["prospect.weight"].tolist(), bias=w["prospect.bias"].tolist(), fit=note)


def run(a):
    design = read(a.design)
    registry = read(a.panel / "complete.json")
    plans = read(a.panel / "plan.json")["systems"]
    if checksum(a.panel / "plan.json") != registry["plan"]:
        raise ValueError("bad panel")
    guard(a.panel / "public", a.out, a.models, a.source, a.design, *(basis(a.root, n) for n in plans))
    trials = defaultdict(list)
    for task, receipt in cohort(a.source, "search"):
        n = task["name"]
        plan = task["plan"]
        spec = plan["arms"]
        if (
            plans[n]["config"].get("partition") != "train"
            or plan["inputs"] != input_info(a.root, a.models, n)
            or set(spec) != {design["method"]}
            or spec[design["method"]]["using"] != "base"
            or "verifier" not in receipt["check"]
            or plan["pilot"]
        ):
            raise ValueError("invalid label source")
        trials[n].append(task)
    files = {}
    for n, p in plans.items():
        if set(p["seeds"]) != {t["seed"] for t in trials[n]}:
            raise ValueError("incomplete labels")
        space, model, _, _ = network(a.root, a.models, n, False)
        lib = LibraryCost(space.g, [])
        inputs = []
        labels = []
        seen = set()
        for task in trials[n]:
            stop(a.out)
            s = str(task["seed"])
            path = a.panel / "public" / n / (s + ".json.gz")
            if checksum(path) != task["job"]["public"]:
                raise ValueError("different questions")
            observations = read(a.source / n / s / "answers.json.gz")["results"][design["method"]]
            for raw, (answer, _) in zip(read(path), observations, strict=True):
                q = Clause.read(raw)
                if q.tag() in seen:
                    raise ValueError("duplicate trial")
                seen.add(q.tag())
                labels.append(int(complete(space.g, lib, q, answer[0])))
                inputs.append(space.inspect(q).vector)
        head = calibrate(model, float_array(inputs), labels, design["penalty"])
        record = dict(
            head,
            parent=checksum(a.models / n / "model.json"),
            source=checksum(a.source / "complete.json"),
            panel=registry["plan"],
            design=checksum(a.design),
            problems=key(sorted(seen)),
            labels=key(labels),
        )
        output = a.out / n / "feedback.json"
        write(output, record)
        files[n] = checksum(output)
        print(n, head["fit"])
    write(a.out / "complete.json", dict(systems=files, plan=registry["plan"]))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("root", "models", "panel", "source", "design", "out"):
        p.add_argument(name, type=Path)
    run(p.parse_args())
