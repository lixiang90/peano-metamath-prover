"""Export local, independently readable ZIPs without training shards or executables.

Keep the evaluation answers out of the inference archive. Evidence archives
preserve complete .mm files (even when multiple files embed the same library)
so the unmodified verifier can check any one database in isolation.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from v3.generic.transfer import read
from v3.reuse.assets import checksum
from .trial import jobs, load_lock, validate_plan

HERE = Path(__file__).parent
LOCKS = (
    "scale/frozen",
    "rewrites/frozen",
    "rewrites/minimum_lock",
    "rewrites/practice_lock",
    "rewrites/root_lock",
    "rewrites/longer_lock",
    "rewrites/extend_lock",
    "rewrites/effort_lock",
)
BLOCK = 2**20


def add_checked(files, path, digest=None):
    if not path.is_file():
        raise FileNotFoundError(path)
    old = files.get(path)
    if old and digest and digest != old:
        raise ValueError(f"different digests for {path}")
    files[path] = old or digest


def inference(root, base, lock, files):
    for role, name in lock["spec"]["weights"].items():
        weight = base / "models" / (name + ".pt")
        add_checked(files, weight, lock["weights"][role]["sha256"])
        add_checked(files, weight.parent / "results.json", lock["weights"][role]["run"])
    for split, rec in lock["inputs"].items():
        add_checked(files, base / "data" / (split + ".json"), rec["manifest"])
        add_checked(files, base / "data" / (split + ".public.jsonl"), rec["public"])
    if base == root:
        for path in ("plan.json", "manifest.json"):
            add_checked(files, root / "warm" / path)
        for family in ("k2", "pa"):
            for path in ("manifest.json", "rules.mm", "metamath.log"):
                add_checked(files, root / "warm" / family / path)
    else:
        add_checked(files, base / "library.mm", lock["library"])
        add_checked(files, base / "library.log")
        add_checked(files, base / "library.json")


def database(files, folder, case=False):
    name = "exhibits" if case else "proofs"
    meta = folder / ("exhibits.json" if case else "verified.json")
    status = read(meta)
    record = status.get("verified", status.get("verification"))
    if record == "passed":
        record = status
    add_checked(files, meta)
    add_checked(files, folder / (name + ".mm"), record["sha256"])
    if "logs" in record:
        if not record["logs"][-1][2]:
            raise ValueError("incomplete verification")
        for log, digest, _ in record["logs"]:
            add_checked(files, folder / log, digest)
    else:
        if record["verification"] != "passed":
            raise ValueError("unverified database")
        add_checked(files, folder / (name + ".log"), record["log"])
    if "outcomes" in status:
        add_checked(files, folder / "outcomes.jsonl", status["outcomes"])


def evidence(root, base, lock, files):
    for split, rec in lock["inputs"].items():
        # The higher-budget rerun uses the identical extendedTest reference.
        if "references" in rec and lock["spec"]["prefix"] != "effort":
            add_checked(files, base / "data" / (split + ".jsonl"), rec["references"])
    if base == root:
        audit = root / "overlapInstances.json"
        add_checked(files, audit, lock["spec"]["audit"])
        info = read(audit)
        add_checked(files, audit.with_suffix(".jsonl"), info["labels"])
        for tag in info["training"]:
            add_checked(files, root / "data" / (tag + ".json"))
        for split in ("noiseTest", "sideTest"):
            path = root / "controls" / split
            add_checked(files, path / "added.jsonl")
            for family, data in read(root / "data" / (split + ".json"))[
                "verification"
            ].items():
                add_checked(files, path / family / "proofs.mm", data["sha256"])
                for log, digest, _ in data["logs"]:
                    add_checked(files, path / family / log, digest)
    for job in jobs(lock["spec"]):
        plan = validate_plan(base, lock, job)
        folder = base / "runs" / job["name"]
        add_checked(files, folder / "plan.json")
        if job["kind"] != "baseline":
            add_checked(files, folder / "predictions.jsonl", plan["predictions"])
        if base == root:
            for family in ("pa", "k2"):
                database(files, folder / family)
        else:
            database(files, folder)


def collect(root, kind, locks):
    files = {}
    if kind == "examples":
        for run in ("demo_infix", "demo_replay55", "demo_long124", "demo_root82"):
            folder = root / "ring" / "runs" / run
            if (folder / "explanation.json").exists():
                database(files, folder)
                for filename in ("explanation.json", "plan.json", "predictions.jsonl"):
                    add_checked(files, folder / filename)
                for suffix in (".json", ".public.jsonl"):
                    add_checked(files, root / "ring" / "data" / (run + suffix))
        for group in ("casebook", "impact"):
            folders = sorted((root / group).glob("*/verified.json"))
            if not folders:
                raise ValueError("no checked examples")
            for item in folders:
                database(files, item.parent)
        for name in ("hard", "hardPractice", "hardRoots", "hardLonger", "hardExtended"):
            p = root / "ring" / name
            if name in ("hard", "hardPractice") or (p / "exhibits.json").exists():
                database(files, p, True)
        for name in ("binary23", "packed_power_13", "packed_product_12"):
            database(files, root / "ring" / name)
        for folder in sorted((root / "ring").glob("mixed_power_*/verified.json")):
            database(files, folder.parent)
    else:
        for key in locks:
            base = root if key.startswith("scale/") else root / "ring"
            lock = load_lock(base, HERE.parent / (key + ".json"))
            if kind == "models":
                inference(root, base, lock, files)
            else:
                evidence(root, base, lock, files)
    return files


def digest_stream(src, dest=None):
    h = sha256()
    while data := src.read(BLOCK):
        if dest is not None:
            dest.write(data)
        h.update(data)
    return h.hexdigest()


def verify(path, receipt):
    if receipt["sha256"] != checksum(path):
        raise ValueError("archive bytes do not match receipt")
    with ZipFile(path) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != set(receipt["files"]):
            raise ValueError("wrong ZIP contents")
        for name, digest in receipt["files"].items():
            with z.open(name) as src:
                if digest_stream(src) != digest:
                    raise ValueError("wrong member " + name)
    print("checked", path.name, len(names), "files", path.stat().st_size, flush=True)


def export(root, path, files):
    names = {}
    for file, digest in files.items():
        name = file.resolve().relative_to(root.resolve()).as_posix()
        if name in names or file.suffix not in {
            ".mm",
            ".json",
            ".log",
            ".jsonl",
            ".pt",
        }:
            raise ValueError("unexpected archive item")
        names[name] = file, digest
    if not names:
        raise ValueError("empty archive")
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix(".partial")
    manifest = path.with_suffix(".json")
    if path.exists() or manifest.exists():
        raise FileExistsError(path)
    receipt = dict(files={}, bytes=0)
    with ZipFile(tmp, "x", ZIP_DEFLATED, compresslevel=1) as z:
        for name, (file, digest) in sorted(names.items()):
            with file.open("rb") as src, z.open(name, "w", force_zip64=True) as dest:
                measured = digest_stream(src, dest)
            if digest and measured != digest:
                raise ValueError("changed input " + name)
            receipt["files"][name] = measured
            receipt["bytes"] += file.stat().st_size
            if len(receipt["files"]) % 100 == 0:
                print("written", len(receipt["files"]), "/", len(names), flush=True)
    receipt["sha256"] = checksum(tmp)
    receipt["compressed"] = tmp.stat().st_size
    verify(tmp, receipt)
    tmp.rename(path)
    manifest.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("kind", choices=["models", "evidence", "examples", "verify"])
    p.add_argument("output", type=Path)
    p.add_argument("--locks", nargs="+", choices=LOCKS, default=LOCKS)
    a = p.parse_args()
    if a.kind == "verify":
        verify(a.output, read(a.output.with_suffix(".json")))
    else:
        selected = collect(a.root, a.kind, a.locks)
        print(
            "selected",
            len(selected),
            sum(f.stat().st_size for f in selected),
            flush=True,
        )
        export(a.root, a.output, selected)
