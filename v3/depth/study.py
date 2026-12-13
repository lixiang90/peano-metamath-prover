"""Run the depth, width and missing-term comparisons; hand every successful trace to Metamath."""

import argparse
import json
from dataclasses import replace
from pathlib import Path
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.kernel import N
from pa_prover_v21.library import source_digest
from v3.research.induction import SOURCE, write_json
from .certificates import Certificates, declarations, proof_trace
from .panel import panel
from .search import arithmetic, ordered_proof, public_terms, solve, vocabulary


ARMS = {  # generator, proposal cap, maximum proof depth, maximum matching rule firings
    "surface": ("surface", 0, 128, None), "enumerate64": ("enumerate", 64, 128, None),
    "factor64": ("factor", 64, 128, None), "algebra8": ("algebra", 8, 128, None),
    "focused8": ("focused", 8, 128, None), "pairs8": ("pairs", 8, 128, None),
    "algebra64": ("algebra", 64, 128, None), "focused64": ("focused", 64, 128, None),
    "two_ended64": ("two_ended", 64, 128, None), "pairs64": ("pairs", 64, 128, None),
    "structural64": ("structural", 64, 128, None), "feedback8": ("feedback", 8, 128, None),
    "feedback32": ("feedback", 32, 128, None), "feedback64": ("feedback", 64, 128, None),
    "depth4": ("algebra", 512, 4, None), "depth8": ("algebra", 512, 8, None),
    "depth16": ("algebra", 512, 16, None), "depth32": ("algebra", 512, 32, None),
    "depth64": ("algebra", 512, 64, None), "width32": ("algebra", 512, 128, 32),
    "closure": ("algebra", 512, 128, None),
}
BOUNDED = ("enumerate64", "factor64", "algebra64", "focused64", "two_ended64", "pairs64", "structural64", "feedback64")


def extend(public, terms, target):
    return public | {s for t in terms for s in arithmetic(t, target.variable_types)}


def threshold(target, proposals, public):
    lo, hi = 0, len(proposals)
    if solve(target, extend(public, proposals, target))[0] is None:
        return None
    while lo < hi:
        mid = (lo + hi)//2
        if solve(target, extend(public, proposals[:mid], target))[0] is None:
            lo = mid + 1
        else:
            hi = mid
    return lo


