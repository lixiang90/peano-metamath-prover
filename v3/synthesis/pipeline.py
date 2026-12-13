"""Deterministic sharded proposal filtering, proof replay, grouped splits and coverage sampling."""

import argparse
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import json
from pathlib import Path
from random import Random
from time import perf_counter

from metamath_generator.model import Theorem
from metamath_generator.parser import parse
from v3.depth.search import Step, arithmetic, ordered_proof
from v3.research.induction import SOURCE, write_json
from .closure import Closure, diagonal_terms, neighborhood, terms_for
from .grow import Generator, Reject
from .metrics import describe, distribution, problem_key, profile
from .quality import elementary_shortcut, positive_model
from .rules import schemas


@dataclass
class Example:
    target: Theorem
    route: Step
    proof: Step
    actions: list
    record: dict
    model: dict
    terms: set


def recover(target, route, catalog, seed, index):
    raw = profile(route)
    if raw["depth"] < 3 or raw["core"] < 2 or elementary_shortcut(target, catalog):
        raise Reject("shallow_or_identity")
    model = positive_model(target, catalog)
    if model is None:
        raise Reject("no_small_positive_model")
    base = terms_for(target, catalog)
    facts = {}
    proof = Closure(catalog, base).solve(target, observed=facts)
    stage = "surface_algebra"
    ordered = ordered_proof(route)
    first_gap = None
    if proof is None:
        first_gap = next((p.rule for p in ordered if set(arithmetic(p.goal, target.variable_types))-base), None)
        diagonal = diagonal_terms(base, facts)
        if diagonal:
            stage = "diagonal"
            base.update(diagonal)
            facts = {}
            proof = Closure(catalog, base).solve(target, observed=facts)
    if proof is None:
        stage = "one_rewrite"
        expanded = neighborhood(base, facts, catalog)
        proof = Closure(catalog, expanded).solve(target)
        if proof is None:
            base = expanded
    actions = []
    if proof is None:
        stage = "hinted"
        extra = {t for p in ordered for t in arithmetic(p.goal, target.variable_types)}
        proof = Closure(catalog, base | extra).solve(target)
        if proof is None:
            raise ValueError(f"failed to reconstruct {target.name} with its full vocabulary")
    if stage in {"one_rewrite", "hinted"}:
        visible = set(base)
        for p in ordered_proof(proof):
            new = set(arithmetic(p.goal, target.variable_types)) - visible
            if new:
                if p.rule == "refl" and stage == "one_rewrite":
                    actions.clear()
                    break
                if p.rule in {"hyp", "refl"} or p.goal == target.conclusion.args[0]:
                    raise Reject("vacuous_hint")
                actions.append(p)
                visible.update(new)
        if not actions and stage == "hinted":
            raise ValueError("inconsistent hint extraction")
    solved = profile(proof)
    used = sum(p.rule == "hyp" for p in ordered_proof(proof))
    row = {**solved, "seed": seed, "index": index, "problem": problem_key(target, catalog),
           "initial_dag": raw["dag"], "initial_uses": raw["uses"], "initial_gap": first_gap,
           "stage": stage, "actions": [p.rule for p in actions], "used_all": used == len(target.hypotheses)}
    return Example(target, route, proof, actions, row, model, base)


def chunk(job):
    seed, start, stop, exploratory, weights = job
    catalog = schemas(parse(SOURCE))
    gen = Generator(catalog, weights)
    counts, rows = Counter(), []
    for i in range(start, stop):
        try:
            target, route = gen.draw(seed, i, exploratory=exploratory)
            row = recover(target, route, catalog, seed, i).record
        except Reject as e:
            counts[str(e)] += 1
            continue
        rows.append(row)
    return rows, counts


def group(row):
    # Fixed on the recovered operation profile, before quota selection.
    bucket = int(row["family"][:8], 16) % 10
    return "test" if bucket == 0 else "validation" if bucket == 1 else "train"


def usable(row):
    return row["used_all"] and row["core"] >= 2 and row["depth"] >= 3


def select(rows, cap, family_cap, *, stage="hinted", prior=()):
    """Each novel problem and each generated or recovered DAG can be admitted only once."""
    seen_problems = {row["problem"] for row in prior}
    seen_proofs = {row[key] for row in prior for key in ("initial_dag", "dag")}
    families, goals, actions = Counter(), Counter(), Counter()
    quota = (cap + 3)//4
    selected = []
    queues = defaultdict(deque)
    for row in rows:
        if usable(row) and row["stage"] == stage and row["actions"]:
            queues[row["actions"][0], row["goal"]].append(row)
    active = deque(sorted(queues))
    while active and len(selected) < cap:
        key = active.popleft()
        queue = queues[key]
        while queue and actions[key[0]] < quota and goals[key[1]] < quota:
            r = queue.popleft()
            proofs = {r["initial_dag"], r["dag"]}
            if r["problem"] in seen_problems or proofs & seen_proofs or families[r["family"]] >= family_cap:
                continue
            selected.append(r)
            seen_problems.add(r["problem"])
            seen_proofs.update(proofs)
            families[r["family"]] += 1
            goals[key[1]] += 1
            actions[key[0]] += 1
            break
        if queue and actions[key[0]] < quota and goals[key[1]] < quota:
            active.append(key)
    return selected


