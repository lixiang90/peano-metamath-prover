"""Pair successes by problem, preserving the five training seeds and each search budget."""

import argparse
from collections import Counter
from pathlib import Path
from statistics import mean
from random import Random

from v3.generic.study import save
from v3.generic.trace import digest
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key, spans
from v3.reuse.assets import write, records, checksum
from .data import HERE, PLAN as P, FAMILIES, load_panel, training, training_keys, signature
from .evaluate import usage, within

CONTROLS = ("direct", "copy", "automatic", "alignment")


def variants(method):
    return [method] if method in CONTROLS else [f"{method}-{seed}" for seed in P["seeds"]]


def audit_train(root):
    training_run = read(root / "models/manifest.json")
    freeze = read(root / "freeze/manifest.json")
    models = root / "models"
    if (
        training_run["encoder"] != checksum(models / "encoder.pt")
        or training_run["encoder"] != P["encoder"]
        or training_run["plan"] != checksum(HERE / "plan.json")
        or training_run["train"] != freeze["train"]
    ):
        raise ValueError("training mismatch")
    runs = training_run["runs"]
    for seed in P["seeds"]:
        init = set()
        for method in P["data"]:
            name = f"{method}-{seed}"
            row = runs[name]
            init.add(row["initial"])
            if (
                row["sha256"] != checksum(models / (name + ".pt"))
                or row["seen"] != P["updates"] * P["batch"]
                or row["updates"] != P["updates"]
                or row["seed"] != seed
                or row["examples"] != row["distinct_examples"]
                or row["examples"] != freeze["train"][method]["rows"]
                or checksum(root / "freeze" / (method + ".jsonl")) != freeze["train"][method]["sha256"]
            ):
                raise ValueError("training record or budget changed")
        if len(init) != 1:
            raise ValueError("unpaired initialization")
    return training_run


def outcome(r, policy, method):
    cap = P[policy + "_budget"]
    d = r["direct"]
    baseline = d["secondary_budget" if policy == "secondary" else "primary_budget"]
    if method == "direct":
        result = baseline
        first = (0, 0)
        text = None
    else:
        prefix = (
            None if policy == "challenge" else d["primary_first" if policy == "primary" else "primary_budget"]
        )
        text = next(iter(r["choices"][method]), None)
        if prefix and prefix["won"]:
            first = (0, 0)
            result = prefix
            text = None
        else:
            first = usage(prefix) if prefix else (0, 0)
            result = (
                r["trials"][policy][text] if text else {"expanded": 0, "work": 0, "won": False, "proof": None}
            )
    spent = [a + b for a, b in zip(usage(result), first, strict=True)]
    if not within(spent, cap) or bool(result["proof"]) != result["won"]:
        raise ValueError("invalid cost or proof")
    return {
        "won": result["won"],
        "used": bool(result.get("consumed")),
        "work": spent[1],
        "expanded": spent[0],
        "formula": text,
        "prepared": bool(result.get("prepare")),
        "proof": result["proof"],
    }


def challenge_hit(r, name):
    for k, text in enumerate(r["choices"][name][: P["predictions"]], 1):
        result = r["trials"]["challenge"][text]
        if not within(usage(result), P["challenge_budget"]):
            raise ValueError("cut budget exceeded")
        if result["won"]:
            if not result["consumed"]:
                raise ValueError("empty rescue")
            return k, text
    return None, None


