"""Fixed training views and public test roots. No fitted model or solver outcomes in the main sample."""

import argparse
from collections import Counter
from pathlib import Path
from random import Random

from metamath_generator.token_mm import TokenDatabase
from v3.bridges.cases import cohort
from v3.bridges.report import audit, controls
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.growth.history import collect_panel
from v3.growth.policy import canonical
from v3.growth.samples import protected, select
from v3.pipeline.dataset import auxiliary_key, spans
from v3.pipeline.freeze import statement
from v3.reuse.assets import checksum, records, write

HERE = Path(__file__).parent
GROWTH = HERE.parent / "growth"
ROUND = HERE.parent / "rounds/results"
PLAN = read(HERE / "plan.json")
FAMILIES = ("pa", "k2")


def training():
    evidence = records(GROWTH / "evidence.jsonl")
    summary = read(GROWTH / "sample_summary.json")
    if checksum(GROWTH / "evidence.jsonl") != summary["source"]:
        raise ValueError("changed evidence")
    pools = {}
    for arm, method in (("original", "balanced"), ("feedback", "feedback")):
        source, _ = select(evidence, protected(), method)
        pools[arm] = [
            {
                "task": "have",
                "observation": q["observation"],
                "target": {"op": "HAVE", "formula": q["hint"], "spans": []},
                "metadata": {"id": q["problem"], "evidence": "rescue", "weight": 1.0},
            }
            for q in source
        ]
    for name, tag in (("train", "feedback"), ("diverse", "diverse")):
        path = GROWTH / (name + ".jsonl")
        if checksum(path) != summary[name]["sha256"]:
            raise ValueError("changed growth data")
        rows = records(path)
        pairs = {q["metadata"]["id"]: (q["observation"], q["target"]) for q in pools["feedback"]}
        if not all(pairs[q["metadata"]["id"]] == (q["observation"], q["target"]) for q in rows):
            raise ValueError("growth archive mismatch")
        pools[tag] = rows
    if checksum(ROUND / "train.jsonl") != read(ROUND / "summary.json")["files"]["train.jsonl"]:
        raise ValueError("changed previous training data")
    pools["legacy"] = [r for r in records(ROUND / "train.jsonl") if r["task"] == "have"]
    if list(pools) != PLAN["data"]:
        raise ValueError("wrong comparison")
    for arm, rows in pools.items():
        for r in rows:
            obs, t = r["observation"], r["target"]
            if spans(obs, t["formula"]) != t["spans"]:
                raise ValueError("invalid copy label")
            if arm != "legacy" and (t["spans"] or auxiliary_key(obs, obs["goal"]) != r["metadata"]["id"]):
                raise ValueError("changed training root")
            # Uniform exposure and loss per example in all four arms.
            r["metadata"] = {
                "id": r["metadata"]["id"],
                "evidence": "rescue" if arm != "legacy" else "legacy",
                "weight": 1.0,
            }
    return pools


def training_keys(pools):
    blocked = set()
    for rows in pools.values():
        for r in rows:
            obs = r["observation"]
            blocked.update(
                (
                    r["metadata"]["id"],
                    auxiliary_key(obs, obs["goal"]),
                    auxiliary_key(obs, r["target"]["formula"]),
                )
            )
    for name in ("train", "warmup"):
        for r in records(ROUND / (name + ".jsonl")):
            obs = r["observation"]
            blocked.add(r["metadata"]["id"])
            claim = r["target"].get("formula", r.get("proposal"))
            if claim:
                blocked.add(auxiliary_key(obs, claim))
    return blocked


def signature(obs, words):
    return canonical(words.split(), obs["variable_types"])


def exclude(outputs, pools):
    history = set(read(outputs / "v3-growth-history.json")["problems"]) | protected()
    for stage in ("pilot", "holdout", "repeat"):
        history.update(collect_panel(outputs / ("v3-growth-" + stage)))
    return history | training_keys(pools)


def graphs(root):
    folder = root / "graphs"
    plan = read(folder / "plan.json")
    if (
        plan["seeds"] != PLAN["eval_graph_seeds"]
        or plan["families"] != list(FAMILIES)
        or list(plan["arms"]) != ["balanced", "feedback"]
        or plan["credit"] != checksum(GROWTH / "rates.json")
    ):
        raise ValueError("unexpected test distribution")
    return folder, plan


def publish(dest, items):
    # Only these two fields cross into inference.
    write(dest.with_suffix(".jsonl"), [{"id": r["problem"], "observation": r["observation"]} for r in items])
    write(dest.with_suffix(".private.jsonl"), items)
    return {k: checksum(dest.with_suffix(k)) for k in (".jsonl", ".private.jsonl")}


