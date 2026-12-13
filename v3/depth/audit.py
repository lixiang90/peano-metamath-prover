"""Independently verify the public contracts, rerun counterfactuals, and publish compact observations."""

import argparse
import hashlib
import json
from collections import Counter
from dataclasses import replace
from pathlib import Path

from pa_prover_v21.atp import sha256, verify_bundle
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.library import source_digest
from v3.boundary.recheck import contract
from v3.research.induction import SOURCE, write_json
from .certificates import declarations
from .divisibility import rule_target, theorem
from .panel import mul, panel
from .quotients import expose
from .search import public_terms, solve
from .study import ARMS, BOUNDED, extend


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def expression(text, types):
    tokens = iter(text.split())
    arities = {"divides": 2, "=": 2, "implies": 2, "+": 2, "*": 2, "S": 1, "0": 0}
    def node():
        op = next(tokens)
        n = 0 if op in types else arities[op]
        return N(op, *(node() for _ in range(n)))
    value = node()
    if next(tokens, None) is not None:
        raise ValueError("extra tokens after formula")
    return value


def skeleton(trace, types):
    names, canonical = {}, []
    for step in trace:
        words = []
        for s in step["goal"].split():
            if s in types:
                s = names.setdefault(s, f"v{len(names)}")
            words.append(s)
        canonical.append([step["rule"], words, step["parents"]])
    return hashlib.sha256(json.dumps(canonical).encode()).hexdigest()