def summarize(cohort, policy):
    table = {}
    for name in (*CONTROLS, *P["data"]):
        values = []
        for m in variants(name):
            counts = Counter()
            kinds = set()
            for q in cohort:
                z = q["results"][policy]
                cur = z[m]
                base = z["direct"]["won"]
                counts["wins"] += cur["won"]
                counts["gains"] += cur["won"] and not base
                counts["losses"] += not cur["won"] and base
                counts["work"] += cur["work"]
                counts["attempted"] += bool(cur["formula"])
                counts["prepared"] += cur["prepared"]
                counts["consumed"] += cur["used"]
                counts["consumed_gain"] += cur["used"] and not base
                counts["unseen_goal_wins"] += q["unseen_goal"] and cur["won"]
                counts["exclusive"] += cur["won"] and not any(z[h]["won"] for h in CONTROLS)
                if policy != "challenge":
                    # Post-hoc public fallback. A prefix win is the same in both branches.
                    counts["copy_first"] += (z["copy"] if z["copy"]["formula"] else cur)["won"]
                if "shape" in cur:
                    kinds.add(cur["shape"])
                counts["own_seen"] += cur.get("seen_in_arm", False)
                counts["own_novel_used"] += cur["used"] and cur.get("seen_in_arm") is False
                if policy == "challenge":
                    counts["top4"] += bool(cur.get("rank"))
                    counts["match"] += cur["formula"] == q["hint"]
                    counts["match4"] += cur.get("match4", False)
                    counts["alternative"] += cur["used"] and cur["formula"] != q["hint"]
                    counts["novel"] += cur.get("novel", False)
                    counts["beyond4"] += cur["won"] and not any(z[h].get("rank") for h in CONTROLS)
                    counts["robust_wins"] += cur["won"] and q["robust"]
                    counts["unseen_ref_wins"] += cur["won"] and q["unseen_ref"]
            counts["distinct_proposals"] = len(kinds)
            values.append(dict(counts))
        table[name] = {"runs": values, "mean": {k: round(mean(v[k] for v in values), 3) for k in values[0]}}
    return {"cases": len(cohort), "unseen_goal": sum(q["unseen_goal"] for q in cohort), "arms": table}


def paired(rows, policy, arm, reference, repeats=3000):
    # Resample whole graph seeds and paired training seeds. Do not treat 5 forecasts as 5 questions.
    keys = P["seeds"]
    left = variants(arm)
    right = variants(reference)

    def hit(q, seq, i):
        return q["results"][policy][seq[i % len(seq)]]["won"]

    blocks = []
    for seed in sorted({q["seed"] for q in rows}):
        part = [q for q in rows if q["seed"] == seed]
        blocks.append(
            (len(part), [sum(hit(q, left, i) - hit(q, right, i) for q in part) for i in range(len(keys))])
        )
    rng = Random(20261214)
    estimates = []
    for _ in range(repeats):
        ids = rng.choices(range(len(keys)), k=len(keys))
        sample = rng.choices(blocks, k=len(blocks))
        estimates.append(
            100 * sum(sum(ds[i] for i in ids) for _, ds in sample) / (sum(n for n, _ in sample) * len(keys))
        )
    estimates.sort()
    return {
        "gap_pp": round(100 * sum(sum(ds) for _, ds in blocks) / (len(rows) * len(keys)), 3),
        "interval_pp": [round(estimates[int(p * repeats)], 3) for p in (0.025, 0.975)],
    }


def process(root, n, split, goals, forms, blocked, own_forms):
    path = root / ("scores-" + split) / n
    info = read(path / "manifest.json")
    pred = root / ("predictions-" + split)
    if (
        info["predictions"] != checksum(pred / "choices.jsonl")
        or read(pred / "manifest.json")["models"] != checksum(root / "models/manifest.json")
        or info["trials"] != checksum(path / "trials.jsonl")
        or info["verification"]["status"] != "passed"
        or info["verification"]["verifier"] != read(root / "graphs/plan.json")["verifier"]
        or info["verification"]["sha256"] != checksum(path / "proofs.mm")
    ):
        raise ValueError("model, predictions or proof set changed")
    forecast = {r["id"]: r["choices"] for r in records(pred / "choices.jsonl")}
    public = load_panel(root, n, split)
    meta = load_panel(root, n, split, True)
    records_out = []
    examples = []
    for q, obs, r in zip(meta, public, records(path / "trials.jsonl"), strict=True):
        uid = r["id"]
        state = obs["observation"]
        if (
            uid != q["problem"]
            or uid != obs["id"]
            or q["observation"] != state
            or uid in blocked
            or any(options != r["choices"][name] for name, options in forecast[uid].items())
            or any(spans(state, h) for options in forecast[uid].values() for h in options)
        ):
            raise ValueError("leakage or forecast mismatch")
        result = {
            "id": uid,
            "split": split,
            "family": n,
            "generator": q["generator"],
            "seed": q["seed"],
            "unseen_goal": q["goal"] not in goals,
            "results": {},
        }
        if split == "hard":
            if (
                auxiliary_key(state, q["hint"]) in blocked
                or r["direct"]["secondary_budget"]["won"] == q["robust"]
            ):
                raise ValueError("label leakage or inconsistent repeated search")
            result.update(
                hint=q["hint"], robust=q["robust"], unseen_ref=signature(state, q["hint"]) not in forms
            )
        for policy in ("primary", "secondary") if split == "main" else ("challenge",):
            scores = {name: outcome(r, policy, name) for name in ["direct", *r["choices"]]}
            for name, s in scores.items():
                if s["formula"]:
                    key = signature(state, s["formula"])
                    s["shape"] = digest(key)
                    if name not in CONTROLS:
                        s["seen_in_arm"] = key in own_forms[name.split("-")[0]]
            if policy == "challenge":
                for name in r["choices"]:
                    rank, formula = challenge_hit(r, name)
                    s = scores[name]
                    s.update(
                        rank=rank,
                        match4=q["hint"] in r["choices"][name],
                        novel=s["used"] and signature(state, s["formula"]) not in forms,
                    )
                    if rank == 1 and s["formula"] != formula:
                        raise ValueError("incorrect rank")
            for name, s in scores.items():
                if name in CONTROLS or not s["used"] or scores["direct"]["won"]:
                    continue
                examples.append(
                    {
                        "id": uid,
                        "split": split,
                        "policy": policy,
                        "family": n,
                        "model": name,
                        "observation": state,
                        "reference": result.get("hint"),
                        "proposal": s["formula"],
                        "novel": signature(state, s["formula"]) not in forms,
                        "other_wins": [c for c in CONTROLS if scores[c]["won"]],
                        "proof": r["trials"][policy][s["formula"]],
                    }
                )
            result["results"][policy] = scores
        records_out.append(result)
    return info, records_out, examples


