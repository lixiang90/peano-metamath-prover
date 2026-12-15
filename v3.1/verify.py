"""Run the official Metamath executable on the *whole* PA+ database.

Run from the repository root. The executable and source are local. A report
identifies exact file hashes, but does not itself certify the translation.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time


def digest(path):
    with path.open("rb") as f:
        return (
            hashlib.file_digest(f, "sha256").hexdigest()
            if hasattr(hashlib, "file_digest")
            else hashlib.sha256(f.read()).hexdigest()
        )


def posix(path, wsl):
    if wsl:
        return f"/mnt/{path.drive[0].lower()}/" + "/".join(path.parts[1:])
    return path.as_posix()


def verify(path, exe, wsl=False, timeout=300):
    folder = Path(__file__).resolve().parents[1]
    source = folder / "formal"
    path = Path(path).resolve(strict=True)
    exe = Path(exe).resolve(strict=True)
    if (
        path.suffix != ".mm"
        or path.parent == source
        or any(s in str(path) for s in ('"', "\n", "\r"))
    ):
        raise ValueError("invalid proof file")
    if wsl and os.name != "nt":
        raise ValueError("--wsl is only for Windows")

    def hashes():
        return {
            p.name: digest(p) for p in (path, exe, *sorted(source.glob("peano*.mm")))
        }

    before = hashes()
    data = path.read_bytes()
    prefix = b"$[ peano-pa-plus.mm $]\n"
    if not data.startswith(prefix) or any(
        s in data[len(prefix) :] for s in (b"$a", b"$e", b"$[", b"?", b"$(", b"$c")
    ):
        raise ValueError("unexpected directive in PA+ extension")
    claims = re.findall(rb"^([a-zA-Z0-9_]+) \$p \|- (.+?) \$= ", data, re.M)
    if (
        not claims
        or len(claims) != data.count(b"$p")
        or len({label for label, _ in claims}) != len(claims)
    ):
        raise ValueError("expected distinct proved assertions")
    run = (["wsl.exe", "-d", "Ubuntu", "--exec"] if wsl else []) + [posix(exe, wsl)]
    commands = f'set scroll continuous\nread "{posix(path, wsl)}"\nverify proof *\nexit\n'.encode(
        "ascii"
    )
    started = time.perf_counter()
    result = subprocess.run(
        run, input=commands, capture_output=True, cwd=source, timeout=timeout
    )
    elapsed = time.perf_counter() - started
    log = result.stdout + result.stderr
    logpath = path.with_suffix(".log")
    archived = Path(__file__).resolve().parent / "evidence" in path.parents
    if not archived:
        logpath.write_bytes(log)
    if (
        result.returncode
        or b"?Error" in log
        or b"?Warning" in log
        or b"All proofs in the database were verified" not in log
        or before != hashes()
    ):
        raise ValueError(f"proof did not verify: {path}\n{log[-1200:]!r}")
    summary = dict(
        verification="passed",
        hashes=before,
        log=hashlib.sha256(log).hexdigest(),
        count=len(claims),
        last_label=claims[-1][0].decode(),
        last_statement=claims[-1][1].decode(),
        verification_s=round(elapsed, 4),
    )
    if not archived:
        path.with_suffix(".verified.json").write_text(
            json.dumps(summary, indent=2) + "\n", "utf-8"
        )
    print(
        path.name,
        len(claims),
        "proofs verified",
        summary["last_label"],
        summary["hashes"][path.name],
    )
    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--metamath", type=Path)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--timeout", type=int, default=300)
    a = p.parse_args()
    exe = a.metamath or Path(
        "outputs/v3-scale-1214/mm64" if a.wsl else "outputs/tools/metamath/metamath.exe"
    )
    for file in a.files:
        verify(file, exe, a.wsl, a.timeout)
