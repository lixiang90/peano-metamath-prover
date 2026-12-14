"""Build independent PA+ / K2 proof graphs and export full source-rule proof trees."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from metamath_generator.token_mm import TokenDatabase
from v3.extraction.diversity import OneStep, goal_key
from v3.extraction.extract import K2, build
from v3.extraction.study import library, visible
from v3.generic.study import save
from v3.generic.trace import profile, public_key, trace
from v3.generic.transfer import read
from v3.growth.policy import MODES, RULES, sampler
from v3.growth.study import CREDIT
from v3.pipeline.freeze import statement
from v3.reuse.assets import checksum, write

from .verify import verify


def flatten(tree):
    """A variable-length preorder program. A public premise is a leaf with a local index."""
    if isinstance(tree, int):
        yield f"@{tree}"
    else:
        name, args = tree
        yield name
        for t in args:
            yield from flatten(t)


@lru_cache(maxsize=2)
def source(folder):
    db, meta = library(folder)
    actions = set(visible(meta, RULES))
    return meta, actions, OneStep(db, visible(meta, "all"))


def examples(g, path, family, arm, seed, actions, one):
    proof = TokenDatabase.from_file(path)
    if proof.verified_proofs != g.database.verified_proofs + len(g.generated):
        raise ValueError("incomplete internal verification")
    trees = {}
    for item in g.generated:
        a = item.assertion
        tree, _, _ = trace(g, a, item.proof, trees)
        trees[a.label] = tree
        if a.expression[0] != "|-":
            continue
        raw = proof.assertions[a.label]
        if a != raw:
            raise ValueError("changed generated assertion")
        props = profile(tree)
        if not set(props["rules"]) <= actions:
            raise ValueError("private label in expanded program")
        obs = statement(a)[0]
        steps = list(flatten(tree))
        yield {
            "id": public_key(a),
            "observation": obs,
            "steps": steps,
            "family": family,
            "seed": seed,
            "arm": arm,
            "label": a.label,
            "depth": props["depth"],
            "goal_shape": goal_key(a),
            "proof_shape": props["proof"],
            "shape": props["shape"],
            "eligible": props["depth"] >= 3 and not one.check(raw),
        }


def grow(job):
    root, family, arm, seed, steps, depth = job
    folder = root / family
    dest = folder / arm / str(seed)
    meta, actions, one = source(folder)
    g = sampler(folder, arm, seed, read(CREDIT)["libraries"][family])
    if depth != 8:
        g.config = replace(g.config, max_proof_depth=depth)
    before = perf_counter()
    g.generate(steps)
    files = g.export(dest, typecode="|-")
    path = files["metamath"]
    rows = list(examples(g, path, family, arm, seed, actions, one))
    write(dest / "examples.jsonl", rows)
    info = {
        "source": meta["sha256"],
        "seed": seed,
        "arm": arm,
        "family": family,
        "attempts": g.stats["attempts"],
        "generated": len(rows),
        "eligible": sum(r["eligible"] for r in rows),
        "sha256": checksum(path),
        "rows": checksum(dest / "examples.jsonl"),
        "seconds": round(perf_counter() - before, 3),
    }
    if info["attempts"] != steps:
        raise ValueError("generator did not consume its budget")
    return dest, info


def check_graph(folder, plan):
    header = read(folder / "verified.json")
    logdir = folder
    if (
        header["sha256"] != checksum(folder / "generated.mm")
        or header["rows"] != checksum(folder / "examples.jsonl")
        or header["source"] != plan["sources"][header["family"]]
        or header["official"]["verifier"] != plan["verifier"]
        or header["official"]["sha256"] != header["sha256"]
        or header["attempts"] != plan["steps"]
        or not header["official"]["logs"][-1][2]
        or any(
            checksum(logdir / fn) != digest
            for fn, digest, _ in header["official"]["logs"]
        )
        or (header["family"], header["arm"], str(header["seed"])) != folder.parts[-3:]
    ):
        raise ValueError(f"mismatched batch {folder}")
    return header


def paths(root, plan):
    for i in range(plan["start"], plan["start"] + plan["seeds"]):
        for family in plan["families"]:
            for arm in plan["arms"]:
                yield family, arm, i, root / family / arm / str(i)


def generate(args):
    root = args.dest
    exe = args.metamath
    root.mkdir(exist_ok=True, parents=True)
    plan = {
        "start": args.start,
        "seeds": args.count,
        "steps": args.steps,
        "depth": args.depth,
        "families": args.families,
        "arms": args.arms,
        "sources": {},
        "credit": checksum(CREDIT),
        "verifier": checksum(exe),
    }
    for family in args.families:
        folder = root / family
        if not folder.exists():
            build(folder, K2 if family == "k2" else None, exe)
        manifest = read(folder / "manifest.json")
        if (
            manifest["official"] != plan["verifier"]
            or checksum(folder / "rules.mm") != manifest["sha256"]
        ):
            raise ValueError("rule library changed")
        plan["sources"][family] = manifest["sha256"]
    if (root / "plan.json").exists() and plan != read(root / "plan.json"):
        raise ValueError("use a fresh folder when changing the job")
    save(root / "plan.json", plan)
    jobs = []
    headers = []
    for family, arm, seed, dest in paths(root, plan):
        if (dest / "verified.json").exists():
            headers.append(check_graph(dest, plan))
        else:
            jobs.append((root, family, arm, seed, args.steps, args.depth))
    total = len(jobs) + len(headers)
    print(root, "completed", len(headers), "of", total, flush=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for dest, info in pool.map(grow, jobs):
            info["official"] = verify(dest / "generated.mm", exe)
            if info["official"]["sha256"] != info["sha256"]:
                raise ValueError("proof changed before official verification")
            save(dest / "verified.json", info)
            headers.append(check_graph(dest, plan))
            if len(headers) % 8 == 0 or len(headers) == total:
                print(
                    root,
                    len(headers),
                    "of",
                    total,
                    sum(h["generated"] for h in headers),
                    "judgments",
                    sum(h["eligible"] for h in headers),
                    "eligible",
                    flush=True,
                )
    save(
        root / "manifest.json",
        {
            "plan": checksum(root / "plan.json"),
            "graphs": {
                p.relative_to(root).as_posix(): checksum(p / "verified.json")
                for *_, p in paths(root, plan)
            },
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dest", type=Path)
    p.add_argument("--start", type=int, required=True)
    p.add_argument("--count", type=int, required=True)
    p.add_argument("--steps", type=int, default=600)
    p.add_argument("--depth", type=int, default=8)
    p.add_argument("--families", choices=["pa", "k2"], nargs="+", default=["pa", "k2"])
    p.add_argument(
        "--arms", choices=list(MODES), nargs="+", default=["balanced", "feedback"]
    )
    p.add_argument("--workers", type=int, default=10)
    p.add_argument("--metamath", type=Path, required=True)
    a = p.parse_args()
    if min(a.steps, a.depth, a.workers, a.count) < 1 or any(
        len(set(s)) != len(s) for s in [a.families, a.arms]
    ):
        p.error("expected positive budgets and unique families and arms")
    generate(a)
