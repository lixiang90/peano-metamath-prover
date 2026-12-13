"""Audit all members of the frozen library, holding the other 31 fixed."""

import argparse
from pathlib import Path
from statistics import mean

from v3.generic.study import save
from v3.generic.transfer import read
from .assets import Materials, checksum, write
from .certify import Certificates
from .credit import CAP, SIZE, WORK, utility
from .report import work
from .search import Index, solve


def marginal(full, reduced):
    if set(full) != set(reduced) or not full:
        raise ValueError("missing paired observations")
    return {
        "gains": [k for k in full if full[k]["won"] and not reduced[k]["won"]],
        "losses": [k for k in full if not full[k]["won"] and reduced[k]["won"]],
        "work_saved_per_query": round(mean(work(reduced[k])-work(full[k]) for k in full), 2),
        "expanded_saved_per_query": round(mean(reduced[k]["expanded"]-full[k]["expanded"] for k in full), 3),
        "utility_delta": round(sum(utility(full[k])-utility(reduced[k]) for k in full), 6),
    }


def audit(probe, dest, verifier):
    data = Materials()
    cert = Certificates(data)
    fit = read(probe/"fit.json")
    selected = fit["selected"]
    if (fit["source_hash"] != data.source_hash or fit["questions"] != list(data.probes)
            or fit["verification"]["status"] != "passed" or not set(selected) <= set(data.old)
            or len(set(selected)) != SIZE or fit["verification"]["sha256"] != checksum(probe/"proofs.mm")):
        raise ValueError("expected a frozen, verified library")
    logs = []

    def run(active, removed):
        ix = Index(data.db, [data.rules[n] for n in active])
        rows = {}
        for k, target in data.probes.items():
            r, path = solve(ix, target, CAP, work_limit=WORK)
            r.pop("considered")
            r.update(id=k, removed=removed, proof=cert.submit(target, path, active))
            logs.append(r)
            rows[k] = r
        return rows

    base = run([], "all")
    full = run(selected, None)
    values = {}
    for name in selected:
        other = run([n for n in selected if n != name], name)
        rule = data.rules[name]
        values[name] = {
            "conclusion": str(rule.conclusion), "premises": [str(h.expr) for h in rule.hypotheses],
            "types": rule.variable_types, "distinct": sorted(rule.d_constraints),
            "uses": sum(name in r["used"] for r in full.values()), **marginal(full, other)}
        print(name, values[name]["utility_delta"], flush=True)
    validation = cert.verify(dest, verifier)
    write(dest/"observations.jsonl", logs)
    total = sum(max(0, v["utility_delta"]) for v in values.values())
    for item in values.values():
        # A uniform component protects rare and interchangeable proof paths.
        p = max(0, item["utility_delta"])/total if total else 1/len(values)
        item["sampling_probability"] = round(.8*p+.2/len(values), 9)
    save(dest/"values.json", {"probe_hash": checksum(probe/"fit.json"), "verification": validation,
                              "questions": list(data.probes), "budget": CAP, "work": WORK,
                              "base_wins": sum(r["won"] for r in base.values()),
                              "library_wins": sum(r["won"] for r in full.values()),
                              "library_effect": marginal(full, base), "lemmas": values})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    audit(args.probe, args.out, args.metamath)