def teaching_case(target, root, public, submit):
    """Proposals expose terms only. Prove each proposed fact using just the public premises."""
    terms = set(public)
    proposed, labels = [], []
    for p in ordered_proof(root):
        additions = set(arithmetic(p.goal, target.variable_types)) - terms
        if not additions:
            continue
        if p.goal == target.conclusion.args[0] or p.rule == "hyp":
            raise ValueError("cannot train from a restated target or a given premise")
        terms |= additions
        subtarget = replace(target, conclusion=N("|-", p.goal))
        checked, _ = solve(subtarget, terms)
        if checked is None:
            raise ValueError("proposed intermediate is not provable in its prefix")
        labels.append({"op": "HAVE", "formula": str(p.goal), "proof": submit(subtarget, checked)})
        proposed.append(p.goal)
    answer, _ = solve(target, terms)
    if answer is None:
        raise ValueError("intervention did not rescue the original target")
    # Deletion-minimal as a set of term proposals; no proposed formula becomes a hypothesis.
    necessary = list(proposed)
    for p in proposed:
        other = [q for q in necessary if q != p]
        if solve(target, extend(public, other, target))[0] is not None:
            necessary = other
    for p in necessary:
        others = [q for q in necessary if q != p]
        if solve(target, extend(public, others, target))[0] is not None:
            raise ValueError("retained a redundant proposal")
    minimal, _ = solve(target, extend(public, necessary, target))
    if minimal is None:
        raise ValueError("minimal intervention failed")
    return {"id": target.name, "premises": [str(h.expr.args[0]) for h in target.hypotheses],
            "goal": str(target.conclusion.args[0]), "actions": labels,
            "deletion_minimal": list(map(str, necessary)), "minimal_original_proof": submit(target, minimal),
            "original_proof": submit(target, answer)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    args = parser.parse_args()
    source, binary = source_digest(SOURCE), sha256(args.metamath)
    lib = json.loads((args.library / "library.json").read_text(encoding="utf-8"))
    rules = args.library / "rules.mm"
    if (lib["source"], lib["verifier"], lib["sha256"], lib["verification"]) != (source, binary, sha256(rules), "passed"):
        raise ValueError("unverified or changed rule library")
    args.out.mkdir(parents=True, exist_ok=False)
    cases = panel()
    types = {v: t for case in cases for v, t in case.target.variable_types.items()}
    cert = Certificates(parse(SOURCE), types)
    contracts, records, training = {}, {}, []
    def submit(target, proof):
        key = cert.submit(target, proof)
        contracts[key] = {"case": target.name, "goal": str(target.conclusion.args[0])}
        return key
    write_json(args.out / "manifest.json", {"source": source, "verifier": binary, "library": lib["sha256"],
               "arms": ARMS, "cases": [c.record() for c in cases]})
    for case in cases:
        target = case.target
        public = set(public_terms(target))
        root, rows = None, {}
        for arm, (policy, cap, depth, firings) in ARMS.items():
            start = perf_counter()
            work = {}
            terms, proposals = vocabulary(target, policy, cap, work)
            proof, row = solve(target, terms, depth, firings)
            row["search_ms"] = round((perf_counter()-start)*1000, 3)
            row["proposals"] = len(proposals)
            row.update(work)
            if proof is not None:
                row["proof"] = submit(target, proof)
            rows[arm] = row
            if arm == "closure":
                if len(proposals) == cap:
                    raise ValueError("teacher term grammar did not reach a fixed point")
                root = proof
        if root is None:
            raise ValueError(f"no reference proof for {target.name}")
        _, ranked = vocabulary(target, "pairs", 512)
        floor = threshold(target, ranked, public)
        _, feedback = vocabulary(target, "feedback", 512)
        records[target.name] = {"arms": rows, "min_pairs_proposals": floor,
                                "min_feedback_proposals": threshold(target, feedback, public),
                                "reference_trace": proof_trace(root)}
        if all("proof" not in rows[k] for k in BOUNDED):
            training.append(teaching_case(target, root, public, submit))
    proof_dir = args.out / "proofs"
    proof_dir.mkdir()
    for key, fragment in cert.fragments.items():
        (proof_dir / f"{key}.mm").write_text(fragment, encoding="utf-8")
        contracts[key]["sha256"] = sha256(proof_dir / f"{key}.mm")
    write_json(args.out / "contracts.json", contracts)
    batch = args.out / "batch.mm"
    export_start = perf_counter()
    with batch.open("wb") as dest:
        dest.write(rules.read_bytes())
        dest.write(("${\n" + declarations(types)).encode())
        for fragment in cert.fragments.values():
            dest.write(fragment.encode())
        dest.write(b"$}\n")
    export_seconds = perf_counter() - export_start
    verify_start = perf_counter()
    verification = verify_bundle(batch, SOURCE, args.metamath, 180)
    if verification["status"] != "passed":
        raise ValueError(f"batch verification: {verification['status']}")
    verify_seconds = perf_counter() - verify_start
    write_json(args.out / "results.json", {"source": source, "library": lib["sha256"], "verifier": binary,
               "cases": records, "distinct_fragments": len(contracts), "batch_sha256": sha256(batch),
               "batch_export_seconds": round(export_seconds, 3), "batch_check_seconds": round(verify_seconds, 3),
               "verification": verification["status"]})
    with (args.out / "pilot.jsonl").open("w", encoding="utf-8") as stream:
        for row in training:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    print(len(cases), "problems,", len(contracts), "distinct fragments,", len(training), "rescued cases", flush=True)


if __name__ == "__main__":
    main()
