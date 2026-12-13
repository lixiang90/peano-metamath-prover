"""Audit all experiment cells, replay distinct credited fragments, and build the shareable report."""

import argparse
import hashlib
import json
from collections import Counter
from itertools import product
from pathlib import Path

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.library import source_digest
from v3.research.induction import SOURCE, write_json
from .panel import frozen_panel, panel
from .polynomials import identity
from .witness import cases as witness_cases


# These are the paired comparisons actually run. Four original engine errors also have a guarded rerun.
RUNS = {
    "stock-final": ("diagnostic", ("4s", "16s")),
    "diagnostic": ("diagnostic", ("plain", "mirrors", "assoc")),
    "guarded": ("diagnostic", ("16s",)),
    "comm-ablations": ("diagnostic", ("zero_only", "successor_only", "both_additive")),
    "distribution-cut": ("diagnostic", ("assoc", "with_distribution")),
    "frozen-stock": ("frozen", ("4s",)), "frozen-mirrors": ("frozen", ("mirrors",)),
    "frozen-repeat": ("frozen", ("mirrors",)), "witness": ("witness", ("0", "1", "2", "3")),
}


def contract(data, target):
    if b"\r\n" in data:
        data = data.replace(b"\r\n", b"\n")
    goal = f"\nv21_result $p {target.conclusion} $= ".encode()
    if data.count(b"\nv21_result $p ") != 1 or goal not in data or b" $a " in data or b"$[" in data:
        raise ValueError(f"fragment has the wrong public goal or new axioms/includes: {target.name}")
    # Builder.export puts public $d's in the outer block and public $e's beside v21_result.
    outer = data.split(b"${\n", 2)[1]
    if b" $e " in outer:
        raise ValueError("unexpected outer hypothesis")
    pairs = set()
    for line in outer.splitlines():
        if line.startswith(b"$d "):
            _, a, b, _ = line.decode().split()
            if a in target.variable_types and b in target.variable_types:
                pairs.add(tuple(sorted((a, b))))
    if pairs != {tuple(sorted(p)) for p in target.d_constraints}:
        raise ValueError("public distinct-variable constraints changed")
    last = data.rsplit(b"${\n", 1)[1]
    actual = [line.split(b" $e ", 1)[1].removesuffix(b" $.").decode()
              for line in last.splitlines() if b" $e " in line]
    if actual != [str(h.expr) for h in target.hypotheses]:
        raise ValueError("public hypotheses changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path, help="new directory for independently verified bundles")
    parser.add_argument("--metamath", type=Path, required=True)
    parser.add_argument("--frozen-cases", type=Path, required=True)
    args = parser.parse_args()
    db = parse(SOURCE)
    diagnostic = panel()
    frozen = frozen_panel(args.frozen_cases, db)
    witnesses = list(witness_cases())
    populations = {"diagnostic": [c.record() for c in diagnostic], "frozen": [c.record() for c in frozen],
                   "witness": [{"id": t.name, "goal": str(t.conclusion.args[0])} for t in witnesses]}
    targets = {"diagnostic": {c.name: c.theorem() for c in diagnostic},
               "frozen": {c.name: c.theorem() for c in frozen}, "witness": {t.name: t for t in witnesses}}
    poly = {group: sum(not t.hypotheses and identity(t.conclusion.args[0], db, t.variable_types)
                       for t in targets[group].values()) for group in ("frozen", "diagnostic")}
    source, binary = source_digest(SOURCE), sha256(args.metamath)
    report = {"date": "2026-12-12", "stock_commit": "a91e8b9c026cd1e34d0dda5e857652624a645e53",
              "formal_source_sha256": source, "verifier_sha256": binary,
              "frozen_input_sha256": sha256(args.frozen_cases), "populations": populations,
              "polynomial_identities": poly, "runs": {}}
    checked, successes = set(), 0
    args.out.mkdir(parents=True, exist_ok=False)
    for run, (group, methods) in RUNS.items():
        root = args.root / run
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        if source != manifest["source"] or binary != manifest["verifier_sha256"]:
            raise ValueError("formal source or original verifier changed")
        ids = {r["id"] for r in manifest["cases"]}
        subset = {"guarded": {"mul_context_succ", "permute_three", "distribute", "mul_assoc"},
                  "comm-ablations": {"add_comm"}, "distribution-cut": {"mul_assoc"}}
        if ids != subset.get(run, set(targets[group])):
            raise ValueError(f"population changed in {run}")
        if any(str(targets[group][r["id"]].conclusion.args[0]) != r["goal"] for r in manifest["cases"]):
            raise ValueError("manifest target mismatch")
        rows = [json.loads(s) for s in (root / "observations.jsonl").read_text(encoding="utf-8").splitlines()]
        cells, counts = {}, {m: Counter() for m in methods}
        for row in rows:
            name = row["id"]
            if "method" in row:
                arm = row["method"]
            elif "depth" in row:
                arm = str(row["depth"])
            else:
                arm = f"{row['budget']:g}s"
            if (name, arm) in cells:
                raise ValueError("duplicate experimental cell")
            counts[arm][row["status"]] += 1
            cells[name, arm] = {k: row[k] for k in (
                "status", "elapsed", "used", "tried", "witness", "v21", "error", "proof_nodes", "fragment_sha256"
            ) if k in row}
            if not row["certified"]:
                continue
            if row["status"] != "proved" or row["verification"] != "passed":
                raise ValueError("credited without original verification")
            fragment = root / name / arm / "fragment.mm"
            data = fragment.read_bytes()
            key = hashlib.sha256(data).hexdigest()
            if key != row["fragment_sha256"]:
                raise ValueError("archived fragment changed")
            contract(data, targets[group][name])
            if key not in checked:
                copy = args.out / key / "fragment.mm"
                copy.parent.mkdir()
                copy.write_bytes(data)
                if verify_bundle(copy, SOURCE, args.metamath, 60)["status"] != "passed":
                    raise ValueError(f"independent replay failed for {run}/{name}/{arm}")
                checked.add(key)
            successes += 1
        if set(cells) != set(product(ids, methods)):
            raise ValueError("missing or unexpected experimental cells")
        report["runs"][run] = {"counts": counts, "cases": {
            r["id"]: {m: cells[r["id"], m] for m in methods} for r in manifest["cases"]}}
        print(run, sum(c.get("proved", 0) for c in counts.values()), "credited", len(checked), "distinct so far", flush=True)
    report["independent_replay"] = {"credited_attempts": successes, "distinct_passed": len(checked)}
    write_json(args.out / "results.json", report)


if __name__ == "__main__":
    main()
