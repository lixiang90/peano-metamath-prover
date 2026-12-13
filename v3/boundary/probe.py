"""Compare fixed proof-producing tactics and run leave-one-lemma-out interventions."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.library import source_digest
from pa_prover_v21.solver import BudgetExpired
from pa_prover_v21.strategy import Session
from v3.research.induction import SOURCE, write_json
from .equations import Equations, MIRRORS
from .panel import frozen_panel, panel


METHODS = {"plain": (), "mirrors": MIRRORS, "assoc": (*MIRRORS, "add_assoc"),
           "with_distribution": (*MIRRORS, "add_assoc", "distribute"),
           "zero_only": ("zero_add",), "successor_only": ("succ_add",),
           "both_additive": ("zero_add", "succ_add")}


def attempt(db, case, names, budget, directory, verifier):
    target = case.theorem()
    start = perf_counter()
    end = start + budget
    engine = Equations(Session(db, target).b, end)
    row = {"certified": False, "used": []}
    try:
        proof = engine.prove(case.goal, names)
    except BudgetExpired:
        proof = None
        row["status"] = "proof_timeout"
    row["build_seconds"] = round(perf_counter() - start, 4)
    row["induction_trials"] = engine.induction_trials
    row["attempted_laws"] = {name: p is not None for name, (_, p) in engine.proved.items()}
    if proof is None:
        row.setdefault("status", "open")
    else:
        row["used"] = engine.used_laws(proof)
        directory.mkdir(parents=True)
        fragment = directory / "fragment.mm"
        before = perf_counter()
        row["proof_nodes"] = engine.b.export(proof, target, fragment)
        row["export_seconds"] = round(perf_counter() - before, 4)
        remaining = end - perf_counter()
        if remaining > 0:
            check = verify_bundle(fragment, SOURCE, verifier, remaining)
            row["verification"] = check["status"]
            row["verify_seconds"] = round(check["seconds"], 4)
            row["certified"] = check["status"] == "passed" and perf_counter() <= end
            row["status"] = "proved" if row["certified"] else (
                "verification_error" if check["status"] in {"failed", "error"} else "verification_timeout")
        else:
            row["status"] = "export_timeout"
        # Fingerprinting the already submitted file is outside the clock in both programs.
        elapsed = perf_counter() - start
        row["fragment_sha256"] = sha256(fragment)
        row["elapsed"] = round(elapsed, 4)
    row.setdefault("elapsed", round(perf_counter() - start, 4))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=16.)
    parser.add_argument("--methods", nargs="+", choices=METHODS, default=["plain", "mirrors", "assoc"])
    parser.add_argument("--cases", nargs="+", help="run just these diagnostic case IDs")
    parser.add_argument("--frozen-cases", type=Path, help="use every test case in a v2.1 cases.jsonl")
    args = parser.parse_args()
    if args.seconds <= 0 or not args.metamath.is_file():
        parser.error("expected a positive budget and a verifier executable")
    db = parse(SOURCE)
    cases = frozen_panel(args.frozen_cases, db) if args.frozen_cases else panel()
    if args.cases and not set(args.cases) <= {c.name for c in cases}:
        parser.error("unknown case ID")
    cases = [c for c in cases if not args.cases or c.name in args.cases]
    args.out.mkdir(parents=True, exist_ok=False)
    write_json(args.out / "manifest.json", {"cases": [c.record() for c in cases],
               "source": source_digest(SOURCE), "verifier_sha256": sha256(args.metamath),
               "cases_file_sha256": sha256(args.frozen_cases) if args.frozen_cases else None,
               "seconds": args.seconds, "methods": {m: METHODS[m] for m in args.methods},
               "library": [], "vampire": None})
    with (args.out / "observations.jsonl").open("w", encoding="utf-8") as stream:
        for i, case in enumerate(cases):
            shift = i % len(args.methods)
            for method in args.methods[shift:] + args.methods[:shift]:
                row = attempt(db, case, METHODS[method], args.seconds,
                              args.out / case.name / method, args.metamath)
                row.update(id=case.name, method=method)
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                print(case.name, method, row["status"], row["elapsed"], row["used"], flush=True)


if __name__ == "__main__":
    main()
