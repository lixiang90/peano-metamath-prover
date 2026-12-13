"""Release compact audited evidence. Keep evaluation answers separate from training."""

import argparse
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
from shutil import copyfile
from statistics import mean
from zipfile import ZIP_DEFLATED, ZipFile

from v3.generic.study import save
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key, spans
from v3.reuse.assets import checksum, records, write
from .algebra import ARITHMETIC
from .data import PILOT, examples, panels
from .evaluate import summarize
from .formula import extra
from .next_round import snapshot


def directed(folder):
    check = read(folder / "results.json")
    if checksum(folder / "evidence.jsonl") != check["evidence"]:
        raise ValueError("changed branch evidence")
    for r in records(folder / "evidence.jsonl"):
        if not r["usable"]:
            continue
        ind = r["kind"] == "induct"
        item = r["evidence"] if ind else r["evidence"][1]
        label = r["answer"][0] if ind else "3"
        branch = item["branches"][label] if ind else item
        proof = folder / item["id"] / label / "fragment.mm"
        if branch["verification"] != "passed" or checksum(proof) != branch["fragment_sha256"]:
            raise ValueError("unverified branch")
        variables = {}

        def encode(words):
            return " ".join(
                variables.setdefault(t, f"v{len(variables)}") if t in ("x0", "x1", "x2") else t
                for t in words.split()
            )

        obs = {
            "goal": encode(item["goal"]),
            "premises": [],
            "proved_intermediates": [],
            "variable_types": dict.fromkeys(variables.values(), "var"),
            "disjoints": [] if ind else sorted(sorted((variables[x], variables["x2"])) for x in ("x0", "x1")),
        }
        target = (
            {"op": "INDUCT", "variable": variables[label]}
            if ind
            else {"op": "WITNESS", "term": encode(r["answer"])}
        )
        yield {
            "task": r["kind"],
            "observation": obs,
            "target": target,
            "metadata": {
                "id": auxiliary_key(obs, obs["goal"]),
                "case": item["id"],
                "fragment": branch["fragment_sha256"],
                "origin": "directed",
            },
        }


def pair(rows, reference, arm):
    stats = summarize(rows, reference)[arm]
    a, b = stats["gains"], stats["losses"]
    p = 2 * sum(comb(a + b, i) for i in range(min(a, b) + 1)) / 2 ** (a + b)
    return {"gains": a, "losses": b, "paired_p": round(min(1.0, p), 9)}


