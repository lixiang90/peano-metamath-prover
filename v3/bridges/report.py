"""Summarize independent random graph batches and paired equal-budget solver trials."""

import argparse
from collections import Counter
from pathlib import Path
from statistics import mean
from zipfile import ZIP_DEFLATED, ZipFile

from v3.extraction.report import matched, paired, rare, unique
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records, write
from .cases import cohort

FIELDS = ("goal", "topology", "kernel", "axiom_set")
LINKS = ("distinct_parents", "filled", "fork", "contains_fork")


def audit(folder, solver, plan):
    d = folder / "search" / solver
    status = read(d / "status.json")
    v = status["verification"]
    if (
        status["solver"] != solver
        or v["status"] != "passed"
        or v["verifier"] != plan["verifier"]
        or v["sha256"] != checksum(d / "proofs.mm")
        or status["trials"] != checksum(d / "trials.jsonl")
        or status["questions"] != checksum(d / "questions.jsonl")
    ):
        raise ValueError("changed search artifacts")
    rows = records(d / "trials.jsonl")
    table = {}
    for r, q in zip(rows, records(d / "questions.jsonl"), strict=True):
        if r["key"] != q["key"] or r["problem"] != q["problem"] or r["key"] in table:
            raise ValueError("misaligned trial")
        if r["strict"]:
            if (
                not r["rescue"]
                or r["direct"]["won"]
                or not r["reference"]["consumed"]
                or r["reference"]["formula"] != q["hint"]
                or not r["reference"]["proof"]
                or len(r["controls"]) != r["available_copies"]
                or any(x["won"] for x in r["controls"])
                or r["robust"] == r["twice"]["won"]
            ):
                raise ValueError("invalid rescue")
        table[r["key"]] = r
    if len(table) != status["cases"]:
        raise ValueError("invalid trial count")
    return status, table


def summary(rows):
    return {
        "problems": len(rows),
        **{k: len({r[k] for r in rows}) for k in FIELDS},
        **{k: sum(r[k] for r in rows) for k in LINKS},
    }


def outcomes(cases, trials):
    pairs = [(q, trials[q["key"]]) for q in cases]
    strict = [q for q, r in pairs if r["strict"]]
    robust = [q for q, r in pairs if r["robust"]]
    independent = [q for q in strict if (" " + q["observation"]["goal"] + " ") not in (" " + q["hint"] + " ")]
    return {
        "candidates": len(cases),
        "direct": sum(r["direct"]["won"] for _, r in pairs),
        "rescue": sum(r["rescue"] for _, r in pairs),
        "strict": summary(strict),
        "robust": summary(robust),
        "without_goal_span": summary(independent),
        "strict_with_copy_options": sum(r["strict"] and bool(r["controls"]) for _, r in pairs),
        "copy_attempts": sum(len(r["controls"]) for _, r in pairs),
        "different_formulas": len({q["hint"] for q in strict}),
        "strict_premises": Counter(r["hypotheses"] for r in strict),
        "strict_roots": dict(Counter(r["root"] for r in strict).most_common(5)),
    }


def compact(data, cases, trials):
    return {
        **summary(data),
        "candidates": len(cases),
        "strict": sum(trials[q["key"]]["strict"] for q in cases),
        "robust": sum(trials[q["key"]]["robust"] for q in cases),
    }


def controls(folder, plan, primary):
    d = folder / "search" / "automatic"
    info = read(d / "status.json")
    v = info["verification"]
    if (
        v["status"] != "passed"
        or v["verifier"] != plan["verifier"]
        or v["sha256"] != checksum(d / "proofs.mm")
        or info["trials"] != checksum(d / "trials.jsonl")
    ):
        raise ValueError("changed automatic controls")
    table = {r["key"]: r for r in records(d / "trials.jsonl")}
    if set(table) != {k for k, t in primary.items() if t["strict"]} or len(table) != info["cases"]:
        raise ValueError("missing automatic controls")
    for row in table.values():
        if row["solved"] != any(a["won"] for a in row["controls"]) or (
            not row["solved"] and (row["matched_reference"] or len(row["controls"]) != row["available"])
        ):
            raise ValueError("automatic search mismatch")
    return info, table


