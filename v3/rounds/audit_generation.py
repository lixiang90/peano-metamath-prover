"""Check the origin of round-two examples against seeded generation, without retraining."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from metamath_generator.generic import GenericConfig
from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from v3.generic.joins import JoinGenerator
from v3.generic.study import inspect, run, save
from v3.generic.transfer import read
from v3.pipeline.dataset import arithmetic, auxiliary_key
from v3.reuse.assets import NAME, SOURCE, checksum, records
from v3.synthesis.grow import Generator
from v3.synthesis.rules import schemas
from .algebra import expose, extend
from .data import PILOT, examples, public_state

HERE = Path(__file__).parent
RELEASE = HERE / "results"


def require(condition, source):
    if not condition:
        raise ValueError(f"Generation audit failed at {source}")


def replay(job):
    """Reconstruct the source proof, including every generated intermediate."""
    folder, mode, seed, steps = job
    cfg = GenericConfig(seed=seed)
    with TemporaryDirectory() as tmp:
        dest = Path(tmp) / "batch"
        if mode.startswith("algebra/"):
            old, new, _ = extend(parse(SOURCE))
            db = TokenDatabase.from_file(SOURCE)
            rules = {"algebra/source": {}, "algebra/old": old, "algebra/new": old | new}[mode]
            expose(db, rules.values())
            g = JoinGenerator(db, cfg)
            g.generate(steps)
            g.export(dest, "|-")
            inspect(g, "|-", dest)
        else:
            _, _, status = run((SOURCE, dest, mode, cfg, steps, "|-", None))
            saved = read(folder / "run.json")
            require(
                saved["verification"] == "official"
                and saved["sha256"] == status["sha256"] == checksum(folder / "generated.mm"),
                folder,
            )
        for file in ("theorems.jsonl", "audit.jsonl", "cuts.jsonl"):
            require(records(dest / file) == records(folder / file), folder / file)
    return mode


def jobs(pilot, root):
    for raw in (pilot / "raw", root / "raw", root / "fresh"):
        m = read(raw / "manifest.json")
        for seed in m["seeds"]:
            for mode in m["modes"]:
                yield raw / NAME / mode / str(seed), mode, seed, m["steps"]
    for mode in ("algebra/source", "algebra/old", "algebra/new"):
        for seed in (5189, 5197, 5209):
            yield root / mode / str(seed), mode, seed, 600


def legacy(rows):
    """Replay the smaller arithmetic generator directly from seed and sample index."""
    config = read(HERE.parent / "synthesis/results.json")["sampling"]
    generator = Generator(schemas(parse(SOURCE)), config["head_weights"])
    original = records(HERE.parent / "synthesis/data/train.jsonl")
    transformed = list(arithmetic())
    cases = {}
    for src, r, t in zip(original, rows, transformed, strict=True):
        meta = r["metadata"]
        name = meta["source_id"]
        _, seed, index = name.split("_")
        if name not in cases:
            theorem, proof = generator.draw(int(seed), int(index), exploratory=not config["uniform"])
            obs = src["observation"]
            require(
                theorem.name == name
                and str(proof.goal) == obs["goal"]
                and [str(h.expr.args[0]) for h in theorem.hypotheses] == obs["premises"]
                and theorem.variable_types == obs["variable_types"],
                name,
            )
            cases[name] = meta["method"]
        require(
            t["metadata"] == meta
            and t["observation"] == r["observation"]
            and t["target"]["formula"] == r["target"]["formula"],
            name,
        )
    return {"rows": len(rows), "questions": len(cases), "first_method": Counter(cases.values())}


def distribution(items):
    return {
        "questions": len(items),
        "shapes": len({r["shape"] for r in items}),
        "roots": Counter(r["root"] for r in items),
        "modes": Counter(r["batch"].split("/")[0] for r in items),
    }


def shortcuts(directed):
    """Post-hoc template checks. Predict the recorded answer, without executing a proof."""
    parser = MetamathParser()
    parser.database = parse(SOURCE)
    hits = Counter()
    for r in directed:
        obs, kind = r["observation"], r["task"]
        if kind == "induct":
            words = obs["goal"].split()
            first = any(words[i : i + 3] == ["*", "0", "v0"] for i in range(len(words) - 2))
            hits[kind] += r["target"]["variable"] == ("v0" if first else "v1")
        elif kind == "witness":
            goal = public_state(obs, parser, "check").conclusion.args[0]
            if goal.op != "exists":
                continue
            binder, equality = goal.args
            if equality.op != "=":
                continue
            left, right = equality.args
            n = 0
            while right.op == "S":
                n += 1
                right = right.args[0]
            if left.op == right.op == "+" and binder in left.args:
                proposed = "S " * n + str(right.args[left.args.index(binder)])
                hits[kind] += proposed == r["target"]["term"]
    return hits


def arithmetic_controls(root):
    result = {}
    for mode in ("source", "old", "new"):
        rows = [
            r
            for s in (5189, 5197, 5209)
            for r in records(root / "algebra" / mode / str(s) / "audit.jsonl")
            if r["cut"]
        ]
        roots = Counter(r["root"] for r in rows)
        result[mode] = {"cuts": len(rows), "roots": len(roots), "top": dict(roots.most_common(3))}
    return result


def analyze(pilot, root, workers):
    batches = list(jobs(pilot, root))
    if workers:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for i, _ in enumerate(pool.map(replay, batches), 1):
                if i % 10 == 0:
                    print(i, len(batches), flush=True)
    from .formula import extra

    combined, _, counts = examples(root)
    added = list(extra(root, combined))
    primary = [r for r in combined if r["metadata"]["evidence"] != "reference"]
    weak = [r for r in combined if r["metadata"]["evidence"] == "reference"] + added
    require(
        primary == records(RELEASE / "train.jsonl") and weak == records(RELEASE / "warmup.jsonl"), "release"
    )
    require(
        counts == read(root / "fit/train.json")["counts"]
        and sum(r["task"] == "have" for r in combined + added) == read(root / "decoder/train.json")["counts"],
        "fit",
    )

    train = {}
    raw = []
    panels = {}
    for path, release in ((pilot, PILOT), (root, root / "release")):
        plan = read(release / "manifest.json")["plan"]
        for seed in plan["splits"]["train"]["seeds"]:
            for mode in plan["modes"]:
                raw.extend(records(path / "raw" / NAME / mode / str(seed) / "audit.jsonl"))
        for split in ("train", "validation", "test"):
            rows = records(path / "frozen" / (split + ".private.jsonl"))
            cache = {}
            for q in rows:
                tag = q["batch"]
                if tag not in cache:
                    cache[tag] = {r["id"]: r for r in records(path / "raw" / NAME / tag / "audit.jsonl")}
                rec = cache[tag][q["label"]]
                require(
                    q["id"] == rec["problem"] == auxiliary_key(q["observation"], q["observation"]["goal"])
                    and q["root"] == rec["root"]
                    and q["shape"] == rec["shape"],
                    q["id"],
                )
                if split == "train":
                    train[q["id"]] = q
            if split != "train":
                public = records(release / (split + ".jsonl"))
                require([{"id": q["id"], "observation": q["observation"]} for q in rows] == public, split)
                panels.setdefault(split, []).extend(q["id"] for q in rows)
    fresh = records(root / "confirm/private.jsonl")
    lookup = {
        (mode, seed, r["id"]): r["problem"]
        for folder, mode, seed, _ in batches
        if folder.is_relative_to(root / "fresh")
        for r in records(folder / "audit.jsonl")
    }
    panels["confirm"] = [q["id"] for q in fresh]
    for q, s in zip(fresh, records(root / "confirm/questions.jsonl"), strict=True):
        require(
            q["id"]
            == s["id"]
            == lookup[q["mode"], q["seed"], q["label"]]
            == auxiliary_key(s["observation"], s["observation"]["goal"]),
            q["id"],
        )

    generic = [r for r in combined if r["metadata"]["origin"] == "generic"]
    for r in generic:
        require(r["observation"] == train[r["metadata"]["id"]]["observation"], r["metadata"]["id"])

    def subset(task=None):
        keys = {r["metadata"]["id"] for r in generic if task is None or r["task"] == task}
        return distribution([train[k] for k in sorted(keys)])

    arith = legacy([r for r in primary if r["metadata"]["origin"] == "arithmetic"])
    directed = records(RELEASE / "directed.jsonl")
    directed_ids = {r["metadata"]["id"] for r in directed}
    used = {r["metadata"]["id"] for r in combined + added}
    require(
        not directed_ids.intersection(used)
        and not any(directed_ids.intersection(p) for p in panels.values()),
        "directed overlap",
    )
    base = TokenDatabase.from_file(SOURCE)
    logical = [r for r in base.assertions.values() if r.expression[0] == "|-"]
    return {
        "replayed_batches": Counter(m for _, m, _, _ in batches) if workers else None,
        "logical_assertions": len(logical),
        "by_essential_count": Counter(len(a.essential) for a in logical),
        "explicit_inputs": {a.label: len(a.essential) for a in logical if a.essential},
        "generic_before_filter": {
            "judgments": len(raw),
            "root_count": len({q["root"] for q in raw}),
            "depth_at_least_three": Counter(q["root"] for q in raw if q["depth"] >= 3),
        },
        "generic_frozen": distribution(list(train.values())),
        "generic_used": subset(),
        "arithmetic_controls": arithmetic_controls(root),
        "generic_per_task": {k: subset(k) for k in ("gate", "retrieve", "have")},
        "primary": Counter(r["metadata"]["origin"] for r in primary),
        "weak": Counter(r["metadata"]["evidence"] for r in weak),
        "all_training_rows": len(combined) + len(added),
        "all_training_questions": len(used),
        "legacy": arith,
        "evaluation": {k: len(v) for k, v in panels.items()},
        "separate_directed": Counter(r["task"] for r in directed),
        "posthoc_shortcut_hits": shortcuts(directed),
        "directed_overlap": 0,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pilot", type=Path)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=4, help="0 skips token-batch regeneration")
    args = p.parse_args()
    save(args.out, analyze(args.pilot, args.root, args.workers))
