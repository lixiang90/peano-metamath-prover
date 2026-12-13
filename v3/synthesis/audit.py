"""Reconstruct a selected corpus, re-solve every intervention and publish only certified examples."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
import json
from pathlib import Path
from random import Random
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.kernel import N
from pa_prover_v21.library import source_digest
from v3.depth.certificates import Certificates, declarations, proof_trace
from v3.depth.search import arithmetic
from v3.research.induction import SOURCE, write_json
from .closure import Closure, neighborhood
from .control import comparison
from .grow import Generator
from .metrics import profile
from .pipeline import group, recover, characterize, select, usable
from .rules import schemas


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def replay(example, catalog, submit):
    """The generator supplies terms. None of the proposed propositions are accepted as premises."""
    t, baseline = example.target, example.terms
    known = {}
    if Closure(catalog, baseline).solve(t, observed=known) is not None:
        raise ValueError("target already solved before intervention")
    terms = set(baseline)
    verified = []
    for step in example.actions:
        subgoal = replace(t, conclusion=N("|-", step.goal))
        terms.update(arithmetic(step.goal, t.variable_types))
        proof = Closure(catalog, terms).solve(subgoal)
        if proof is None or step.goal == t.conclusion.args[0]:
            raise ValueError("unproved, circular or out-of-scope intermediate")
        verified.append({"op": "HAVE", "formula": str(step.goal), "certificate": submit(subgoal, proof),
                         "rule": proof.rule})
    result = Closure(catalog, terms).solve(t)
    if result is None:
        raise ValueError("original goal failed to replay")
    intervention = submit(t, result)
    # Drop one proposal at a time to measure dependence on this particular set.
    for i, entry in enumerate(verified):
        remaining = baseline | {n for j, step in enumerate(example.actions) if i != j
                                for n in arithmetic(step.goal, t.variable_types)}
        entry["needed_with_others"] = Closure(catalog, remaining).solve(t) is None
    diagnostics = {"new_terms": len(terms-baseline), "root_proof": intervention}
    if example.record["stage"] == "hinted":
        candidates = sorted(neighborhood(baseline, known, catalog)-baseline,
                            key=lambda x: (sum(1 for _ in x.walk()), str(x)))
        for label, cap in (("same_term_count", len(terms-baseline)), ("extra64", 64)):
            alternative = Closure(catalog, baseline | set(candidates[:cap])).solve(t)
            diagnostics[label] = submit(t, alternative) if alternative else None
    return verified, diagnostics


def shortcut_scores(rows):
    """Test whether just the goal predicate predicts the hidden action's final rule."""
    train = [r for r in rows if group(r) == "train"]
    test = [r for r in rows if group(r) == "test"]
    if not train or not test:
        return {"test_cases": len(test)}
    most = Counter(r["actions"][0] for r in train).most_common(1)[0][0]
    counts = defaultdict(Counter)
    for r in train:
        counts[r["goal"]][r["actions"][0]] += 1
    hits = 0
    for r in test:
        pred = counts[r["goal"]].most_common(1)[0][0] if r["goal"] in counts else most
        hits += pred == r["actions"][0]
    return {"test_cases": len(test), "constant_hits": sum(r["actions"][0] == most for r in test),
            "goal_head_hits": hits, "constant_choice": most}


