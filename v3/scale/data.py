"""Freeze deduplicated training material and disjoint public panels without reading solver scores."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random

from v3.generic.study import save
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import checksum, records, write

from .generate import check_graph, paths, source

HERE = Path(__file__).parent
PLAN = read(HERE / "protocol.json")


def identity(obs):
    """A stricter exclusion than the scoring fingerprint, dropping $d restrictions too."""
    return auxiliary_key(dict(obs, disjoints=[]), obs["goal"])


def public(q):
    return {k: q[k] for k in ("id", "family", "observation")}


def branches(program, arities):
    subtrees = []
    count = 0
    for action in reversed(program):
        if action.startswith("@"):
            subtrees.append(False)
            continue
        children = [subtrees.pop() for _ in range(arities[action])]
        count += sum(children) >= 2
        subtrees.append(True)
    if subtrees != [True]:
        raise ValueError("invalid proof tree")
    return count


def groups(root, role=None):
    plan = read(root / "plan.json")
    manifest = read(root / "manifest.json")
    if manifest["plan"] != checksum(root / "plan.json"):
        raise ValueError("generation plan changed")
    if role:
        for key, expected in PLAN[role].items():
            if key != "train_seeds" and expected != plan[key]:
                raise ValueError(f"{role} does not match {key}")
    for family, arm, seed, path in paths(root, plan):
        if (
            checksum(path / "verified.json")
            != manifest["graphs"][path.relative_to(root).as_posix()]
        ):
            raise ValueError("changed verification record")
        header = check_graph(path, plan)
        rows = records(path / "examples.jsonl")
        if len(rows) != header["generated"] or any(
            (r["family"], r["arm"], r["seed"]) != (family, arm, seed) for r in rows
        ):
            raise ValueError("wrong batch")
        yield family, arm, seed, rows


def summarize(rows):
    return {
        "n": len(rows),
        "depth": Counter(q["depth"] for q in rows),
        "family": Counter(q["family"] for q in rows),
        "arm": Counter(q["arm"] for q in rows),
        "goals": len({q["goal_shape"] for q in rows}),
        "trees": len({q["proof_shape"] for q in rows}),
        "shapes": len({q["shape"] for q in rows}),
        "length": sum(len(r["steps"]) for r in rows),
    }


def publish(folder, role, rows, extra):
    path = folder / f"{role}.jsonl"
    write(path, rows)
    info = {"sha256": checksum(path), **summarize(rows), **extra}
    if role in ("validation", "test", "pilot"):
        public_file = folder / f"{role}.public.jsonl"
        write(public_file, map(public, rows))
        info["public"] = checksum(public_file)
    save(path.with_suffix(".json"), info)
    print(role, info, flush=True)


def load(folder, role, *, visible=False):
    entry = read(folder / f"{role}.json")
    path = folder / (role + (".public" if visible else "") + ".jsonl")
    if checksum(path) != entry["public" if visible else "sha256"]:
        raise ValueError(f"modified data {path}")
    return records(path)


def historical():
    return {
        identity(q["observation"])
        for q in records(HERE.parent / "creation/results/questions.jsonl")
    }


def training(folder, role, sources, previous):
    blocked = historical()
    for name in previous:
        blocked.update(q["key"] for q in load(folder, name))
    seen = set()
    pools = {"warm": [], "pilot": []} if role == "warm" else {role: []}
    totals = Counter()
    for root in sources:
        for _, _, seed, group in groups(root, "warm" if role == "warm" else None):
            if not 1000000 <= seed < 2000000:
                raise ValueError("seed outside training range")
            pilot = (
                role == "warm"
                and seed >= PLAN["warm"]["start"] + PLAN["warm"]["train_seeds"]
            )
            for q in group:
                totals["judgments"] += 1
                if q["depth"] <= 1 or (pilot and not q["eligible"]):
                    continue
                k = identity(q["observation"])
                if k in seen or k in blocked:
                    continue
                seen.add(k)
                q["key"] = k
                pools["pilot" if pilot else role].append(q)
    for name, rows in pools.items():
        if name == "pilot":
            rows = Random(PLAN["selection_seed"]).sample(rows, 1024)
        publish(
            folder,
            name,
            rows,
            {
                "generation": {p.name: checksum(p / "manifest.json") for p in sources},
                "blocked": len(blocked),
                "previous": previous,
                **totals,
            },
        )


def panels(folder, role, root, previous):
    blocked = historical()
    for name in previous:
        blocked.update(q["key"] for q in load(folder, name))
    before = len(blocked)
    raw = {f: [] for f in PLAN["families"]}
    for family, arm, seed, group in groups(root, role):
        raw[family].extend(q for q in group if q["eligible"])
    rng = Random(PLAN["selection_seed"] + int(role == "test"))
    chosen = []
    pools = {}
    for panel in PLAN["panels"]:
        for family in PLAN["families"]:
            _, _, one = source(root / family)
            arity = {
                r.name: len(r.hypotheses)
                for seq in one.index.rules.values()
                for r in seq
            }
            pool = {}
            for q in raw[family]:
                if q["arm"] not in panel["arms"] or q["depth"] < panel["depth"]:
                    continue
                if "branches" not in q:
                    q["branches"] = branches(q["steps"], arity)
                    q["key"] = identity(q["observation"])
                if q["branches"] < panel.get("branches", 0) or q["key"] in blocked:
                    continue
                pool.setdefault(q["key"], q)
            size = panel["test_per_family" if role == "test" else "dev_per_family"]
            print(panel["name"], family, len(pool), size, flush=True)
            pools[panel["name"] + "/" + family] = len(pool)
            rows = rng.sample(list(pool.values()), size)
            for q in rows:
                blocked.add(q["key"])
                chosen.append(dict(q, panel=panel["name"]))
    publish(
        folder,
        role,
        chosen,
        {
            "generation": checksum(root / "manifest.json"),
            "blocked": before,
            "previous": previous,
            "pools": pools,
            "protocol": checksum(HERE / "protocol.json"),
        },
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("role")
    p.add_argument("sources", type=Path, nargs="+")
    p.add_argument("--previous", nargs="+", default=[])
    a = p.parse_args()
    a.folder.mkdir(exist_ok=True, parents=True)
    if (a.folder / f"{a.role}.jsonl").exists():
        p.error("do not overwrite a frozen split")
    if a.role in ("validation", "test"):
        required = ["warm", "pilot"] + (["validation"] if a.role == "test" else [])
        if not set(required) <= set(a.previous) or len(a.sources) != 1:
            p.error("missing previous splits or multiple evaluation sources")
        panels(a.folder, a.role, a.sources[0], a.previous)
    else:
        if a.role != "warm" and not {"warm", "pilot", "validation", "test"} <= set(
            a.previous
        ):
            p.error("expansion must block every held-out question and the warm data")
        training(a.folder, a.role, a.sources, a.previous)


if __name__ == "__main__":
    main()
