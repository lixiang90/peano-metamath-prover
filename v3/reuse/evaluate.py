"""Locked fresh evaluation; all policies use the same best-first and work limits."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter_ns

from v3.generic.study import save
from v3.generic.transfer import read
from .assets import Materials, checksum, write
from .certify import Certificates
from .credit import CAP, choose, SIZE, WORK
from .generate import MODES, SEEDS
from .search import Index, solve


BUDGET = CAP


def policies(data, probe, generated, *, banks=None):
    fit = read(probe/"fit.json")
    if (fit["verification"]["status"] != "passed" or fit["source_hash"] != data.source_hash
            or fit["verification"]["sha256"] != checksum(probe/"proofs.mm")
            or fit["questions"] != list(data.probes)):
        raise ValueError("calibration provenance mismatch")
    arms = {"base": [], "uniform": sorted(Random(5069).sample(data.old, SIZE)),
            "short": sorted(sorted(data.old, key=lambda n: (data.profiles[n]["tokens"], n))[:SIZE]),
            "one_step": sorted(data.one_step(SIZE)), "feedback": fit["selected"], "all": data.old}
    prior = set(data.original_keys) | set(data.probes)
    new = {}
    for mode in MODES:
        fresh = []
        profiles = []
        for seed in SEEDS:
            folder = generated/mode/str(seed)
            record = read(folder/"run.json")
            if (record["probe_hash"] != checksum(probe/"fit.json")
                    or record["seed"] != seed or record["mode"] != mode):
                raise ValueError("feedback changed")
            names = data.load(folder, mode+str(seed), fresh)
            fresh.extend(n for n in names if data.profiles[n]["problem"] not in prior)
            profiles.append(record)
        fresh.sort()
        if banks is not None:
            banks[mode] = fresh
        # Neither generator can reuse a previously scored lemma verbatim.
        arms[mode+"_random"] = sorted(Random(5069).sample(fresh, SIZE))
        arms[mode+"_ranked"] = choose(fresh, data.profiles, fit["weights"], [], SIZE)
        new[mode] = {"eligible": len(fresh), "attempts": sum(r["attempts"] for r in profiles),
                     "cuts": sum(r["cuts"] for r in profiles),
                     "shapes": len({data.profiles[n]["shape"] for n in fresh}),
                     "roots": dict(Counter(data.profiles[n]["root"] for n in fresh))}
    for label, active in arms.items():
        if label not in {"base", "all"} and len(set(active)) != SIZE:
            raise ValueError("unbalanced library budget")
    return arms, new


def evaluate(data, probe, generated, dest, verifier, repeats, *, refresh=None):
    banks = {}
    arms, new = policies(data, probe, generated, banks=banks)
    # New seeds and a single exclusion set across all arms, including unused donors.
    targets, seeds = data.fresh()
    measured = {}
    if refresh is not None:
        # Re-score both banks with the same algorithm. The old test set is
        # excluded in full and supplies no examples to this calibration.
        previous = set(targets)
        targets, seeds = data.fresh(folder="confirmation", seeds_in=(2237, 2381), exclude=previous)
        if previous.intersection(targets):
            raise ValueError("confirmation reused a primary test case")
        arms = {key: group for key, group in arms.items()
                if key in ("base", "feedback", "one_step") or key.endswith("_ranked")}
        for mode in MODES:
            path = refresh/mode
            fit = read(path/"fit.json")
            selected = fit["selected"]
            if (fit["verification"]["status"] != "passed" or fit["source_hash"] != data.source_hash
                    or fit["verification"]["sha256"] != checksum(path/"proofs.mm")
                    or fit["questions"] != list(data.probes) or sorted(fit["order"]) != banks[mode]
                    or fit["work"] != WORK or fit["cap"] != BUDGET
                    or len(set(selected)) != SIZE or not set(selected) <= set(banks[mode])):
                raise ValueError("refreshed library provenance mismatch")
            arms[mode+"_refit"] = selected
            measured[mode] = {"fit_hash": checksum(path/"fit.json"), "counts": fit["counts"],
                              "verification": fit["verification"]}
    if set(targets) & (set(data.probes) | {p["problem"] for p in data.profiles.values()}):
        raise ValueError("overlapping tasks")
    manifest = {"budget": BUDGET, "work": WORK, "capacity": SIZE, "repeats": repeats, "seeds": seeds,
                "probe_hash": checksum(probe/"fit.json"), "arms": arms, "new": new}
    if measured:
        manifest["refresh"] = measured
    save(dest/"manifest.json", manifest)
    indices, startup = {}, {}
    for name, names in arms.items():
        start = perf_counter_ns()
        indices[name] = Index(data.db, [data.rules[n] for n in names])
        startup[name] = round((perf_counter_ns()-start)/1000)
    cert = Certificates(data)
    results = []
    rng = Random(887773)
    schedule = {}
    for k in targets:
        schedule[k] = list(arms)
        rng.shuffle(schedule[k])
    prior = {}
    for rep in range(repeats):
        for i, key in enumerate(targets, 1):
            order = schedule[key] if rep % 2 == 0 else reversed(schedule[key])
            for name in order:
                row, actions = solve(indices[name], targets[key], BUDGET, work_limit=WORK)
                row.update(id=key, arm=name, proof=cert.submit(targets[key], actions, arms[name]))
                row.pop("considered")
                signature = {k: v for k, v in row.items() if k != "us"}
                if prior.setdefault((key, name), signature) != signature:
                    raise ValueError("search result changed on replay")
                results.append(dict(row, rep=rep))
            if i % 40 == 0:
                print("pass", rep+1, i, "of", len(targets), flush=True)
        write(dest/f"pass{rep}.jsonl", [r for r in results if r["rep"] == rep])
    validation = cert.verify(dest, verifier)
    save(dest/"check.json", {"verification": validation, "startup_us": startup,
                              "manifest": checksum(dest/"manifest.json"),
                              "rows": [checksum(dest/f"pass{i}.jsonl") for i in range(repeats)]})
    print("certified", validation["unique_paths"], Counter(r["arm"] for r in results if r["won"] and not r["rep"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", type=Path)
    parser.add_argument("generated", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--refresh", type=Path, help="use measured new banks on the disjoint confirmation set")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("positive repeats required")
    args.out.mkdir(parents=True, exist_ok=False)
    evaluate(Materials(), args.probe, args.generated, args.out, args.metamath, args.repeats,
             refresh=args.refresh)


if __name__ == "__main__":
    main()
