"""Merge the two training cohorts without importing any evaluation or calibration answers."""

from collections import Counter
from hashlib import sha256

from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.pipeline.freeze import HERE as PIPELINE
from v3.reuse.assets import records

PILOT = PIPELINE / "pilot"


def panels(root, split):
    if split not in ("validation", "test"):
        raise ValueError(split)
    return [
        (source, r)
        for source, path in (("pilot", PILOT), ("extended", root / "release"))
        for r in records(path / f"{split}.jsonl")
    ]


def examples(root):
    second = root / "release"
    catalog = read(PILOT / "catalog.json")
    if catalog != read(second / "catalog.json"):
        raise ValueError("catalog order changed")
    blocked = {r["id"] for split in ("validation", "test") for _, r in panels(root, split)}
    seen, stats, rows = set(), Counter(), []
    for folder in (PILOT, second):
        for name, digest in read(folder / "manifest.json")["sha256"].items():
            if sha256((folder / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
                raise ValueError(f"modified release data in {folder / name}")
        for phase in ("train", "warmup"):
            for r in records(folder / f"{phase}.jsonl"):
                meta = r["metadata"]
                k = (meta["id"], r["task"], meta.get("step"), phase)
                if k in seen:
                    if meta["origin"] != "arithmetic":
                        raise ValueError("overlapping generic training observations")
                    stats["repeated_arithmetic"] += 1
                    continue
                seen.add(k)
                if k[0] in blocked:
                    raise ValueError("training root in held-out pool")
                formula = r["target"].get("formula", r.get("proposal"))
                if formula and auxiliary_key(r["observation"], formula) in blocked:
                    stats["excluded_" + phase] += 1
                    continue
                if r["task"] == "have":
                    stats["copy" if r["target"]["spans"] else "construct"] += int(phase == "train")
                stats[phase + "/" + r["task"]] += 1
                rows.append(r)
    return rows, catalog, stats


def public_state(obs, parser, name):
    """Reconstruct a PA+ target solely from the public, locally numbered symbols."""
    from metamath_generator.model import Hypothesis, Theorem

    known = parser.database.variable_types
    old = known.copy()
    known.update(obs["variable_types"])
    try:

        def formula(s):
            return parser.parse_expression(["|-", *s.split()])

        hs = [Hypothesis("h" + str(i), formula(s)) for i, s in enumerate(obs["premises"])]
        return Theorem(
            name,
            hs,
            formula(obs["goal"]),
            d_constraints=set(map(tuple, obs["disjoints"])),
            variable_types=obs["variable_types"],
        )
    finally:
        known.clear()
        known.update(old)