def panel(folder, plan, solvers, history=None):
    reports, tables = {}, {}
    for solver in solvers:
        reports[solver], tables[solver] = audit(folder, solver, plan)
    extra = {}
    if (folder / "search" / "automatic").is_dir():
        reports["automatic"], extra = controls(folder, plan, tables["expanded"])
    requests = set()
    results = {}
    all_data = {a: cohort(folder, a, plan) for a in plan["arms"]}
    size = min(500, *(len(unique(data)) for data, _ in all_data.values()))
    reference = unique(all_data["staged"][0]) if "staged" in all_data else None
    witness = []
    for arm, (data, cases) in all_data.items():
        requests.update(q["key"] for q in cases)
        runs = [read(folder / arm / str(s) / "run.json") for s in plan["seeds"]]
        rows = unique(data)
        legacy = [r for r in cases if not r.get("extra")]
        block = results[arm] = {
            **summary(rows),
            "input_rows": sum(r["judgments"] for r in runs),
            "proofs": [r["sha256"] for r in runs],
            "match_states": sum(r["stats"].get("match_states", 0) for r in runs),
            "generation_seconds": round(sum(r["elapsed"] for r in runs), 3),
            "mean_premises": round(mean(r["hypotheses"] for r in rows), 3) if rows else None,
            "premises": Counter(r["hypotheses"] for r in rows),
            "premise_totals": {
                k: sum(r[k] for r in rows) for k in ("new", "inherited", "missed", "reserved")
            },
            "multi": sum(r["arity"] >= 2 for r in rows),
            "at_most_three": summary([r for r in rows if r["hypotheses"] <= 3]),
            "draw": size,
            "equal_size": {k: rare(rows, k, size) for k in FIELDS},
            "legacy": outcomes(legacy, tables["expanded"]),
            "solvers": {k: outcomes(cases, t) for k, t in tables.items()},
            "per_seed": [
                compact(
                    [r for r in rows if r["seed"] == s],
                    [r for r in cases if r["seed"] == s],
                    tables["expanded"],
                )
                for s in plan["seeds"]
            ],
        }
        if reference is not None and arm != "staged":
            block["matched"] = matched(rows, reference)
        if extra:
            tested = [q for q in cases if q["key"] in extra]
            remaining = [q for q in tested if not extra[q["key"]]["solved"]]
            block["automatic"] = {
                "matched_reference": sum(extra[q["key"]]["matched_reference"] for q in tested),
                "solved": len(tested) - len(remaining),
                "remaining": summary(remaining),
                "robust": summary([q for q in remaining if tables["expanded"][q["key"]]["robust"]]),
                "also_fails_original_direct": summary(
                    [q for q in remaining if not tables["original"][q["key"]]["direct"]["won"]]
                ),
                "strict_both": summary([q for q in remaining if tables["original"][q["key"]]["strict"]]),
                "legacy": summary([q for q in remaining if not q.get("extra")]),
                "with_options": sum(extra[q["key"]]["available"] > 0 for q in remaining),
            }
            if history is not None:
                block["automatic"]["unseen"] = summary([q for q in remaining if q["problem"] not in history])
        if history is not None:
            fresh = [q for q in cases if q["problem"] not in history]
            block["unseen"] = {k: outcomes(fresh, t) for k, t in tables.items()}
            block["unseen_typed"] = summary([q for q in rows if q["problem"] not in history])
        if "original" in solvers:
            both = [r for r in cases if all(t[r["key"]]["strict"] for t in tables.values())]
            block["strict_both"] = summary(both)
            if history is not None:
                block["unseen_strict_both"] = summary([q for q in both if q["problem"] not in history])
            block["robust_both"] = summary(
                [r for r in both if all(t[r["key"]]["robust"] for t in tables.values())]
            )
            block["also_fails_original_direct"] = summary(
                [
                    r
                    for r in cases
                    if tables["expanded"][r["key"]]["strict"]
                    and not tables["original"][r["key"]]["direct"]["won"]
                ]
            )
        for q in cases:
            if tables["expanded"][q["key"]]["strict"]:
                witness.append(
                    {
                        "family": folder.name,
                        "arm": arm,
                        "unseen": q["problem"] not in history if history is not None else None,
                        **{
                            k: q[k]
                            for k in (
                                "key",
                                "seed",
                                "id",
                                "problem",
                                "observation",
                                "hint",
                                "topology",
                                "root",
                                "parents",
                                "fork",
                                "distinct_parents",
                                "filled",
                            )
                        },
                        "extra": q.get("extra", False),
                        "automatic": {
                            k: v for k, v in extra[q["key"]].items() if k not in ("controls", "key")
                        }
                        if extra
                        else None,
                        "trials": {k: t[q["key"]] for k, t in tables.items()},
                    }
                )
    if any(t.keys() != requests for t in tables.values()):
        raise ValueError("trial universe mismatch")
    if reference is not None:
        for arm, b in results.items():
            if arm != "staged":
                b["vs_staged"] = paired(b["per_seed"], results["staged"]["per_seed"])
    return {"verification": reports, "arms": results}, witness