def analyze(root, split, train_shapes):
    folder = root / split
    summary = read(folder / "scores.json")
    check = summary["verification"]
    if (
        check["status"] != "passed"
        or checksum(folder / "proofs.mm") != check["sha256"]
        or any(checksum(folder / (s + ".jsonl")) != summary[s] for s in ("rows", "predictions"))
    ):
        raise ValueError("unverified or edited scores")
    rows = records(folder / "rows.jsonl")
    predictions = records(folder / "predictions.jsonl")
    table = defaultdict(dict)
    for r in rows:
        if (
            r["arm"] in table[r["id"]]
            or r["expanded"] > 24
            or r["work"] > 16000
            or bool(r["proof"]) != r["won"]
        ):
            raise ValueError("duplicate or invalid result")
        table[r["id"]][r["arm"]] = r
    if summarize(rows, "full") != summary["against_full"]:
        raise ValueError("inconsistent totals")
    if split == "confirm":
        qs = records(folder / "questions.jsonl")
    else:
        qs = [r for _, r in panels(root, summary["split"])]
    if len(qs) != len(table):
        raise ValueError("incomplete panel")
    ledger = []
    counts = Counter()
    arithmetic = defaultdict(Counter)
    for q, p in zip(qs, predictions, strict=True):
        uid = q["id"]
        obs = q["observation"]
        results = table[uid]
        if uid != p["id"] or uid != auxiliary_key(obs, obs["goal"]) or set(results) != set(p["options"]):
            raise ValueError("wrong question")
        choice = p["options"]["gate"]
        branch = "full" if choice == "all" else "visible"
        if choice != p["options"][branch] or results["gate"]["proof"] != results[branch]["proof"]:
            raise ValueError("routing is inconsistent with public decision")
        counts["chose_visible"] += branch == "visible"
        counts["oracle"] += results["full"]["won"] or results["visible"]["won"]
        if "grown" in results:
            counts["uses_promoted"] += any(k.startswith("rl-r2-") for k in results["grown"]["used"])
        if "grown_retrieved4" in results:
            counts["shortlisted_new"] += any(i > 32 for i in p["options"]["grown_retrieved4"])
        record = {
            "id": uid,
            "panel": split,
            "source": p["source"],
            "route": branch,
            "won": sorted(k for k, r in results.items() if r["won"]),
            "work": {k: results[k]["work"] for k in ("gate", "head", "full")},
        }
        for key, fields in (("goal", [obs["goal"]]), ("any", [obs["goal"], *obs["premises"]])):
            if any(ARITHMETIC.intersection(text.split()) for text in fields):
                arithmetic[key].update(["cases", *record["won"]])
        if p["proposal"]:
            t = p["proposal"]["formula"]
            novel = bool(t and not spans(obs, t))
            counts["non_span"] += novel
            if novel and results["formula"].get("consumed"):
                counts["non_span_used"] += 1
                counts["non_span_gain"] += not results["full"]["won"]
                counts["non_span_exclusive"] += len(record["won"]) == 1
                record["example"] = {"observation": obs, "formula": t, "proof": results["formula"]["proof"]}
        ledger.append(record)
    pairs = [
        ("gate", "full"),
        ("gate", "head"),
        ("retrieved4", "frequent4"),
        ("grown", "full"),
        ("gate", "consequent"),
        ("gate_6139", "head"),
        ("gate_6143", "head"),
        ("retrieved1", "frequent1"),
        ("gated_formula", "gated_copy"),
    ]
    stats = {
        "verification": check,
        "checkpoint": summary["checkpoint"],
        "counts": counts,
        "against_full": summary["against_full"],
        "network_ms": summary["mean_network_ms"],
        "by_source": {
            s: {arm: r["wins"] for arm, r in group.items()} for s, group in summary["by_source"].items()
        },
        "paired": {a + "_vs_" + b: pair(rows, b, a) for a, b in pairs if a in results and b in results},
    }
    if split == "confirm":
        private = {r["id"]: r for r in records(folder / "private.jsonl")}
        for k, group in (
            ("shape", lambda q: "seen" if q["shape"] in train_shapes else "unseen"),
            ("mode", lambda q: q["mode"]),
            ("depth", lambda q: "3-4" if q["depth"] < 5 else "5+"),
        ):
            groups = defaultdict(Counter)
            for r in ledger:
                value = group(private[r["id"]])
                r[k] = value
                groups[value].update(["cases", *r["won"]])
            stats["by_" + k] = groups
    if "decoder" in summary:
        stats["decoder"] = summary["decoder"]
        stats["formula_ms"] = round(mean(q["proposal"]["us"] for q in predictions) / 1000, 3)
    stats["arithmetic_tokens"] = arithmetic
    return stats, ledger


