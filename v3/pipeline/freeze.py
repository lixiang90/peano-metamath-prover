"""Lock the public questions before collecting search outcomes."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random

from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import bank, read
from v3.reuse.assets import NAME, SOURCE, checksum, records, write


HERE = Path(__file__).parent
LIB = HERE.parent/"reuse"
SPLITS = ("train", "calibration", "validation", "test")


def history(plan=None):
    # Prior donor pools and both old one-step panels, including 1019.
    seen = set((HERE/"previous.txt").read_text(encoding="ascii").splitlines())
    if plan and plan.get("exclude_pilot"):
        seen.update((HERE/"previous_pilot.txt").read_text(encoding="ascii").splitlines())
    for file in ("results.json", "confirmation.json"):
        seen.update(read(LIB/file)["manifest"]["seeds"])
    for file in ("pilot.jsonl", "balanced.jsonl"):
        seen.update(r["metadata"]["problem"] for r in records(HERE.parent/"generic"/file))
    compact = TokenDatabase.from_file(LIB/"library.mm")
    seen.update(public_key(a) for a in compact.assertions.values() if a.kind == "$p")
    return seen


def statement(rule):
    """Number variables by public occurrence, locally per statement, never by batch IDs."""
    names = {}
    def render(expr):
        if expr[0] != "|-":
            raise ValueError("PA+ judgment expected")
        return " ".join(names.setdefault(t, f"v{len(names)}") if t in rule.variable_types else t
                        for t in expr[1:])
    goal = render(rule.expression)
    premises = [render(h.expression) for h in rule.essential]
    if names.keys() != rule.variable_types.keys():
        raise ValueError("variable not declared by the public problem")
    return {"goal": goal, "premises": premises, "proved_intermediates": [],
            "variable_types": {v: rule.variable_types[k] for k, v in names.items()},
            "disjoints": sorted(sorted((names[x], names[y])) for x, y in rule.disjoints)}, names


def pick(pools, seen, count, cap):
    shapes, result = Counter(), []
    while any(pools) and len(result) < count:
        for pool in pools:
            while pool and len(result) < count:
                row = pool.pop()
                if row["id"] in seen or (cap and shapes[row["shape"]] >= cap):
                    continue
                seen.add(row["id"])
                shapes[row["shape"]] += 1
                result.append(row)
                break
    if len(result) != count:
        raise ValueError(f"short cohort ({len(result)} of {count}), increase attempts before search")
    return result


def freeze(raw, dest, plan_file):
    plan, generated = read(plan_file), read(raw/"manifest.json")
    roles = plan["splits"]
    seeds = [s for role in SPLITS for s in roles[role]["seeds"]]
    if (len(seeds) != len(set(seeds)) or generated["seeds"] != seeds or generated["head"] != "|-"
            or generated["steps"] != plan["attempts_per_batch"] or generated["sources"] != [NAME]
            or generated["modes"] != plan["modes"] or not generated["verifier"]):
        raise ValueError("generation and split plan do not agree")
    src = TokenDatabase.from_file(SOURCE)
    source_hash = sha256(" ".join(src.source_tokens).encode()).hexdigest()
    seen = history(plan)
    manifest = {"plan": plan, "source": source_hash, "library": checksum(LIB/"library.mm"),
                "blocked": len(seen), "blocked_hash": sha256(" ".join(sorted(seen)).encode()).hexdigest(),
                "generation": generated, "batches": {}, "cohorts": {}}
    dest.mkdir(parents=True, exist_ok=False)
    train_shapes = set()
    for role in SPLITS:
        pools = []
        for seed in roles[role]["seeds"]:
            for mode in plan["modes"]:
                tag = f"{mode}/{seed}"
                folder = raw/NAME/tag
                info = read(folder/"run.json")
                if (info["source_hash"] != source_hash or info["mode"] != mode or info["seed"] != seed
                        or info["steps"] != generated["steps"]):
                    raise ValueError(f"unexpected generation batch {tag}")
                manifest["batches"][tag] = {f: checksum(folder/f) for f in ("generated.mm", "audit.jsonl")}
                pool = []
                for r, rule in bank(folder):
                    if r["direct"] != "excluded" or r["depth"] < plan["min_depth"]:
                        continue
                    obs, _ = statement(rule)
                    pool.append({"id": r["problem"], "batch": tag, "label": rule.label, "observation": obs,
                                 "shape": r["shape"], "depth": r["depth"], "root": r["root"]})
                Random(f"{plan['seed']}/{tag}").shuffle(pool)
                pools.append(pool)
        rows = pick(pools, seen, roles[role]["count"], plan["max_train_per_shape"] if role == "train" else None)
        shapes = Counter(r["shape"] for r in rows)
        if role == "train":
            train_shapes.update(shapes)
        private, public = dest/f"{role}.private.jsonl", dest/f"{role}.jsonl"
        write(private, rows)
        write(public, ({"id": r["id"], "observation": r["observation"]} for r in rows))
        manifest["cohorts"][role] = {"size": len(rows), "shapes": len(shapes), "top_shape": max(shapes.values()),
                                     "unseen_vs_train": sum(r["shape"] not in train_shapes for r in rows),
                                     "public": checksum(public), "private": checksum(private)}
    save(dest/"manifest.json", manifest)
    print(manifest["cohorts"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--plan", type=Path, default=HERE/"plan.json")
    args = parser.parse_args()
    freeze(args.raw, args.dest, args.plan)
