"""Check uncompressed experiments with the installed official Metamath executable."""

import argparse
from pathlib import Path
import re
import subprocess
from metamath_generator.token_mm import TokenDatabase
from .records import EXE, checksum, write, read, check_time


def verify(file, exe=EXE, timeout=150):
    file = Path(file).resolve(strict=True)
    exe = Path(exe).resolve(strict=True)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.mm", file.name):
        raise ValueError("unsafe certificate name")
    before = checksum(file)
    data = TokenDatabase.from_file(file)
    result = subprocess.run(
        [str(exe)],
        cwd=file.parent,
        capture_output=True,
        timeout=timeout,
        input=f"set scroll continuous\nread {file.name}\nverify proof *\nexit\n".encode("ascii"),
    )
    log = result.stdout + result.stderr
    logfile = file.with_suffix(".log")
    logfile.write_bytes(log)
    if (
        before != checksum(file)
        or result.returncode
        or b"?Error" in log
        or b"All proofs in the database were verified" not in log
        or b"?Sorry" in log
        or b"?Warning" in log
        and b"incomplete" in log.lower()
    ):
        raise ValueError(f"rejected {file}: {log[-600:]!r}")
    row = dict(
        file=file.name,
        sha256=before,
        proofs=data.verified_proofs,
        verifier=checksum(exe),
        log=checksum(logfile),
    )
    write(file.with_suffix(".verified.json"), row)
    return row


def confirmed(file):
    file = Path(file)
    info = read(file.with_suffix(".verified.json"))
    if info["sha256"] != checksum(file) or info["log"] != checksum(file.with_suffix(".log")):
        raise ValueError(f"modified certificate or verifier log {file}")
    return info


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", type=Path, nargs="+")
    p.add_argument("--exe", type=Path, default=EXE)
    p.add_argument("--allow-empty", action="store_true", help="allow an axiom-only database")
    a = p.parse_args()
    count = 0
    touched = 0
    for item in a.paths:
        files = sorted(item.rglob("*.mm")) if item.is_dir() else [item]
        for file in files:
            check_time()
            info = verify(file, a.exe)
            touched += 1
            count += info["proofs"]
            print(file, info["proofs"], flush=True)
    if not touched or (not count and not a.allow_empty):
        raise ValueError("no proof files or an unexpected axiom-only library")
    print("verified", count, flush=True)
