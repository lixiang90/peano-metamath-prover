"""Audit residual concentration after stronger controls. Make a small balanced training subset."""

import argparse
from collections import Counter, defaultdict, deque
import json
from pathlib import Path

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256
from v3.research.induction import SOURCE, write_json
from .audit import read, training_examples
from .grow import Generator
from .metrics import core_rule, digest, distribution, problem_key
from .pipeline import group, usable
from .rules import schemas
from .shortcuts import shortcut
from .weights import compare


def technique(rule):
    if rule in {"add_assoc", "mul_assoc", "regroup"}:
        return "associate"
    if rule in {"spread", "distribute"}:
        return "distribute"
    return core_rule(rule) or "definition"


def skeleton(trace):
    """An intentionally very coarse probe of cross-split overlap."""
    return digest(sorted({technique(p["rule"]) for p in trace
                          if p["rule"] not in {"hyp", "refl"} and core_rule(p["rule"])}))


def coarse_split(rec):
    return group({"family": skeleton(rec["replayed_trace"])})


def summarize(cases):
    def counts(key):
        return dict(Counter(row[key] for row in cases))
    return {"cases": len(cases), "split": counts("split"), "goals": counts("goal"),
            "techniques": counts("technique"),
            **{key: distribution(row[key] for row in cases)
               for key in ("technique", "skeleton", "family", "dag", "problem")}}


def balanced(cases):
    """Cap families first, then find the largest feasible multiple of four by integral flow."""
    train = [r for r in cases if r["split"] == "train"]
    methods = Counter(r["technique"] for r in train)
    goals = Counter(r["goal"] for r in train)
    families = Counter()
    pairs = defaultdict(list)
    for r in sorted(train, key=lambda x: methods[x["technique"]]*goals[x["goal"]]):
        if families[r["family"]] < 2:
            families[r["family"]] += 1
            pairs["method/"+r["technique"], "goal/"+r["goal"]].append(r)

    def flow(limit):
        residual = defaultdict(dict)
        def edge(a, b, capacity):
            residual[a][b] = capacity
            residual[b][a] = 0
        for (a, b), rows in pairs.items():
            edge("source", a, limit)
            edge(a, b, len(rows))
            edge(b, "sink", limit)
        sent = 0
        while sent < 4*limit:
            parent = {"source": None}
            queue = deque(["source"])
            while queue and "sink" not in parent:
                node = queue.popleft()
                for neighbor, left in residual[node].items():
                    if left and neighbor not in parent:
                        parent[neighbor] = node
                        queue.append(neighbor)
            if "sink" not in parent:
                return []
            path, node = [], "sink"
            while node != "source":
                path.append((parent[node], node))
                node = parent[node]
            amount = min(4*limit-sent, min(residual[a][b] for a, b in path))
            for a, b in path:
                residual[a][b] -= amount
                residual[b][a] += amount
            sent += amount
        return [r for (a, b), rows in pairs.items() for r in rows[:residual[b][a]]]

    # Feasibility is monotone by scaling a feasible flow and using integrality.
    low, high, best = 1, sum(families.values())//4, []
    while low <= high:
        mid = (low+high)//2
        picked = flow(mid)
        if picked:
            low, best = mid+1, picked
        else:
            high = mid-1
    return best


