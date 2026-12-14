"""Create the two final experiment specs from development-only selections.

This module does not load any held-out prediction. Use trial --freeze to
validate all checkpoints, inputs, and code and commit the resulting lock.
"""

import argparse
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .trial import HERE, LEGACY, fingerprint


def rewrites(main, expert):
    weights = {
        "model": main["model"],
        "adaptive": "mixed" + str(main["index"]) + "/last",
        "expert": expert["model"],
        "prior": "broadB/last",
    }

    def panel(split, budget, batch, *, combined=False, specialist=False, prior=False):
        runs = {"model": ["parts", "first"]}
        if combined:
            runs["adaptive"] = ["planned"]
        if specialist:
            runs["expert"] = ["first"]
        if prior:
            runs["prior"] = ["first"]
        runs["hand"] = ["moving", "retain", "peel", "left", "cut"]
        runs["hand2"] = [
            "factor",
            "stage",
            "regroup",
            "abstract",
            "canonical",
            "context",
        ]
        runs["hand3"] = ["align", "two", "blend", "match", "counts"]
        runs["hand4"] = ["sameParts", "sameFirst", "sameBalance"]
        if combined:
            runs["hand5"] = ["layoutStage", "similar", "similarFactor", "similarPeel"]
        return dict(split=split, cap=budget, batch=batch, policy="parts", runs=runs)

    return dict(
        track="rewrites",
        prefix="final",
        weights=weights,
        policy_model="model",
        panels=dict(
            primary=panel("test", 32, 256),
            distant=panel("distantTest", 64, 128, prior=True),
            flat=panel("flatTest", 128, 128, combined=True, specialist=True),
            extra=panel("test", 128, 192, combined=True),
        ),
    )


def scale(root, main):
    weights = {
        "model": main["model"],
        "prior": "costTree/best",
        "counts": "countsA/last",
    }
    if main["blend"]:
        weights["single"] = main["model"]

    def panel(
        split,
        cap=24,
        batch=192,
        *,
        legacy=False,
        double=False,
        prior=False,
        parent=None,
        subset=False,
        compare=False,
        plain=False,
    ):
        runs = {"model": ["reserve10"]}
        if prior:
            runs["prior"] = ["reserve10"]
        if compare or split in {"stressTest", "history", "shuffledTest"}:
            runs["counts"] = ["reserve10"]
        if compare and "single" in weights:
            runs["single"] = ["reserve10"]
        runs["hand"] = ["order", "support", "focus", "hardest", "lookahead"]
        if plain:
            runs["plain"] = ["short", "match"]
        if legacy:
            runs["legacy"] = LEGACY
        setting = dict(
            split=split,
            cap=[cap, {24: 16000, 48: 32000, 64: 48000}[cap]],
            batch=batch,
            policy="reserve10",
            runs=runs,
        )
        if main["blend"]:
            setting["blends"] = dict(model=main["blend"])
            if main["confidence"]:
                setting["confidence"] = ["model"]
        if parent:
            setting["from"] = parent
        if subset:
            setting["subset"] = True
        if double:
            setting["double"] = True
        return setting

    return dict(
        track="scale",
        prefix="final",
        weights=weights,
        policy_model="model",
        audit=checksum(root / "overlapInstances.json"),
        panels=dict(
            primary=panel("test", legacy=True, double=True, compare=True, plain=True),
            far=panel("frontierTest", 64, 96, prior=True, compare=True),
            joined=panel(
                "composedTest", 24, 128, legacy=True, compare=True, plain=True
            ),
            instance=panel(
                "instanceTest", 24, 128, parent="joined", subset=True, compare=True
            ),
            deep=panel("stressTest", 48, 96),
            extra=dict(panel("test", 48, plain=True), legacy_from="primary"),
            shuffled=panel("shuffledTest", parent="primary"),
            noise=panel("noiseTest", parent="primary"),
            side=panel("sideTest", parent="primary"),
            history=panel("history", legacy=True, plain=True),
        ),
    )


def experiment(root, track):
    path = HERE.parent / track / "selection.json"
    selection = read(path)
    if selection["protocol"] != fingerprint(HERE / "selection.md"):
        raise ValueError("changed selection procedure")
    main = selection["main"]["selection"]
    if track == "rewrites":
        expert = selection["flat_expert"]["selection"]
        spec = rewrites(main, expert)
        bundle = read(
            root / "models" / spec["weights"]["adaptive"].split("/")[0] / "results.json"
        )
        if (
            bundle["move_sha256"] != main["sha256"]
            or bundle["rank_sha256"]
            != read(HERE.parent / "rewrites" / "witness_training.json")["weights"][
                "best"
            ]
        ):
            raise ValueError("unexpected planner")
    else:
        spec = scale(root, main)
    for item in [main] + ([expert] if track == "rewrites" else []):
        if item["sha256"] != checksum(root / "models" / (item["model"] + ".pt")):
            raise ValueError("selected checkpoint changed")
    return dict(spec, selection=fingerprint(path), design=fingerprint(Path(__file__)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("track", choices=["scale", "rewrites"])
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    save(a.destination, experiment(a.root, a.track))
