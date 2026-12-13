"""Materialize scoped observations and single-action labels from the audited development pilot."""

import argparse
import json
from pathlib import Path

from pa_prover_v21.kernel import N, eq
from .certificates import proof_key
from .panel import generate, mul, panel
from .quotients import expose
from .search import ordered_proof
from .wall import generating_proof, hints_for


def examples(results, pilot):
    targets = {c.target.name: c.target for c in panel()}
    for case in pilot:
        earlier = []
        for action in case["actions"]:
            yield {"observation": {"premises": case["premises"], "goal": case["goal"],
                                   "variable_types": targets[case["id"]].variable_types,
                                   "proved_intermediates": list(earlier)},
                   "target": {"op": "HAVE", "formula": action["formula"]},
                   "metadata": {"id": case["id"], "lineage": case["lineage"], "skeleton": case["skeleton"],
                                "category": "proposal_budget_rescue", "proof": action["proof"]}}
            earlier.append(action["formula"])
    for name, row in results["witness_experiment"]["cases"].items():
        p = row["derived"]
        if p["status"] != "proved":
            continue
        divisor, value = targets[name].conclusion.args[0].args
        binder = N("depth_witness")
        goal = N("exists", binder, eq(value, mul(divisor, binder)))
        _, types = expose(targets[name])
        yield {"observation": {"premises": p["premises"], "goal": str(goal), "proved_intermediates": [],
                               "variable_types": {**types, binder.op: "var"}},
               "target": {"op": "WITNESS", "term": p["witness"]},
               "metadata": {"id": name, "lineage": "relay", "skeleton": results["cases"][name]["skeleton"],
                            "category": "proof_derived_witness", "proof": p["sha256"]}}


def wall_sequences(report):
    for name, record in report["cases"].items():
        budgets = []
        for budget in (1, 4):
            trials = [r for r in record["attempts"] if r["budget"] == budget]
            if len(trials) != 6 or {(r["repeat"], r["arm"]) for r in trials} != {
                    (i, arm) for i in (0, 1) for arm in ("exhaustive", "feedback", "guided")}:
                raise ValueError("incomplete wall-time trial")
            if all(r["status"] == ("found" if r["arm"] == "guided" else "wall_timeout") for r in trials):
                budgets.append(budget)
        if not budgets:
            continue
        recipe = []
        t = generate("composed", record["stages"], "mixed", report["seed"], recipe=recipe).target
        proof = generating_proof(t, recipe)
        hints = hints_for(t, proof)
        if t.name != name or proof_key(t, proof) != record["reference"] or len(hints) != record["hint_count"]:
            raise ValueError("reference route or public problem changed")
        yield {"observation": {"premises": [str(h.expr.args[0]) for h in t.hypotheses],
                               "goal": str(t.conclusion.args[0]), "variable_types": t.variable_types},
               "targets": [{"op": "HAVE", "formula": f} for f in hints],
               "metadata": {"id": name, "lineage": "composed", "category": "equal_search_time_oracle",
                            "search_budgets_s": budgets, "root_proof": record["reference"],
                            "used_premises": sum(p.rule == "hyp" for p in ordered_proof(proof))}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="new JSONL file")
    parser.add_argument("--wall-sequences", action="store_true", help="export long time-budget examples once per problem")
    args = parser.parse_args()
    here = Path(__file__).parent
    if args.wall_sequences:
        rows = wall_sequences(json.loads((here/"wall-results.json").read_text(encoding="utf-8")))
    else:
        result = json.loads((here/"results.json").read_text(encoding="utf-8"))
        pilot = [json.loads(s) for s in (here/"pilot.jsonl").read_text(encoding="utf-8").splitlines()]
        rows = examples(result, pilot)
    with args.out.open("x", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, separators=(",", ":"))+"\n")


if __name__ == "__main__":
    main()