def report(root, out):
    model_info = audit_train(root)
    pools = training()
    blocked = training_keys(pools)
    goals = {
        digest(signature(r["observation"], "|- " + r["observation"]["goal"]))
        for v in pools.values()
        for r in v
    }
    own_forms = {
        a: {signature(r["observation"], r["target"]["formula"]) for r in v} for a, v in pools.items()
    }
    forms = set().union(*own_forms.values())
    stats = {
        "plan": P,
        "models": model_info,
        "verification": {},
        "prior": read(root / "freeze/manifest.json")["blocked"],
    }
    rows = []
    examples = []
    public = []
    for split in ("main", "hard"):
        for n in FAMILIES:
            check, data, positive = process(root, n, split, goals, forms, blocked, own_forms)
            stats["verification"][split + "-" + n] = check
            rows.extend(data)
            examples.extend(positive)
            public.extend(dict(q, family=n, split=split) for q in load_panel(root, n, split))
    if len(set(q["id"] for q in rows)) != len(rows):
        raise ValueError("overlapping evaluation panels")
    for policy in ("primary", "secondary", "challenge"):
        cohort = [q for q in rows if policy in q["results"]]
        table = summarize(cohort, policy)
        table["by_family"] = {n: summarize([q for q in cohort if q["family"] == n], policy) for n in FAMILIES}
        if policy == "challenge":
            table["robust"] = sum(q["robust"] for q in cohort)
            table["unseen_ref"] = sum(q["unseen_ref"] for q in cohort)
            table["by_generator"] = {
                a: summarize([q for q in cohort if q["generator"] == a], policy)
                for a in ("balanced", "feedback")
                if any(q["generator"] == a for q in cohort)
            }
        table["paired"] = {
            a + "-" + b: paired(cohort, policy, a, b)
            for a, b in [
                ("feedback", "original"),
                ("feedback", "diverse"),
                ("diverse", "original"),
                ("feedback", "direct"),
                ("feedback", "copy"),
                ("feedback", "alignment"),
                ("diverse", "direct"),
                ("original", "direct"),
            ]
        }
        stats[policy] = table
        print(policy, len(cohort), {k: v["mean"]["wins"] for k, v in table["arms"].items()})
    out.mkdir(exist_ok=True, parents=True)
    write(out / "questions.jsonl", public)
    write(out / "ledger.jsonl", rows)
    write(out / "examples.jsonl", examples)
    stats["hashes"] = {
        name: checksum(out / name) for name in ("questions.jsonl", "ledger.jsonl", "examples.jsonl")
    }
    save(out / "results.json", stats)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    report(a.root, a.out)