def report(root, dest):
    dest.mkdir(parents=True, exist_ok=False)
    rows, bank, counts = examples(root)
    additions = list(extra(root, rows))
    main = [r for r in rows if r["metadata"]["evidence"] != "reference"]
    weak = [r for r in rows if r["metadata"]["evidence"] == "reference"] + additions
    diagnostics = list(directed(root / "math")) + list(directed(root / "first"))
    positions = Counter(r["target"]["variable"] for r in diagnostics if r["task"] == "induct")
    if len(set(r["metadata"]["id"] for r in diagnostics)) != len(diagnostics) or len(positions) < 2:
        raise ValueError("duplicate diagnostic or constant induction choice after variable normalization")
    learner = {r["metadata"]["id"] for r in main + weak + diagnostics}
    for r in main + weak:
        text = r["target"].get("formula", r.get("proposal"))
        if text:
            learner.add(auxiliary_key(r["observation"], text))
    release = read(root / "release" / "manifest.json")
    types = Counter()
    for r in records(root / "release" / "train.jsonl"):
        if r["metadata"]["origin"] == "generic":
            key = r["task"]
            if key == "have":
                key = "span" if r["target"]["spans"] else "non_span"
            types[key] += 1
    shapes = {r["shape"] for path in (PILOT, root / "release") for r in records(path / "review.jsonl")}
    result = {
        "sampling": release["cohorts"],
        "effective": types,
        "study": release["diagnostics"]["train"],
        "training": counts,
        "extra": len(additions),
        "math": read(root / "math" / "results.json"),
        "first": read(root / "first" / "results.json"),
        "induction_positions": positions,
        "arithmetic": read(root / "algebra" / "results.json"),
        "next": read(root / "next" / "results.json"),
    }
    previous = records(root / "val" / "predictions.jsonl")
    for old, new in zip(previous, records(root / "val2" / "predictions.jsonl"), strict=True):
        if old["id"] != new["id"] or not old["options"].items() <= new["options"].items():
            raise ValueError("decoder changed original decisions")
    ledger = []
    for name in ("val2", "test", "confirm"):
        result[name], cases = analyze(root, name, shapes)
        if any(q["id"] in learner for q in cases):
            raise ValueError("training or evaluation collision")
        learner.update(r["id"] for r in cases)
        ledger.extend(cases)
    for name, records_out in (
        ("train", main),
        ("warmup", weak),
        ("directed", diagnostics),
        ("ledger", ledger),
    ):
        write(dest / (name + ".jsonl"), records_out)
    save(dest / "catalog.json", bank)
    for path in (
        "algebra/extension.mm",
        "promote/results.json",
        "promote/k2/manifest.json",
        "promote/k2/proofs.mm",
    ):
        out = dest / path
        out.parent.mkdir(exist_ok=True, parents=True)
        copyfile(root / path, out)
    snapshot(dest / "promote" / "k2")
    for path in dest.rglob("*.json"):
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
    result["files"] = {
        p.relative_to(dest).as_posix(): checksum(p) for p in sorted(dest.rglob("*")) if p.is_file()
    }
    save(dest / "summary.json", result)
    print("primary", len(main), "weak", len(weak), "directed", len(diagnostics), "audit", len(ledger))


def pack(root, dest):
    with ZipFile(root / "round2.zip", "x", compression=ZIP_DEFLATED) as z:
        for path in sorted(dest.rglob("*")):
            if path.is_file():
                z.write(path, "results/" + path.relative_to(dest).as_posix())
        for path in sorted(Path(__file__).parent.iterdir()):
            if path.suffix in {".py", ".md", ".json", ".jsonl"}:
                z.write(path, "rounds/" + path.name)
        for d in (
            "fit",
            "decoder",
            "test",
            "confirm",
            "val",
            "val2",
            "promote",
            "release",
            "measured",
            "control",
            "frozen",
            "next",
            "fresh",
            "raw",
            "math",
            "first",
            "algebra",
            "replay",
            "replay33",
            "replay_formula",
        ):
            for path in sorted((root / d).rglob("*")):
                if not path.is_file() or (d in ("math", "first") and path.suffix not in {".json", ".jsonl"}):
                    continue
                if d == "algebra" and path.name == "proofs.mm":
                    continue
                z.write(path, path.relative_to(root).as_posix())
    with ZipFile(root / "round2.zip") as z:
        if z.testzip() is not None:
            raise ValueError("corrupt experiment archive")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--pack-only", action="store_true")
    a = p.parse_args()
    (pack if a.pack_only else report)(a.root, a.dest)