def growth(sample, config):
    seen = {k: set() for k in ("problem", "dag", "family")}
    total = 0
    reports = []
    with (sample/"pool.jsonl").open(encoding="utf-8") as source:
        for i, part in enumerate(config["seeds"], 1):
            for _ in range(part["retained"]):
                r = json.loads(next(source))
                if r["seed"] != part["seed"]:
                    raise ValueError("proposal order differs from manifest")
                if r["stage"] == "hinted" and usable(r):
                    total += 1
                    for key in seen:
                        seen[key].add(r[key])
            reports.append({"attempts": i*config["per_seed"], "eligible": total,
                            **{key: len(s) for key, s in seen.items()}})
        if next(source, None) is not None:
            raise ValueError("extra proposal")
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", type=Path)
    parser.add_argument("verified", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    report = read(args.verified/"results.json")
    if (len(report["official_checks"]) != 2
            or any(check["status"] != "passed" for check in report["official_checks"])):
        raise ValueError("formal checks failed")
    for file, sha in report["artifacts"].items():
        if sha256(args.verified/file) != sha:
            raise ValueError("corpus hash mismatch")
    catalog = schemas(parse(SOURCE))
    gen = Generator(catalog, report["sampling"]["head_weights"])
    records, cases, entries, warmup = {}, [], [], []
    memberships = {}
    with (args.sample/"selected.jsonl").open(encoding="utf-8") as selected, (
            args.verified/"certified.jsonl").open(encoding="utf-8") as certified:
        for a, b in zip(selected, certified, strict=True):
            row, rec = json.loads(a), json.loads(b)
            split = coarse_split(rec)
            if memberships.setdefault(rec["family"], split) != split:
                raise ValueError("a finer family would cross the new split")
            if row["stage"] != "hinted":
                warmup.append(dict(rec, split=split))
                continue
            t, route = gen.draw(row["seed"], row["index"], exploratory=not report["sampling"]["uniform"])
            if (t.name != rec["id"] or rec["tier"] != "hinted" or str(route.goal) != rec["public"]["goal"]
                    or row["problem"] != problem_key(t, catalog) or group(row) != rec["split"]):
                raise ValueError("different problem or split")
            records[rec["id"]] = rec
            controls = rec["intervention"]
            item = {"id": rec["id"], "split": rec["split"], "shortcut": shortcut(t, catalog),
                    "extra64": controls["extra64"] is not None,
                    "same_term_count": controls["same_term_count"] is not None,
                    "all_needed": all(h["needed_with_others"] for h in rec["hints"]),
                    "technique": technique(rec["hints"][0]["rule"]),
                    "skeleton": skeleton(rec["replayed_trace"])}
            entries.append(item)
            cases.append({**row, **item})

    if len(cases) != report["sampling"]["selected"]["cases"]:
        raise ValueError("missing selected cases")
    remaining = [r for r in cases if not r["extra64"] and not r["same_term_count"]]
    strong = [r for r in remaining if r["shortcut"] == "miss" and r["all_needed"]]
    train_shapes = {r["skeleton"] for r in cases if r["split"] == "train"}
    result = {"certified_sha256": report["artifacts"]["certified.jsonl"],
              "growth": growth(args.sample, report["sampling"]),
              "all": summarize(cases), "uncaught_by_second_round": summarize(remaining),
              "uncaught_and_needed": summarize(strong), "balanced_train": summarize(balanced(strong)),
              "symbolic_checks": dict(Counter(r["shortcut"] for r in cases)),
              "remaining_checks": dict(Counter(r["shortcut"] for r in remaining)),
              "test_seen_coarse_skeleton": sum(r["split"] == "test" and r["skeleton"] in train_shapes
                                               for r in cases)}
    # Repartition the whole corpus by a coarser key before making any training files.
    strong = [dict(r, split=coarse_split(records[r["id"]])) for r in strong]
    picked = balanced(strong)
    train_ids = {r["id"] for r in picked}
    for item in entries:
        item["original_split"] = item["split"]
        item["split"] = coarse_split(records[item["id"]])
        item["balanced_train"] = item["id"] in train_ids
    result["coarse_split"] = summarize(strong)
    result["coarse_balanced_train"] = summarize(picked)
    result["warmup_cases"] = dict(Counter(r["split"] for r in warmup))
    weights, result["weighting"] = compare([r for r in strong if r["split"] == "train"])
    if weights is None:
        raise ValueError("unable to satisfy joint training weight bounds")
    args.out.mkdir(parents=True, exist_ok=False)
    with (args.out/"diagnostics.jsonl").open("x", encoding="utf-8", newline="\n") as stream:
        for item in entries:
            stream.write(json.dumps(item, separators=(",", ":"))+"\n")
    # The strict subset is a diagnostic. Keep all remaining problems for loss weighting.
    curriculum = [dict(records[r["id"]], split=r["split"]) for r in strong]
    result["rows"] = training_examples(curriculum, args.out, weights)
    (args.out/"warmup").mkdir()
    result["warmup_rows"] = training_examples(warmup, args.out/"warmup")
    result["sha256"] = {f: sha256(args.out/f) for f in
                        ("diagnostics.jsonl", "train.jsonl", "validation.jsonl", "test.jsonl",
                         "warmup/train.jsonl", "warmup/validation.jsonl", "warmup/test.jsonl")}
    write_json(args.out/"curriculum.json", result)
    print("after controls", len(remaining), "after shortcut and ablation checks", len(strong),
          "strict subset", len(picked), "rows", result["rows"], "warmup", result["warmup_rows"])


if __name__ == "__main__":
    main()
