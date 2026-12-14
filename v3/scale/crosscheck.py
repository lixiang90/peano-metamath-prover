"""Run a second build of official Metamath on all scored tree certificates.

Always work on copies. Preserve both the initial logs and any automatic
replays, and insist on a clean first invocation of the second executable.
"""

import argparse
from pathlib import Path
from shutil import copyfile

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from v3.rewrites.library import verify

from .trial import HERE, fingerprint, jobs, load_lock


def sources(root, lock, repeats, examples):
    for job in jobs(lock["spec"]):
        for family in ("pa", "k2"):
            yield "test", root / "runs" / job["name"] / family
    if repeats:
        for entry in read(HERE / "repeated.json").values():
            for row in entry["runs"]:
                for family in ("pa", "k2"):
                    p = root / "runs" / row["name"] / family
                    if row["certificates"][family] != fingerprint(p / "verified.json"):
                        raise ValueError("different repeated certificate")
                    yield "repeat", p
    if examples:
        for name in ("casebook", "impact"):
            cases = sorted((root / name).glob("*/verified.json"))
            if not cases:
                raise ValueError("empty group")
            for path in cases:
                yield name, path.parent


def check_one(folder, target, first, exe, wsl):
    initial = read(folder / "verified.json")["verification"]
    file = folder / "proofs.mm"
    digest = checksum(file)
    if (
        first != initial["verifier"]
        or initial["sha256"] != digest
        or not initial["logs"][-1][2]
        or any(checksum(folder / f) != h for f, h, _ in initial["logs"])
    ):
        raise ValueError(f"changed initial verification: {folder}")
    if target.exists() or target.with_suffix(".log").exists():
        raise FileExistsError(target)
    copyfile(file, target)
    result = verify(target, exe, wsl)
    if result["sha256"] != digest or result["verifier"] == first:
        raise ValueError("need an independent binary on identical data")
    return dict(certificate=digest, initial=initial["logs"], second_log=result["log"])


def run(root, output, exe, wsl, report, repeats, examples):
    lock = load_lock(root, HERE / "frozen.json")
    if lock["verifier"] == checksum(exe):
        raise ValueError("choose another build")
    output.mkdir(parents=True, exist_ok=False)
    rows = {}
    counts = {}
    for group, folder in sources(root, lock, repeats, examples):
        key = folder.relative_to(root).as_posix()
        record = check_one(
            folder, output / (key.replace("/", "_") + ".mm"), lock["verifier"], exe, wsl
        )
        if key in rows:
            raise ValueError("duplicate certificate path")
        rows[key] = record
        counts[group] = counts.get(group, 0) + 1
        if len(rows) % 10 == 0:
            print("verified", len(rows), group, flush=True)
    save(
        report,
        dict(
            lock=fingerprint(HERE / "frozen.json"),
            initial_verifier=lock["verifier"],
            second_verifier=checksum(exe),
            initial_retries=[k for k, v in rows.items() if len(v["initial"]) > 1],
            counts=counts,
            verified=len(rows),
            files=rows,
        ),
    )
    print(counts, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--metamath", required=True, type=Path)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--repeats", action="store_true")
    p.add_argument("--examples", action="store_true")
    p.add_argument("--report", type=Path, required=True)
    a = p.parse_args()
    run(a.root, a.out, a.metamath, a.wsl, a.report, a.repeats, a.examples)