def characterize(rows):
    doc = describe(rows)
    if rows and all(r["actions"] for r in rows):
        first = [r["actions"][0] for r in rows]
        doc["first_hint"] = distribution(first)
        doc["first_hint_counts"] = dict(Counter(first))
        doc["all_hint_counts"] = dict(Counter(a for r in rows for a in r["actions"]))
        doc["hint_steps"] = sum(len(r["actions"]) for r in rows)
    return doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--seeds", type=int, nargs="+", default=[13, 29, 47])
    parser.add_argument("--per-seed", type=int, default=12000)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--limit", type=int, default=128, help="quota for hard problems")
    parser.add_argument("--process-limit", type=int, default=512, help="quota for one-rewrite exercises")
    parser.add_argument("--family-cap", type=int, default=4)
    parser.add_argument("--uniform", action="store_true", help="23-rule initial sampler, with the same 27-rule solver")
    parser.add_argument("--calibration", type=Path, help="independent pilot sampling.json for inverse-frequency sampling")
    args = parser.parse_args()
    if min(args.per_seed, args.workers, args.limit, args.family_cap) < 1 or args.process_limit < 0 or len(set(args.seeds)) != len(args.seeds):
        parser.error("positive budgets and distinct seeds required")
    weights = None
    if args.calibration:
        prior = json.loads(args.calibration.read_text(encoding="utf-8"))
        if set(args.seeds) & {s["seed"] for s in prior["seeds"]}:
            parser.error("calibration seeds and production seeds must be disjoint")
        counts = prior["eligible"].get("goals", {})
        heads = Generator(schemas(parse(SOURCE))).heads
        weights = {h: round((1+counts.get(h, 0))**(-.75), 9) for h in heads}
    jobs = [(seed, start, min(start+256, args.per_seed), not args.uniform, weights)
            for seed in args.seeds for start in range(0, args.per_seed, 256)]
    args.out.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    rows, rejected = [], Counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool, (args.out/"pool.jsonl").open("x", encoding="utf-8") as f:
        for i, (batch, dropped) in enumerate(pool.map(chunk, jobs), 1):
            rejected.update(dropped)
            for r in batch:
                f.write(json.dumps(r, separators=(",", ":"))+"\n")
            rows.extend(batch)
            if i % 40 == 0 or i == len(jobs):
                print(i, "/", len(jobs), "shards,", len(rows), "proposals replayed", flush=True)
    # Mix independent random streams before sampling. No output depends on worker scheduling.
    Random(20261212).shuffle(rows)
    selected = select(rows, args.limit, args.family_cap)
    process = select(rows, args.process_limit, args.family_cap, stage="one_rewrite", prior=selected)
    eligible = [r for r in rows if usable(r) and r["stage"] == "hinted"]
    split_counts = Counter(group(r) for r in selected + process)
    elapsed = perf_counter()-started
    sources = [{"seed": s, "retained": sum(r["seed"] == s for r in rows),
                "selected": sum(r["seed"] == s for r in selected)} for s in args.seeds]
    info = {"seeds": sources, "per_seed": args.per_seed, "workers": args.workers, "uniform": args.uniform,
            "attempts": args.per_seed*len(args.seeds), "elapsed_s": round(elapsed, 3), "rejected": dict(rejected),
            "retained": len(rows), "stages": dict(Counter(r["stage"] for r in rows)),
            "initial_gap": dict(Counter(r["initial_gap"] for r in rows if r["initial_gap"])),
            "shorter": sum(r["uses"] < r["initial_uses"] for r in rows),
            "unused_premises": sum(not r["used_all"] for r in rows),
            "limit": args.limit, "family_cap": args.family_cap, "head_weights": weights, "eligible": characterize(eligible),
            "same_size_unbalanced": characterize(eligible[:len(selected)]),
            "selected": characterize(selected), "process_limit": args.process_limit, "process": characterize(process),
            "splits": dict(split_counts)}
    write_json(args.out/"sampling.json", info)
    with (args.out/"selected.jsonl").open("x", encoding="utf-8") as stream:
        for r in selected + process:
            stream.write(json.dumps(r, separators=(",", ":")) + "\n")
    print(info["stages"], "selected", len(selected), info["splits"], round(elapsed, 2), "s")


if __name__ == "__main__":
    main()
