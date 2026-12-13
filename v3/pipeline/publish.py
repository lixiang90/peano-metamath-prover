"""Publish certified training decisions without giving the learner the teacher's work."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

from metamath_generator.parser import parse
from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum, records, write
from v3.tokenization.pa_symbols import PASymbolTokenizer
from .dataset import arithmetic, auxiliary_key, gate, have_grade, preferences, spans, weight_questions
from .freeze import HERE, LIB, SPLITS, history, statement


def read_cohorts(folder, manifest):
    seen = history(manifest["plan"])
    if sha256(" ".join(sorted(seen)).encode()).hexdigest() != manifest["blocked_hash"]:
        raise ValueError("history changed")
    cohorts = {}
    for role in SPLITS:
        file = folder/f"{role}.jsonl"
        if checksum(file) != manifest["cohorts"][role]["public"]:
            raise ValueError("public question file changed")
        rows = {}
        for row in records(file):
            if row["id"] in seen or set(row) != {"id", "observation"}:
                raise ValueError("duplicate or non-public question")
            seen.add(row["id"])
            rows[row["id"]] = row["observation"]
        cohorts[role] = rows
    return cohorts


def checked_trials(folder, manifest, role, questions, labels, plan, *, control=False):
    check = manifest[role]
    if (check["verification"]["status"] != "passed"
            or checksum(folder/"proofs.mm") != check["verification"]["sha256"]
            or checksum(folder/"trials.jsonl") != check["trials"]):
        raise ValueError("unverified or modified trials")
    rows = records(folder/"trials.jsonl")
    if [row["id"] for row in rows] != list(questions):
        raise ValueError("trial panel differs from the freeze")
    for row in rows:
        arms = row.get("arms", {})
        if list(arms) != ([] if control else ["base", "full", *labels]):
            raise ValueError("missing comparison arm")
        for name, branch in arms.items():
            allowed = labels if name == "full" else [] if name == "base" else [name]
            if not set(branch["used"]) <= set(allowed):
                raise ValueError("lemma unavailable in this arm")
        hint = row.get("have", {})
        if control and hint and not spans(questions[row["id"]], hint["formula"]):
            raise ValueError("non-public control input")
        steps = [hint[s] for s in ("prepare", "finish") if s in hint]
        for group in [[r] for r in arms.values()]+[steps]:
            if (sum(t["expanded"] for t in group) > plan["expansions"]
                    or sum(t["work"] for t in group) > plan["checks"]
                    or any(t["won"] != bool(t["proof"]) for t in group)):
                raise ValueError("over budget or missing proof")
    return rows


def summarize(trials, labels, fraction, questions):
    result, single, hints, gate_labels = Counter(), Counter(), Counter(), Counter()
    for row in trials:
        arms = row["arms"]
        single[preferences(arms, labels, fraction)[1]] += 1
        result["base"] += arms["base"]["won"]
        result["full"] += arms["full"]["won"]
        any_arm = any(a["won"] for a in arms.values())
        result["any_arm"] += any_arm
        visible = row["visible"]
        copied = visible.get("finish", {}).get("won", False)
        gate_choice = gate(arms["full"], visible)
        if gate_choice is not None:
            gate_labels["propose" if gate_choice else "continue"] += 1
        result["visible_offered"] += bool(visible)
        result["visible_finished"] += copied
        result["visible_only_vs_full"] += copied and not arms["full"]["won"]
        result["full_only_vs_visible"] += arms["full"]["won"] and not copied
        result["open_after_proposals"] += not (any_arm or copied or row.get("have", {}).get("consumed"))
        if "have" in row:
            h = row["have"]
            present = bool(spans(questions[row["id"]], h["formula"]))
            result["demonstrated"] += h["prepare"]["won"]
            result["consumed"] += bool(h.get("consumed"))
            if not any_arm and h.get("consumed"):
                result["have_only"] += 1
                result["have_only_visible_span"] += present
                result["beyond_control"] += not copied
                result["beyond_control_new_formula"] += not copied and not present
            hints[have_grade(h, arms["full"], fraction)] += 1
    return {"questions": len(trials), "search": result, "retrieval": single, "have": hints, "gate": gate_labels}


def teach(trials, questions, labels, fraction):
    ranked, warmup = [], []
    for r in trials:
        key, arms = r["id"], r["arms"]
        visible = r["visible"]
        action = gate(arms["full"], visible)
        if action is not None:
            ranked.append({"task": "gate", "observation": questions[key], "proposal": visible["formula"],
                           "target": {"choose": action}, "metadata": {"id": key, "origin": "generic",
                           "evidence": "visible_wins" if action else "full_wins"}})
        choice, kind = preferences(arms, labels, fraction)
        if choice:
            ranked.append({"task": "retrieve", "observation": questions[key], "target": choice,
                           "metadata": {"id": key, "origin": "generic", "evidence": kind}})
        if "have" not in r:
            continue
        hint = r["have"]
        grade = have_grade(hint, arms["full"], fraction)
        residual = (grade == "rescue" and not any(a["won"] for a in arms.values())
                    and not visible.get("finish", {}).get("won", False))
        group = warmup if grade == "reference" else ranked
        group.append({"task": "have", "observation": questions[key],
                      "target": {"op": "HAVE", "formula": hint["formula"]},
                      "metadata": {"id": key, "origin": "generic", "evidence": grade, "residual": residual,
                                   "proof": hint.get("finish", {}).get("proof") if grade != "reference" else None}})
    for group in (ranked, warmup):
        weight_questions(group)
    return ranked, warmup


def publish(frozen, measured, control, dest):
    meta, run = read(frozen/"manifest.json"), read(measured/"manifest.json")
    comparison = read(control/"manifest.json")
    if (run["freeze"] != checksum(frozen/"manifest.json") or meta["library"] != checksum(LIB/"library.mm")
            or comparison["freeze"] != run["freeze"]):
        raise ValueError("wrong questions or library")
    cohorts = read_cohorts(frozen, meta)
    labels = list(read(LIB/"values.json")["lemmas"])
    library = TokenDatabase.from_file(LIB/"library.mm")
    catalog = [{"name": k, "statement": statement(library.assertions[k])[0]} for k in labels]
    plan = meta["plan"]
    trials, counts = {}, {}
    for role in ("train", "calibration"):
        trials[role] = checked_trials(measured/role, run, role, cohorts[role], labels, plan)
        public = checked_trials(control/role, comparison, role, cohorts[role], labels, plan, control=True)
        for record, row in zip(trials[role], public, strict=True):
            record["visible"] = row.get("have", {})
        counts[role] = summarize(trials[role], labels, plan["save_fraction"], cohorts[role])
    primary, warmup = teach(trials["train"], cohorts["train"], labels, plan["save_fraction"])
    imported = list(arithmetic())
    if {r["metadata"]["id"] for r in imported} & set().union(*cohorts.values()):
        raise ValueError("arithmetic replay crossed into a new cohort")
    primary += imported
    held_out = set(cohorts["validation"]) | set(cohorts["test"])
    for row in primary+warmup:
        formula = row["target"].get("formula", row.get("proposal"))
        if formula and auxiliary_key(row["observation"], formula) in held_out:
            raise ValueError("supervised intermediate leaked a held-out problem")
        if row["task"] == "have":
            row["target"]["spans"] = spans(row["observation"], row["target"]["formula"])
    dest.mkdir(parents=True, exist_ok=False)
    save(dest/"catalog.json", catalog)
    write(dest/"train.jsonl", primary)
    write(dest/"warmup.jsonl", warmup)
    # Private evidence is deliberately separate from training features. Keep even
    # unresolved states in the review file so future proposals can target them.
    review = []
    items = records(frozen/"train.private.jsonl")
    if checksum(frozen/"train.private.jsonl") != meta["cohorts"]["train"]["private"]:
        raise ValueError("private generation references changed")
    for q, r in zip(items, trials["train"], strict=True):
        if q["id"] != r["id"]:
            raise ValueError("evidence order differs from questions")
        review.append({**q, "base": r["arms"]["base"], "full": r["arms"]["full"], "have": r.get("have"),
                       "visible": r["visible"],
                       "singles": [[a["proof"], a["expanded"], a["work"], n in a["used"]]
                                   for n in labels for a in [r["arms"][n]]]})
    write(dest/"review.jsonl", review)
    for role in ("validation", "test"):
        copyfile(frozen/f"{role}.jsonl", dest/f"{role}.jsonl")
    tokenizer = PASymbolTokenizer(parse(SOURCE))
    result = {"plan": plan, "source": meta["source"], "library": meta["library"],
              "tokenizer": {"hash": tokenizer.fingerprint(), "size": len(tokenizer)},
              "cohorts": meta["cohorts"], "blocked": meta["blocked"], "checks": run, "control": comparison,
              "diagnostics": counts, "samples": {"primary": len(primary), "warmup": len(warmup),
                  "distinct_primary": len({r["metadata"]["id"] for r in primary}),
                  "by_origin": Counter(r["metadata"]["origin"] for r in primary),
                  "by_task": Counter(r["task"] for r in primary),
                  "arithmetic_release": checksum(HERE.parent/"synthesis"/"data"/"curriculum.json")},
              "sha256": {f.name: sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                         for f in sorted(dest.iterdir())}}
    save(dest/"manifest.json", result)
    print(result["samples"], counts)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("frozen", "measured", "control", "dest"):
        p.add_argument(field, type=Path)
    args = p.parse_args()
    publish(args.frozen, args.measured, args.control, args.dest)
