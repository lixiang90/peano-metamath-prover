"""Reconstruct each equality and verify the complete database, with no new axioms."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

from v3.depth.certificates import declarations
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records, write
from .generate import load, partition, question
from .library import attach, verify
from .proof import TYPES, compiler, submit
from .terms import group


def reference(root, tag):
    split = read(root / "data" / (tag + ".json"))["split"]
    if split not in ("dev", "test"):
        raise ValueError("expected evaluation data")
    rows = load(root / "data", tag)
    preds = []
    seen = set()
    for row in rows:
        q = question(row)
        signature = group(q.start)
        if (
            row["group"] != signature
            or partition(signature) != split
            or signature in seen
        ):
            raise ValueError("cross-split or repeated polynomial group")
        seen.add(signature)
        preds.append({"id": q.key(), "results": {"reference": {"path": row["path"]}}})
    return preds


def audit(root, run, exe, wsl=False, split=None):
    folder = root / "runs" / run
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "verified.json").exists():
        raise ValueError("do not overwrite verified runs")
    if split:
        if (folder / "plan.json").exists() or run != "reference_" + split:
            raise ValueError("use a new reference output")
        predictions = reference(root, split)
        plan = {
            "split": split,
            "methods": ["reference"],
            "limit": 95,
            "public": checksum(root / "data" / (split + ".public.jsonl")),
        }
        write(folder / "predictions.jsonl", predictions)
        plan["predictions"] = checksum(folder / "predictions.jsonl")
        save(folder / "plan.json", plan)
    else:
        plan = read(folder / "plan.json")
        split = plan["split"]
        predictions = records(folder / "predictions.jsonl")
    items = load(root / "data", split, visible=True)
    if (
        checksum(folder / "predictions.jsonl") != plan["predictions"]
        or checksum(root / "data" / (split + ".public.jsonl")) != plan["public"]
        or len({x["id"] for x in items}) != len(items)
    ):
        raise ValueError("prediction or public panel mismatch")
    cert = compiler()
    names, hits = set(), Counter()
    out = folder / "proofs.mm"
    with out.open("wb") as buffer:
        info = attach(root, buffer)
        if info["verifier"] != checksum(exe):
            raise ValueError("verifier changed from library check")
        digest = sha256()

        def append(s):
            data = s.encode("ascii")
            digest.update(data)
            buffer.write(data)

        append("\n$" + "{\n" + declarations(TYPES))
        for i, (item, answers) in enumerate(zip(items, predictions, strict=True), 1):
            q = question(item)
            if answers["id"] != q.key() or set(answers["results"]) != set(
                plan["methods"]
            ):
                raise ValueError("unpaired prediction or wrong methods")
            for method, result in answers["results"].items():
                path = result["path"]
                if "budget" in plan and not (
                    0 <= result["expanded"] <= plan["budget"]
                    and (path is None or len(path) <= result["expanded"])
                ):
                    raise ValueError("invalid cost")
                if "proof" in result:
                    raise ValueError("solver cannot issue certificates")
                if path is None:
                    continue
                if not isinstance(path, list) or any(type(x) is not int for x in path):
                    raise ValueError("invalid rewrite program")
                key = submit(cert, q, path, plan["limit"])
                fragment = cert.fragments.pop(key)
                if " $e " in fragment or " $a " in fragment or "$[" in fragment:
                    raise ValueError("extra conditions")
                if key not in names:
                    names.add(key)
                    append(fragment)
                result["proof"] = f"depth_rewrite_{q.key()}_{key}"
                hits[method] += 1
            if i % 512 == 0:
                print(i, dict(hits), flush=True)
        append("$}\n")
    result = verify(out, exe, wsl)
    if result["source"] != info["source"]:
        raise ValueError("changed PA+ source")
    write(folder / "outcomes.jsonl", predictions)
    result.update(
        programs=digest.hexdigest(),
        proofs=len(names),
        hits=hits,
        n=len(items),
        library=info["sha256"],
        outcomes=checksum(folder / "outcomes.jsonl"),
        plan=checksum(folder / "plan.json"),
    )
    save(folder / "verified.json", result)
    print(run, len(names), "verified", dict(hits), flush=True)


def approved(folder):
    record = read(folder / "verified.json")
    if record["verification"] != "passed":
        raise ValueError("Metamath check missing")
    files = {
        "proofs.mm": "sha256",
        "proofs.log": "log",
        "plan.json": "plan",
        "outcomes.jsonl": "outcomes",
    }
    if any(checksum(folder / k) != record[v] for k, v in files.items()):
        raise ValueError("changed certificate or outcomes")
    rows = records(folder / "outcomes.jsonl")
    tally = Counter(k for r in rows for k, v in r["results"].items() if v.get("proof"))
    if len(rows) != record["n"] or dict(tally) != record["hits"]:
        raise ValueError("inconsistent proof count")
    return rows


def manifest(root, dest, train="raw"):
    report = {"splits": {}, "certificates": {}}
    for tag in (train, "dev", "test"):
        info = read(root / "data" / (tag + ".json"))
        if info["sha256"] != checksum(root / "data" / (tag + ".jsonl")) or info[
            "manifest"
        ] != checksum(root / "graphs" / tag / "manifest.json"):
            raise ValueError("changed graph or data file")
        report["splits"][tag] = {
            **info,
            "generation": read(root / "graphs" / tag / "manifest.json")["stats"],
        }
        if tag == train:
            continue
        run = root / "runs" / ("reference_" + tag)
        status = read(run / "verified.json")
        if (
            len(approved(run)) != info["n"]
            or status["hits"]["reference"] != info["n"]
            or read(run / "plan.json")["public"] != info["public"]
        ):
            raise ValueError("missing reference proof")
        report["certificates"][tag] = status
    save(dest, report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("runs", nargs="*")
    p.add_argument("--manifest", type=Path)
    p.add_argument("--reference", action="store_true")
    p.add_argument("--metamath", type=Path)
    p.add_argument("--wsl", action="store_true")
    a = p.parse_args()
    if not a.runs and not a.manifest or a.runs and not a.metamath:
        p.error("provide runs with --metamath, or --manifest")
    for name in a.runs:
        if a.reference:
            audit(a.root, "reference_" + name, a.metamath, a.wsl, name)
        else:
            audit(a.root, name, a.metamath, a.wsl)
    if a.manifest:
        manifest(a.root, a.manifest)