def report(root, solvers, history=None):
    plan = read(root / "plan.json")
    out = {"plan": plan, "libraries": {}, "attempts_per_arm": plan["steps"] * len(plan["seeds"])}
    examples = []
    for name in plan["families"]:
        out["libraries"][name], rows = panel(root / name, plan, solvers, history)
        examples.extend(rows)
    return out, examples


def pack(paths, target):
    packages = {
        **paths,
        "bridges": Path(__file__).parent,
        "extraction": Path(__file__).parents[1] / "extraction",
    }
    if any(target.resolve().is_relative_to(p.resolve()) for p in packages.values()):
        raise ValueError("place the archive outside the input directories")
    with ZipFile(target, "x", compression=ZIP_DEFLATED, compresslevel=4) as z:
        for label, folder in packages.items():
            for p in sorted(folder.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    z.write(p, label + "/" + p.relative_to(folder).as_posix())
        z.write(Path(__file__).parents[1] / "generic/study.py", "generic/study.py")
    with ZipFile(target) as z:
        if z.testzip() is not None:
            raise ValueError("archive failed integrity check")
    print(target, checksum(target))


def challenge(dest, examples):
    """Publish only the held-out balanced arm. Keep reference data separate."""
    questions = {}
    answers = []
    for q in examples:
        if q["phase"] != "repeat" or q["arm"] != "balanced" or q["automatic"]["solved"]:
            continue
        uid = q["problem"]
        if uid in questions:
            continue
        questions[uid] = {"id": uid, "observation": q["observation"]}
        trial = q["trials"]["expanded"]
        answers.append(
            {
                "id": uid,
                "family": q["family"],
                "seed": q["seed"],
                "label": q["id"],
                "key": q["key"],
                "formula": q["hint"],
                "unseen": q["unseen"],
                "direct_fails_at_double_budget": trial["robust"],
                "strict_under_original": q["trials"]["original"]["strict"],
                "automatic_options": q["automatic"]["available"],
                "certificate": trial["reference"],
            }
        )
    write(dest / "questions.jsonl", questions.values())
    write(dest / "answers.jsonl", answers)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("discovery", "index", "confirmation", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--repeat", type=Path)
    p.add_argument("--zip", type=Path)
    a = p.parse_args()
    roots = {k: getattr(a, k) for k in ("discovery", "index", "confirmation")}
    result = {}
    for k, root in roots.items():
        solvers = ["expanded", "original"] if k == "confirmation" else ["expanded"]
        result[k], examples = report(root, solvers)
    if any(
        set(result[k]["plan"]["seeds"]) & set(result["confirmation"]["plan"]["seeds"])
        for k in ("discovery", "index")
    ):
        raise ValueError("confirmation must use new seeds")
    for e in examples:
        e["phase"] = "confirmation"
    if a.repeat:
        history = set()
        for name, root in roots.items():
            plan = result[name]["plan"]
            for family in plan["families"]:
                for arm in plan["arms"]:
                    for s in plan["seeds"]:
                        path = root / family / arm / str(s) / "metrics.jsonl"
                        history.update(r["problem"] for r in records(path))
        seeds = set(read(a.repeat / "plan.json")["seeds"])
        if any(seeds.intersection(phase["plan"]["seeds"]) for phase in result.values()):
            raise ValueError("independent replication requires fresh seeds")
        result["repeat"], rows = report(a.repeat, ["expanded", "original"], history)
        result["repeat"]["previous_problems"] = len(history)
        roots["repeat"] = a.repeat
        examples.extend(dict(r, phase="repeat") for r in rows)
    a.out.mkdir(parents=True, exist_ok=True)
    save(a.out / "results.json", result)
    write(a.out / "rescues.jsonl", examples)
    if a.repeat and all(q["automatic"] is not None for q in rows):
        challenge(a.out, examples)
    print("strict memberships", len(examples), "unique questions", len({q["problem"] for q in examples}))
    if a.zip:
        pack(roots, a.zip)


if __name__ == "__main__":
    main()
