"""Compare a single search against a larger joint budget on the same goals.

This is a diagnostic on previously scored examples. Never train on those
examples or change which weights are being scored.
"""

import argparse
from copy import deepcopy
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.scale.budgets import compare
from v3.scale.outcomes import results, source
from v3.scale.trial import fingerprint, freeze, jobs, load_lock

HERE = Path(__file__).parent
BASE = HERE / "extend_lock.json"
EXTRA = HERE / "effort_lock.json"


def design():
    spec = deepcopy(read(BASE)["spec"])
    spec["prefix"] = "effort"
    spec["previous"] = fingerprint(BASE)
    spec["weights"] = {"paired": spec["weights"]["paired"]}
    p = spec["panels"]["primary"]
    if p["cap"] != 128 or p["policy"] != "parts" or spec["policy_model"] != "paired":
        raise ValueError("unexpected original experiment")
    p["cap"] *= 4
    p["runs"] = {
        k: v for k, v in p["runs"].items() if k.startswith("hand") or k == "paired"
    }
    return spec


def report(root):
    small = load_lock(root, BASE)
    large = load_lock(root, EXTRA)
    if large["spec"] != design() or small["inputs"] != large["inputs"]:
        raise ValueError("changed inputs, methods, or budgets")
    items = source(root, "extendedTest", True)
    prior, _, initial = results(root, small, "primary", items)
    more, _, controls = results(root, large, "primary", items)
    if set(initial) != set(controls) or len(controls) != 19:
        raise ValueError("expected the same 19 controls")
    key = "paired.parts"
    config = read(HERE / "protocol.json")
    groups = {}
    for tag in ["all", "at_least_40", "30_to_34"]:
        ids = [i for i, q in enumerate(items) if tag == "all" or q["panel"] == tag]

        def subset(rows):
            return [rows[i] for i in ids]

        data = subset(items)
        opponents = {k: subset(more[k]) for k in controls}
        policy = subset(prior[key])
        upgraded = subset(more[key])
        groups[tag] = dict(
            n=len(ids),
            original=compare(data, policy, opponents, config),
            expanded=compare(data, upgraded, opponents, config),
            gain=compare(data, upgraded, {"original": policy}, config)["union"],
        )
        print(tag, len(ids), groups[tag]["original"]["union"], flush=True)
    return dict(
        original=fingerprint(BASE),
        expanded=fingerprint(EXTRA),
        policy=key,
        controls=len(controls),
        groups=groups,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--seal", action="store_true")
    a = p.parse_args()
    if a.seal:
        spec = design()
        if a.out.exists() or any(
            (a.root / "runs" / j["name"]).exists() for j in jobs(spec)
        ):
            raise FileExistsError("need a fresh experiment")
        save(a.out, freeze(a.root, spec))
    else:
        save(a.out, report(a.root))
