"""Compare two complete generation runs and recheck each original certificate serially."""

import argparse
import subprocess
from pathlib import Path
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum


def compare(first, second, exe, dest):
    plan = read(first / "plan.json")
    if plan != read(second / "plan.json") or checksum(exe) != plan["verifier"]:
        raise ValueError("settings or verifier changed")
    passed = b"All proofs in the database were verified"
    results = []
    for family in plan["families"]:
        for arm in plan["arms"]:
            for s in plan["seeds"]:
                rel = Path(family) / arm / str(s)
                path = first / rel
                fingerprint = checksum(path / "generated.mm")
                if fingerprint != checksum(second / rel / "generated.mm"):
                    raise ValueError(f"different proof file at {rel}")
                before = (path / "metamath.log").read_bytes()
                after = (second / rel / "metamath.log").read_bytes()
                if passed not in after or b"?Error" in after:
                    raise ValueError(f"unverified repeat {rel}")
                p = subprocess.run(
                    [str(exe.resolve())],
                    cwd=path,
                    capture_output=True,
                    timeout=120,
                    input=b"read generated.mm\nverify proof *\nexit\n",
                )
                log = p.stdout + p.stderr
                initial = passed in before and b"?Error" not in before
                replay = p.returncode == 0 and passed in log and b"?Error" not in log
                results.append(
                    {
                        "path": rel.as_posix(),
                        "sha256": fingerprint,
                        "identical": True,
                        "initial": initial,
                        "second": True,
                        "replay": replay,
                        "prior_errors": [
                            line
                            for line in before.decode(errors="replace").splitlines()
                            if "?Error" in line or "at proof step" in line
                        ],
                    }
                )
    save(dest, {"verifier": plan["verifier"], "batches": results})
    print(
        len(results),
        "identical",
        sum(r["initial"] for r in results),
        "initially verified",
        sum(r["replay"] for r in results),
        "verified serially",
    )
    if not all(r["replay"] for r in results):
        raise ValueError("serial replay failed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "dest"):
        p.add_argument(name, type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    a = p.parse_args()
    compare(a.first, a.second, a.metamath, a.dest)