def validate_sampling(rows, info):
    families, problems, dags = {}, set(), set()
    for r in rows:
        keys = {r["dag"], r["initial_dag"]}
        if r["problem"] in problems or keys & dags:
            raise ValueError("duplicate normalized problem or proof DAG")
        families.setdefault(r["family"], group(r))
        if families[r["family"]] != group(r):
            raise ValueError("operation family leaked across splits")
        problems.add(r["problem"])
        dags.update(keys)
    for stage, cap in (("hinted", info["limit"]), ("one_rewrite", info["process_limit"])):
        part = [r for r in rows if r["stage"] == stage]
        for keys, limit in (([r["family"] for r in part], info["family_cap"]),
                            ([r["goal"] for r in part], (cap+3)//4),
                            ([r["actions"][0] for r in part], (cap+3)//4)):
            if max(Counter(keys).values(), default=0) > limit:
                raise ValueError("sampling quota violated")


def verify_batches(args, cert, library):
    logs = []
    for label, sequence in (("check", cert.fragments), ("reverse", reversed(cert.fragments))):
        folder = args.out/label
        folder.mkdir()
        batch = folder/"batch.mm"
        with batch.open("wb") as dest:
            dest.write(library.read_bytes())
            dest.write(("${\n"+declarations(cert.types)).encode())
            for key in sequence:
                dest.write(cert.fragments[key].encode())
            dest.write(b"$}\n")
        status = verify_bundle(batch, SOURCE, args.metamath, 300)
        if status["status"] != "passed":
            raise ValueError(f"official Metamath failed in {label}")
        logs.append({"batch": label, "sha256": sha256(batch), "status": status["status"]})
    return logs


def training_examples(records, folder, weights=None):
    counts = {}
    for split in ("train", "validation", "test"):
        n = 0
        with (folder/f"{split}.jsonl").open("x", encoding="utf-8", newline="\n") as output:
            for r in records:
                if r["split"] != split:
                    continue
                weight = weights[r["id"]] if weights is not None and split == "train" else 1
                prior = []
                for a in r["hints"]:
                    row = {"observation": {**r["public"], "proved_intermediates": prior},
                           "target": {"op": "HAVE", "formula": a["formula"]},
                           "metadata": {"id": r["id"], "tier": r["tier"], "family": r["family"],
                                        "proof": a["certificate"], "weight": weight/len(r["hints"])}}
                    output.write(json.dumps(row, separators=(",", ":"))+"\n")
                    prior.append(a["formula"])
                    n += 1
        counts[split] = n
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("sample", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    parser.add_argument("--pilot", type=Path, help="optional independent calibration pool")
    args = parser.parse_args()
    started = perf_counter()
    lib = read(args.library/"library.json")
    library = args.library/"rules.mm"
    if (lib["sha256"] != sha256(library) or lib["source"] != source_digest(SOURCE)
            or lib["verifier"] != sha256(args.metamath) or lib["verification"] != "passed"):
        raise ValueError("source or rule library provenance changed")
    args.out.mkdir(parents=True, exist_ok=False)
    db = parse(SOURCE)
    catalog = schemas(db)
    if lib["rules"] != list(catalog):
        raise ValueError("different rule sets for generation and evaluation")
    info = read(args.sample/"sampling.json")
    rows = [json.loads(s) for s in (args.sample/"selected.jsonl").read_text(encoding="utf-8").splitlines()]
    validate_sampling(rows, info)
    generator = Generator(catalog, info["head_weights"])
    cert = Certificates(db, {f"sv{i}": "var" for i in range(128)})
    cert.rules.update(catalog)
    cert.rules["refl"] = db.logical_assertions["eq-refl"]
    controls = comparison(catalog, cert.submit)
    records, proofs_per_tier = [], defaultdict(Counter)
    counts = Counter()
    for i, row in enumerate(rows, 1):
        seed, index = row["seed"], row["index"]
        target, route = generator.draw(seed, index, exploratory=not info["uniform"])
        ex = recover(target, route, catalog, seed, index)
        if ex.record != row or not row["used_all"]:
            raise ValueError(f"non-reproducible sample {target.name}")
        hints, metrics = replay(ex, catalog, cert.submit)
        raw, replayed = cert.submit(target, route), cert.submit(target, ex.proof)
        tier = row["stage"]
        stats = proofs_per_tier[tier]
        stats["cases"] += 1
        stats["alternative_dag"] += row["initial_dag"] != row["dag"]
        stats["alternative_family"] += profile(route)["family"] != row["family"]
        stats["changed_first_rule"] += hints[0]["rule"] != row["actions"][0]
        stats["hints"] += len(hints)
        stats["single_drop_breaks_goal"] += sum(h["needed_with_others"] for h in hints)
        stats["more_than_one_hint"] += len(hints) > 1
        if tier == "hinted":
            for key in ("same_term_count", "extra64"):
                stats[key] += metrics[key] is not None
        counts[group(row)] += 1
        records.append({"id": target.name, "tier": tier, "family": row["family"], "split": group(row),
                        "public": {"goal": str(route.goal), "premises": [str(h.expr.args[0]) for h in target.hypotheses],
                                   "variable_types": target.variable_types},
                        "hints": hints, "positive_assignment": ex.model, "intervention": metrics,
                        "generated_proof": raw, "replayed_proof": replayed,
                        "generated_trace": proof_trace(route), "replayed_trace": proof_trace(ex.proof)})
        if i % 512 == 0:
            print("reconstructed", i, flush=True)
    if counts != info["splits"]:
        raise ValueError("split mismatch")
    report = {"date": "2026-12-12", "library": lib, "matched_controls": controls,
              "sampling": info, "interventions": dict(proofs_per_tier),
              "shortcut_probe": {s: shortcut_scores([r for r in rows if r["stage"] == s])
                                 for s in ("hinted", "one_rewrite")},
              "distinct_certificates_including_controls": len(cert.fragments)}
    if args.pilot:
        calibration = read(args.pilot/"sampling.json")
        pilot = [json.loads(s) for s in (args.pilot/"pool.jsonl").read_text(encoding="utf-8").splitlines()]
        Random(20261212).shuffle(pilot)
        same = [r for r in pilot if r["stage"] == "hinted" and usable(r)][:info["selected"]["cases"]]
        report["pilot"] = {k: calibration[k] for k in ("per_seed", "attempts", "retained", "stages", "eligible")}
        report["pilot"]["seeds"] = [s["seed"] for s in calibration["seeds"]]
        report["pilot"]["same_size_unbalanced"] = characterize(same)
        report["pilot"]["with_production_caps"] = len(select(pilot, info["limit"], info["family_cap"]))
    report["official_checks"] = verify_batches(args, cert, library)
    with (args.out/"certified.jsonl").open("x", encoding="utf-8") as output:
        for row in records:
            output.write(json.dumps(row, separators=(",", ":"))+"\n")
    report["training_rows"] = training_examples(records, args.out)
    report["artifacts"] = {f: sha256(args.out/f) for f in ("certified.jsonl", "train.jsonl", "validation.jsonl", "test.jsonl")}
    report["audit_elapsed_s"] = round(perf_counter()-started, 2)
    write_json(args.out/"results.json", report)
    print(report["training_rows"], report["interventions"], flush=True)


if __name__ == "__main__":
    main()
