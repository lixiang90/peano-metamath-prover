"""Probe only. Randomized blocks followed by leave-one-out counterfactual search."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from random import Random

from v3.generic.study import save
from .assets import Materials, write
from .certify import Certificates
from .search import Index, solve


CAP = 24
SIZE = 32
WORK = 16000


def utility(r, cap=CAP):
    # One success dominates a cost saving. Charge for failed searches as well.
    work = r["work"] if "work" in r else r["checks"] + r["instances"]
    return (int(r["won"]) + .25*int(r["won"])*(1-r["expanded"]/cap)
            - .05*min(2, work/8000))


def features(profile):
    yield "root/"+profile["root"]
    yield "shape/"+profile["shape"]
    for a, b in profile["edges"]:
        yield "edge/"+a+"/"+b


def fit(profiles, evidence):
    totals, counts, credit = Counter(), Counter(), Counter()
    for row in evidence:
        credit[row["lemma"]] += row["delta"]
    for name, profile in profiles.items():
        for key in features(profile):
            totals[key] += credit[name]
            counts[key] += 1
    return {k: round(totals[k]/(counts[k]+5), 8) for k in counts}, credit


def forecast(profile, weights):
    values = [weights.get(k, 0) for k in features(profile)]
    return sum(values)/len(values)


def choose(names, profiles, weights, evidence, size):
    # Cover different probe questions before spending capacity on redundant shortcuts.
    by_name = defaultdict(dict)
    for e in evidence:
        by_name[e["lemma"]][e["id"]] = e["delta"]
    best = Counter()
    available = set(names)
    chosen = []
    while available and len(chosen) < size:
        def priority(n):
            gains = sum(max(0, v-best[q]) + min(0, v) for q, v in by_name[n].items())
            return (-gains-.2*forecast(profiles[n], weights), profiles[n]["tokens"], n)
        winner = min(available, key=priority)
        chosen.append(winner)
        available.remove(winner)
        for q, delta in by_name[winner].items():
            best[q] = max(best[q], delta)
    return sorted(chosen)


def probe(data, out, verifier, *, bank=None, work_limit=None):
    cert = Certificates(data)
    rng = Random(20261212)
    names = list(data.old if bank is None else bank)
    rng.shuffle(names)
    controls, main, evidence, ablations = {}, [], [], []

    def search(q, index, active):
        r, actions = solve(index, data.probes[q], CAP, work_limit=work_limit)
        r.update(id=q, proof=cert.submit(data.probes[q], actions, active))
        return r

    ix = Index(data.db, [])
    for q in data.probes:
        controls[q] = search(q, ix, [])
    for start in range(0, len(names), SIZE):
        group = sorted(names[start:start+SIZE])
        index = Index(data.db, [data.rules[n] for n in group])
        reduced = {}
        for q in data.probes:
            row = search(q, index, group)
            row.update(block=start//SIZE)
            main.append(row)
            # Every used lemma is ablated. Also sample disruptive alternatives,
            # even when the combined library has no successful path.
            focus = set(row["used"])
            if row["won"] != controls[q]["won"] or row["expanded"] != controls[q]["expanded"]:
                unused = sorted(set(row["considered"])-focus)
                focus.update(rng.sample(unused, min(2, len(unused))))
            for name in sorted(focus):
                if name not in reduced:
                    reduced[name] = Index(data.db, [data.rules[n] for n in group if n != name])
                other = search(q, reduced[name], set(group)-{name})
                other.update(block=start//SIZE, removed=name)
                ablations.append(other)
                evidence.append({"lemma": name, "id": q, "block": start//SIZE,
                                 "in_proof": name in row["used"], "gain": int(row["won"])-int(other["won"]),
                                 "delta": round(utility(row)-utility(other), 8)})
        print("probe", start//SIZE+1, "counterfactuals", len(evidence), flush=True)
    status = cert.verify(out, verifier)
    weights, credit = fit({n: data.profiles[n] for n in names}, evidence)
    chosen = choose(names, data.profiles, weights, evidence, SIZE)
    write(out/"probe.jsonl", [*controls.values(), *main, *ablations])
    write(out/"credit.jsonl", evidence)
    report = {"source_hash": data.source_hash, "cap": CAP, "pool": len(names), "capacity": SIZE,
              "questions": list(data.probes), "order": names, "selected": chosen,
              "weights": weights, "credit": dict(credit), "verification": status,
              "counts": {"baseline": sum(r["won"] for r in controls.values()),
                         "tested": len(credit), "interventions": len(evidence),
                         "gain": sum(e["gain"] == 1 for e in evidence),
                         "loss": sum(e["gain"] == -1 for e in evidence),
                         "positive": sum(v>0 for v in credit.values()),
                         "negative": sum(v<0 for v in credit.values())}}
    if work_limit is not None:
        report["work"] = work_limit
    save(out/"fit.json", report)
    print(report["counts"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    probe(Materials(), args.out, args.metamath)


if __name__ == "__main__":
    main()