def replay_fragment(path, target, expected, out, verifier):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("fragment hash changed")
    contract(data, target)
    out.mkdir(parents=True)
    copy = out / "fragment.mm"
    copy.write_bytes(data)
    if verify_bundle(copy, SOURCE, verifier, 120)["status"] != "passed":
        raise ValueError(f"independent replay failed for {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("library", type=Path)
    parser.add_argument("study", type=Path)
    parser.add_argument("legacy", type=Path)
    parser.add_argument("witness", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    cases = {c.target.name: c for c in panel()}
    types = {v: t for case in cases.values() for v, t in case.target.variable_types.items()}
    lib, run, manifest = read(args.library/"library.json"), read(args.study/"results.json"), read(args.study/"manifest.json")
    legacy, witnesses = read(args.legacy/"results.json"), read(args.witness/"results.json")
    source, binary = source_digest(SOURCE), sha256(args.metamath)
    if any(m["source"] != source or m["verifier"] != binary for m in (lib, run, manifest, legacy)):
        raise ValueError("formal source or verifier changed")
    if (witnesses["verifier"] != binary or lib["sha256"] != run["library"] or
            run["batch_sha256"] != sha256(args.study / "batch.mm") or lib["verification"] != "passed" or
            run["verification"] != "passed" or manifest["cases"] != [c.record() for c in cases.values()]):
        raise ValueError("study manifest changed")
    digest = hashlib.sha256()
    for r in lib["rules"]:
        name = r["name"]
        t = rule_target(name)
        path = args.library / name / "fragment.mm"
        if sha256(path) != r["sha256"]:
            raise ValueError("rule certificate changed")
        data = path.read_bytes().replace(b"\r\n", b"\n")
        contract(data, t)
        digest.update(data.replace(b"v21_result", t.name.encode()).replace(b"v21_", f"dp_{name}_".encode())
                      .replace(b"zzv", f"dv_{name}_".encode()))
    rules = args.library/"rules.mm"
    if digest.hexdigest() != lib["sha256"] or sha256(rules) != lib["sha256"]:
        raise ValueError("rule library does not match its original contracts")
    contracts = read(args.study/"contracts.json")
    batch = args.out/"reverse.mm"
    with batch.open("wb") as stream:
        stream.write(rules.read_bytes())
        stream.write(("${\n" + declarations(types)).encode())
        for key, rec in reversed(list(contracts.items())):
            path = args.study/"proofs"/f"{key}.mm"
            if sha256(path) != rec["sha256"]:
                raise ValueError("changed target proof")
            t = cases[rec["case"]].target
            lines = path.read_text(encoding="utf-8").splitlines()
            label = f"depth_{t.name}_{key}"
            expected = [f"{label}_h{i} $e {h.expr} $." for i, h in enumerate(t.hypotheses)]
            # Only the public $e's and a single $p are allowed inside this block.
            prefix = f"{label} $p |- {rec['goal']} $= "
            if (lines[0] != "${" or lines[-1] != "$}" or lines[1:-2] != expected
                    or not lines[-2].startswith(prefix) or not lines[-2].endswith(" $.")
                    or "$" in lines[-2][len(prefix):-3]):
                raise ValueError("public proof block differs from the declared contract")
            stream.write(path.read_bytes())
        stream.write(b"$}\n")
    if verify_bundle(batch, SOURCE, args.metamath, 180)["status"] != "passed":
        raise ValueError("independent full-batch verification failed")
    if set(cases) != set(run["cases"]) or set(cases) != set(legacy["cases"]):
        raise ValueError("missing experimental cases")
    summary, totals, legacy_count = {}, Counter(), 0
    used = set()
    for name, case in cases.items():
        target = case.target
        result = run["cases"][name]
        rows = result["arms"]
        if set(rows) != set(ARMS):
            raise ValueError("incomplete experimental arms")
        for arm, row in rows.items():
            if "proof" not in row:
                continue
            k = row["proof"]
            if contracts[k]["case"] != name or contracts[k]["goal"] != str(target.conclusion.args[0]):
                raise ValueError("credited a different problem")
            used.add(k)
            totals[arm] += 1
        old = legacy["cases"][name]
        if old.get("certified"):
            replay_fragment(args.legacy/name/"fragment.mm", target, old["sha256"], args.out/"legacy"/name, args.metamath)
            legacy_count += 1
        ref = rows["closure"]
        summary[name] = {"family": case.family, "level": case.level, "variant": case.variant, "seed": case.seed,
                         "goal": str(target.conclusion.args[0]), "premises": len(target.hypotheses),
                         "proof_depth": ref["depth"], "rule_uses": ref["uses"], "witness_depth": ref.get("witness_depth"),
                         "min_pairs_proposals": result["min_pairs_proposals"],
                         "min_feedback_proposals": result["min_feedback_proposals"],
                         "surface_firings": rows["surface"]["firings"], "feedback64_firings": rows["feedback64"]["firings"],
                         "feedback64_rescan_firings": rows["feedback64"].get("feedback_firings", 0),
                         "arms_certified": [k for k, v in rows.items() if "proof" in v],
                         "legacy": old["status"], "proof_sha256": contracts[ref["proof"]]["sha256"],
                         "skeleton": skeleton(result["reference_trace"], target.variable_types)}
    original_fragments = len(used)
    pilot = [json.loads(s) for s in (args.study/"pilot.jsonl").read_text(encoding="utf-8").splitlines()]
    expected_hard = {n for n, r in summary.items() if not set(r["arms_certified"]).intersection(BOUNDED)}
    if len(pilot) != len(expected_hard) or {r["id"] for r in pilot} != expected_hard:
        raise ValueError("incorrect selection for the training pilot")
    for row in pilot:
        t = cases[row["id"]].target
        public = set(public_terms(t))
        terms = set(public)
        if row["premises"] != [str(h.expr.args[0]) for h in t.hypotheses] or row["goal"] != str(t.conclusion.args[0]):
            raise ValueError("changed training state")
        for action in row["actions"]:
            g = expression(action["formula"], t.variable_types)
            k = action["proof"]
            terms = extend(terms, [g], t)
            if (action["op"] != "HAVE" or g == t.conclusion.args[0] or contracts[k]["goal"] != str(g)
                    or contracts[k]["case"] != t.name or solve(replace(t, conclusion=N("|-", g)), terms)[0] is None):
                raise ValueError("invalid scoped HAVE label")
            used.add(k)
        needed = [expression(s, t.variable_types) for s in row["deletion_minimal"]]
        if len(row["actions"]) > 64 or solve(t, terms)[0] is None or solve(t, extend(public, needed, t))[0] is None:
            raise ValueError("hint-only intervention did not meet the 64-proposal budget")
        if any(solve(t, extend(public, [x for x in needed if x != p], t))[0] is not None for p in needed):
            raise ValueError("reported deletion-minimal set contains a redundant term")
        for k in (row["original_proof"], row["minimal_original_proof"]):
            if contracts[k]["case"] != t.name or contracts[k]["goal"] != row["goal"]:
                raise ValueError("intervention certificate target mismatch")
            used.add(k)
        row["lineage"] = cases[t.name].family
        row["skeleton"] = summary[t.name]["skeleton"]
    if used != set(contracts):
        raise ValueError("unaccounted public certificate")
    cold_count = 0
    wanted = {n for n, c in cases.items() if c.family == "relay" and c.variant == "plain"}
    if set(witnesses["cases"]) != wanted:
        raise ValueError("incomplete witness panel")
    for name, result in witnesses["cases"].items():
        t = cases[name].target
        facts, vt = expose(t)
        goal = t.conclusion.args[0]
        divisor, value = goal.args
        attempts = [("derived", result["derived"])]
        attempts += [(f"blind_{m['rank']}", m) for m in result["blind"]["matches"] if not m.get("same_proof")]
        for folder, outcome in attempts:
            if outcome["status"] != "proved":
                continue
            w = expression(outcome["witness"], vt)
            equality = eq(value, mul(divisor, w))
            joint = theorem("depth_witness", facts, N("and", equality, goal), vt)
            replay_fragment(args.witness/name/folder/"fragment.mm", joint, outcome["sha256"],
                            args.out/"witness"/name/folder, args.metamath)
            cold_count += 1
    report = {"date": "2026-12-12", "source_sha256": source, "verifier_sha256": binary,
              "library": lib, "arms": ARMS, "cases": summary, "certified_by_arm": dict(totals),
              "batch_export_s": run["batch_export_seconds"], "batch_verification_s": run["batch_check_seconds"],
              "witness_experiment": witnesses, "pilot": [{
                  "id": p["id"], "actions": len(p["actions"]), "deletion_minimal": len(p["deletion_minimal"])
              } for p in pilot], "independent_verification": {"warm_distinct": len(contracts),
              "warm_original_distinct": original_fragments, "legacy": legacy_count, "witness": cold_count}}
    write_json(args.out/"results.json", report)
    with (args.out/"pilot.jsonl").open("w", encoding="utf-8") as f:
        for p in pilot:
            f.write(json.dumps(p, separators=(",", ":"))+"\n")
    print(report["independent_verification"], len(pilot), "pilot problems", flush=True)


if __name__ == "__main__":
    main()
