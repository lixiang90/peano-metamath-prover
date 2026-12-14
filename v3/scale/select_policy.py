"""Apply selection.md to the development certificates without loading any test file."""

import argparse
from fractions import Fraction
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records
from .trial import fingerprint

TREES = {13: "compactTree", 14: "instancesA", 15: "replayAll"}
MOVES = {
    4: "broadB",
    5: "denseA",
    6: "treeA",
    7: "longWalk",
    8: "longPair",
    9: "longSelf",
    10: "selfTree",
    11: "cutTree",
}
VIEWS = {"": (0, False), "A3n": (0.3, False), "C5n": (0.5, True)}
TREE_PANELS = {
    "pm": ("shuffled", 1024),
    "lo": ("composedDev", 1024),
    "far": ("frontierDev", 512),
    "ig": ("instanceDev", 999),
}


def score(root, name, split, n, method, cap, digest, view=""):
    folder = root / "runs" / name
    plan = read(folder / "plan.json")
    if (
        plan["split"] != split
        or plan["weights"] != digest
        or plan["public"] != checksum(root / "data" / (split + ".public.jsonl"))
        or plan["predictions"] != checksum(folder / "predictions.jsonl")
    ):
        raise ValueError(f"changed run {name}")
    count = 0
    links = {}
    if isinstance(cap, int):
        from v3.rewrites.audit import approved

        if plan["budget"] != cap or plan["limit"] != 95:
            raise ValueError("unexpected budget")
        answers = approved(folder)
        links["all"] = fingerprint(folder / "verified.json")
    else:
        from .certify import approved

        if (
            plan["caps"][method] != cap
            or plan.get("strip", False)
            or (plan.get("blend", 0), plan.get("confidence", False)) != VIEWS[view]
        ):
            raise ValueError(f"unexpected observation or budget for {name}")
        answers = []
        for family in ("pa", "k2"):
            sub = folder / family
            answers.extend(approved(sub))
            links[family] = fingerprint(sub / "verified.json")
    qids = {q["id"] for q in records(root / "data" / (split + ".public.jsonl"))}
    if len(qids) != n or len(answers) != n or qids != {r["id"] for r in answers}:
        raise ValueError("unpaired development examples")
    count = sum(bool(row["results"][method].get("proof")) for row in answers)
    print(name, method, count, n, flush=True)
    return dict(
        name=name, split=split, n=n, method=method, wins=count, certificates=links
    )


def entry(root, model, step):
    base = root / "models" / model
    value = checksum(base / (step + ".pt"))
    if read(base / "results.json")["weights"][step] != value:
        raise ValueError("wrong candidate checkpoint")
    return value


def tree_candidates(root):
    candidates = []
    for v, (blend, confidence) in VIEWS.items():
        for n, model in TREES.items():
            dig = entry(root, model, "best")
            runs = [
                score(
                    root,
                    k + v + str(n),
                    split,
                    size,
                    "reserve10",
                    [64, 48000] if k == "far" else [24, 16000],
                    dig,
                    v,
                )
                for k, (split, size) in TREE_PANELS.items()
            ]
            candidates.append(
                dict(
                    index=n,
                    model=model + "/best",
                    sha256=dig,
                    blend=blend,
                    confidence=confidence,
                    runs=runs,
                )
            )
    return candidates


def move_candidates(root, flat=False):
    candidates = []
    for n, model in MOVES.items():
        if not flat and n < 7:
            continue
        dig = entry(root, model, "last")
        if flat:
            runs = [score(root, "flat" + str(n), "flatDev", 512, "first", 128, dig)]
        else:
            runs = [
                score(root, "wide" + str(n), "dev", 1024, "parts", 32, dig),
                score(root, "distant" + str(n), "distantDev", 512, "parts", 64, dig),
            ]
        candidates.append(dict(index=n, model=model + "/last", sha256=dig, runs=runs))
    return candidates


def select(candidates):
    # Order in the lists above is the deterministic tie-break.
    def macro(r):
        return sum(Fraction(x["wins"], x["n"]) for x in r["runs"]) / len(r["runs"])

    best = max(candidates, key=macro)
    for row in candidates:
        row["mean_rate"] = float(macro(row))
    return dict(
        selection={k: v for k, v in best.items() if k != "runs"}, results=candidates
    )


def run(root, track, out):
    agreed = Path(__file__).with_name("selection.md")
    result = dict(protocol=fingerprint(agreed))
    if track == "scale":
        result["main"] = select(tree_candidates(root))
    else:
        result["main"] = select(move_candidates(root))
        result["flat_expert"] = select(move_candidates(root, True))
    save(out, result)
    print("selected", result["main"]["selection"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("track", choices=["scale", "rewrites"])
    p.add_argument("out", type=Path)
    a = p.parse_args()
    run(a.root, a.track, a.out)
