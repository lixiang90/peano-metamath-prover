"""Order-robustness controls. Scrub the generation order from premises and variable slots."""

import argparse
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import checksum, write

from .certify import questions

SEED = 41537


def permute(obs, order):
    """Renumber variables *after* reordering so that old slots cannot reveal order."""
    types, names = obs["variable_types"], {}
    if sorted(order) != list(range(len(obs["premises"]))):
        raise ValueError("not a permutation")

    def change(s):
        return " ".join(
            names.setdefault(t, f"v{len(names)}") if t in types else t
            for t in s.split()
        )

    goal = change(obs["goal"])
    premises = [change(obs["premises"][k]) for k in order]
    if names.keys() != types.keys() or obs["proved_intermediates"]:
        raise ValueError("expected a root with mandatory public variables only")
    return {
        "goal": goal,
        "premises": premises,
        "proved_intermediates": [],
        "variable_types": {n: types[t] for t, n in names.items()},
        "disjoints": sorted(sorted([names[x], names[y]]) for x, y in obs["disjoints"]),
    }


def remap(steps, order):
    mapping = {f"@{k}": f"@{i}" for i, k in enumerate(order)}
    return [mapping.get(s, s) for s in steps]


def reorder(q, rng):
    order = list(range(len(q["observation"]["premises"])))
    rng.shuffle(order)
    out = dict(q, observation=permute(q["observation"], order))
    if "steps" in q:
        out["steps"] = remap(q["steps"], order)
    return out


def publish(root, split, tag):
    folder = root / "data"
    dst = folder / (tag + ".public.jsonl")
    if dst.exists():
        raise ValueError("choose a new name")
    rows = questions(root, split)
    variant = []
    changed = 0
    multiple = 0
    for q in rows:
        row = reorder(q, Random(f"{SEED}/{q['id']}"))
        if auxiliary_key(row["observation"], row["observation"]["goal"]) != q["id"]:
            raise ValueError("permutation altered theorem")
        multiple += len(q["observation"]["premises"]) > 1
        changed += q != row
        variant.append(row)
    write(dst, variant)
    meta = {
        "base": split,
        "public": checksum(dst),
        "seed": SEED,
        "multiple": multiple,
        "changed": changed,
        "n": len(rows),
    }
    save(folder / (tag + ".json"), meta)
    print(meta)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("tag")
    a = p.parse_args()
    publish(a.root, a.split, a.tag)