def freeze_main(root, outputs):
    folder, plan = graphs(root)
    pools = training()
    blocked = exclude(outputs, pools)
    dest = root / "freeze"
    dest.mkdir(exist_ok=False)
    info = {
        "blocked": len(blocked),
        "plan": checksum(HERE / "plan.json"),
        "graphs": checksum(folder / "plan.json"),
        "train": {},
        "main": {},
    }
    for a, rows in pools.items():
        p = dest / (a + ".jsonl")
        write(p, rows)
        info["train"][a] = {
            "rows": len(rows),
            "sha256": checksum(p),
            "copies": sum(bool(r["target"]["spans"]) for r in rows),
        }
    save(dest / "blocked.json", sorted(blocked))
    info["blocked_hash"] = checksum(dest / "blocked.json")
    rng = Random(PLAN["sampling_seed"])
    seen = set()
    for n in FAMILIES:
        # No search files or reference hints determine eligibility or sampling probabilities.
        rows, _ = cohort(folder / n, "balanced", plan)
        available = {}
        for q in rows:
            if q["problem"] not in blocked and q["problem"] not in seen:
                available.setdefault(q["problem"], q)
        chosen = rng.sample(list(available.values()), PLAN["main_per_library"])
        seen.update(q["problem"] for q in chosen)
        for seed in plan["seeds"]:
            group = [q for q in chosen if q["seed"] == seed]
            if not group:
                continue
            db = TokenDatabase.from_file(folder / n / "balanced" / str(seed) / "generated.mm")
            for q in group:
                claim = db.assertions[q["id"]]
                if public_key(claim) != q["problem"]:
                    raise ValueError("generation mismatch")
                q["observation"] = statement(claim)[0]
                q["generator"] = "balanced"
        info["main"][n] = {**publish(dest / (n + "-main"), chosen), "available": len(available)}
        print(n, "main", len(chosen), "of", len(available), flush=True)
    save(dest / "manifest.json", info)


def freeze_hard(root):
    folder, plan = graphs(root)
    dest = root / "freeze"
    manifest = read(dest / "manifest.json")
    if checksum(dest / "blocked.json") != manifest["blocked_hash"]:
        raise ValueError("block list changed")
    blocked = set(read(dest / "blocked.json"))
    used = {q["id"] for n in FAMILIES for q in records(dest / (n + "-main.jsonl"))}
    seen = used.copy()
    labels = training_keys(training())
    info = {}
    for n in FAMILIES:
        checks, trials = audit(folder / n, "expanded", plan)
        ctrl, auto = controls(folder / n, plan, trials)
        accepted = []
        for arm in ("balanced", "feedback"):
            _, cases = cohort(folder / n, arm, plan)
            for q in cases:
                k = q["key"]
                if (
                    q["problem"] in blocked
                    or q["problem"] in seen
                    or not trials[k]["strict"]
                    or auto[k]["solved"]
                ):
                    continue
                if auxiliary_key(q["observation"], q["hint"]) in labels | used:
                    continue
                seen.add(q["problem"])
                accepted.append(
                    dict(q, generator=arm, reference=trials[k]["reference"], robust=trials[k]["robust"])
                )
        mix = Counter(r["generator"] for r in accepted)
        info[n] = {
            **publish(dest / (n + "-hard"), accepted),
            "sources": mix,
            "search": checks,
            "control": ctrl,
        }
        print(n, "challenge", len(accepted), mix)
    save(dest / "challenge.json", info)


def load_panel(root, family, split, private=False):
    dest = root / "freeze"
    manifest = read(dest / "manifest.json")
    if manifest["plan"] != checksum(HERE / "plan.json") or manifest["graphs"] != checksum(
        root / "graphs/plan.json"
    ):
        raise ValueError("changed experiment plan")
    hashes = manifest["main"] if split == "main" else read(dest / "challenge.json")
    suffix = ".private.jsonl" if private else ".jsonl"
    file = dest / (family + "-" + split + suffix)
    if checksum(file) != hashes[family][suffix]:
        raise ValueError("changed evaluation rows")
    rows = records(file)
    if not private and any(
        set(r) != {"id", "observation"}
        or r["observation"]["proved_intermediates"]
        or auxiliary_key(r["observation"], r["observation"]["goal"]) != r["id"]
        for r in rows
    ):
        raise ValueError("private information or invalid test root")
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--outputs", type=Path, default=Path("outputs"))
    p.add_argument("--hard", action="store_true")
    a = p.parse_args()
    if a.hard:
        freeze_hard(a.root)
    else:
        freeze_main(a.root, a.outputs)
