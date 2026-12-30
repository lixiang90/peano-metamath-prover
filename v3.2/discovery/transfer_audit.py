"""Attribute paired endpoint gains to verified citations and source mechanisms.

Uses the same common non-direct denominator for every contrast. Outcomes
from different search algorithms are kept separate even when totals are shown.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from .balance import evaluate, paired
from .contest import load_panel
from .core import Claim, head, tokens
from .delayed import load_events
from .peers import validation
from .records import checksum, guard, read, write
from .time_data import skeleton


def alternatives(arms):
    variants = [("value", m) for m in arms if m not in {"value", "short"}]
    variants.extend([("graft", "uniform"), ("ask", "keep"), ("value", "short")])
    return [(m, r) for m, r in variants if m in arms and r in arms]


def aggregate(seed, hits, scales, summary):
    """Collect reference, gains and losses per paired seed, never per trial."""
    for m, b in alternatives(sorted(hits)):
        won = bool(hits[m]["steps"])
        base = bool(hits[b]["steps"])
        name = m + "_vs_" + b
        for group in scales:
            summary[name][group][seed].update(
                n=1,
                won=int(won),
                reference=int(base),
                gain=int(won and not base),
                loss=int(base and not won),
            )


def dependency(hit, library):
    calls = {n for n in hit["steps"] if n.startswith("closed.")}
    if any(n not in library for n in calls):
        raise ValueError("citation to an unobserved discovery")
    return calls


def verify_groups(job, attempts, tasks):
    valid = {k for k, t in tasks.items() if t["group"] in job["groups"]}
    if set(attempts) != valid:
        raise ValueError("incomplete task group")
    for i, record in attempts.items():
        if tasks[i]["group"] != record["group"] or tasks[i]["mechanism"] != record["mechanism"]:
            raise ValueError("incorrect mechanism in result")


def proof_costs(folder, plan):
    cost = defaultdict(Counter)
    for job in plan["jobs"]:
        result = read(folder / job["name"] / "result.json")
        c = cost[job["arm"]]
        c.update(
            {
                k: result[k]
                for k in ("solve_seconds", "solve_cpu", "total_seconds", "attempted", "won")
            }
        )
        c.update(
            certificate_batches=len(result["proofs"]),
            retries=sum(len(part.get("retries", ())) for part in result["proofs"]),
        )
    return cost


def grammar(q):
    variables = dict(q.types)
    return (
        {head(q.goal)},
        set(variables.values()),
        {x for t in (q.goal, *q.facts) for x in tokens(t) if x not in variables},
    )


def fit_scope(sources):
    known = (set(), set(), set())
    shapes = set()
    used = set()
    for folder in sources:
        for f in sorted(folder.glob("*/report.json")):
            s = read(f)["seed"]
            if not 3500000 <= s < 3600000 or s in used:
                raise ValueError("unexpected corpus for exposure audit")
            used.add(s)
            if validation(s):
                continue
            for g in load_events(f.parent):
                for row in g["pool"]:
                    q = Claim.read(row["q"])
                    shapes.add(skeleton(q))
                    for track, items in zip(known, grammar(q), strict=True):
                        track.update(items)
    return known, shapes


def classify(q, known, shapes):
    related = all(features <= support for features, support in zip(grammar(q), known, strict=True))
    return (
        "seen_vocabulary" if related else "new_vocabulary",
        "seen_shape" if skeleton(q) in shapes else "new_shape",
    )


def run(a):
    guard(a.panel, a.folder, a.audit, a.output, *a.events)
    vocabulary, shapes = fit_scope(a.events)
    slices = defaultdict(lambda: defaultdict(Counter))
    meta, goals = load_panel(a.panel)
    plan, outcomes, info = evaluate(a.folder)
    if not plan["paired"] or plan["panel"] != meta["panel"]:
        raise ValueError("different external panel")
    audit = read(a.audit)
    tasks = {r["id"]: r for r in goals}
    anchors = outcomes[0, 0, "initial"]
    if set(anchors) != set(tasks) or audit["origin"] != meta["origin"]:
        raise ValueError("missing common anchor")
    graph = sum(t["mechanism"] == "graph" for t in goals)
    if graph:
        witness = read(a.panel / "witness.json")
        if witness["n"] != graph or witness["panel"] != meta["panel"]:
            raise ValueError("missing independent graph certificates")
    summary = defaultdict(lambda: defaultdict(lambda: defaultdict(Counter)))
    calls = defaultdict(lambda: defaultdict(Counter))
    properties = defaultdict(Counter)
    differences = []
    examples = defaultdict(dict)
    evidence = defaultdict(lambda: defaultdict(Counter))
    elapsed = proof_costs(a.folder, plan)
    jobs = {m for s, j, m in info if m != "initial"}
    if set(audit["worlds"]) != jobs:
        raise ValueError("mismatched policy")
    seen = set()
    for seed in audit["seeds"]:
        times = {j for s, j, m in info if s == seed}
        if len(times) != 1:
            raise ValueError("one final snapshot per trajectory required")
        j = times.pop()
        arms = {m: outcomes[seed, j, m] for m in jobs}
        libraries = {}
        for m in arms:
            job = info[seed, j, m]
            verify_groups(job, arms[m], tasks)
            data = audit["worlds"][m][str(seed)]
            if job["name"] != data["name"] + f"_g{j}" or j != len(data["trace"]):
                raise ValueError("unexpected history on endpoint")
            libraries[m] = {r["name"]: r for r in data["discoveries"]}
        for i in arms["short"]:
            if i in seen:
                raise ValueError("duplicated public task")
            seen.add(i)
            task = tasks[i]
            arm_hits = {m: h[i] for m, h in arms.items()}
            mode = task["mechanism"]
            if any(h["direct"] for h in arm_hits.values()) or anchors[i]["direct"]:
                properties[mode]["excluded_direct"] += 1
                continue
            claim = Claim.read(task["q"])
            properties[mode].update(
                n=1,
                words=claim.words(),
                facts=int(bool(claim.facts)),
                variables=len(claim.types),
                initial=int(bool(anchors[i]["steps"])),
            )
            scales = [mode, "all"]
            if mode in ("mixed", "graph"):
                scales.append("outside")
            aggregate(seed, arm_hits, scales, summary)
            short = bool(arm_hits["short"]["steps"])
            learned = bool(arm_hits["value"]["steps"])
            for tag in classify(claim, vocabulary, shapes):
                for group in scales:
                    slices[group][tag].update(
                        n=1,
                        reference=int(short),
                        won=int(learned),
                        gain=int(learned and not short),
                        loss=int(short and not learned),
                        initial=int(bool(anchors[i]["steps"])),
                    )
            for m, hit in arm_hits.items():
                lib = libraries[m]
                used = dependency(hit, lib)
                proposals = [lib[n] for n in used]
                fresh = any(r["new_formula"] for r in proposals)
                new_label = any(r["new_label"] for r in proposals)
                recent = any(r["generation"] == j for r in proposals)
                composed = any(r["depth"] > 1 for r in proposals)
                deep = any(r["depth"] > 2 for r in proposals)
                for group in scales:
                    calls[m][group].update(
                        n=1,
                        won=int(bool(hit["steps"])),
                        use=int(bool(used)),
                        new_formula=int(fresh),
                        new_label=int(new_label),
                        last_round=int(recent),
                        composed=int(composed),
                        depth_three=int(deep),
                        multiple=int(len(used) >= 2),
                        steps=len(hit["steps"]),
                    )
                if m not in ("short", "value"):
                    continue
                opposing = learned if m == "short" else short
                status = "exclusive" if not opposing else "shared"
                for name in sorted(used):
                    evidence[m][name].update({mode: 1, status: 1, "total": 1})
                    examples[m].setdefault(name, lib[name]["statement"])
                if short != learned and hit["steps"]:
                    differences.append(
                        dict(
                            seed=seed,
                            arm=m,
                            id=i,
                            mechanism=mode,
                            q=task["q"],
                            statement_shape=skeleton(claim),
                            initial=bool(anchors[i]["steps"]),
                            words=claim.words(),
                            steps=len(hit["steps"]),
                            use=sorted(used),
                            new_formula=fresh,
                            composed=composed,
                            depth_three=deep,
                            depth=max((lib[n]["depth"] for n in used), default=0),
                        )
                    )
    if seen != set(tasks):
        raise ValueError("goal omitted")
    contrasts = {
        name: {k: paired(sample) for k, sample in groups.items()}
        for name, groups in summary.items()
    }
    for k, row in contrasts["value_vs_short"].items():
        ref = read(a.folder / "analysis.json")["comparisons"][f"g{j}"][k]["value"]
        if any(
            row[field] != ref[field]
            for field in ("won", "n", "gain", "loss", "delta", "ci", "sign_flip")
        ):
            raise ValueError("paired contrast changed")
    exclusive = defaultdict(lambda: defaultdict(Counter))
    for hit in differences:
        exclusive[hit["arm"]][hit["mechanism"]].update(
            n=1,
            using_new=int(bool(hit["use"])),
            new_formula=int(hit["new_formula"]),
            composed=int(hit["composed"]),
            depth_three=int(hit["depth_three"]),
            over_initial=int(not hit["initial"]),
        )
    report = dict(
        panel=meta["panel"],
        source=checksum(a.folder / "complete.json"),
        audit=checksum(a.audit),
        properties=properties,
        contrasts=contrasts,
        usage=calls,
        exclusive=exclusive,
        rule_counts=evidence,
        statements=examples,
        exceptions=differences,
        evaluation_cost=elapsed,
        scope=slices,
        training_vocabulary=[sorted(v) for v in vocabulary],
        training_shapes=len(shapes),
    )
    write(a.output, report)
    print("exclusive successes", dict(exclusive))
    for kind, t in contrasts.items():
        print(
            kind,
            {k: (t[k]["gain"], t[k]["loss"]) for k in ("behavior", "mixed", "graph") if k in t},
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("panel", "folder", "audit", "output"):
        p.add_argument(k, type=Path)
    p.add_argument("--events", type=Path, nargs="+", required=True)
    run(p.parse_args())
