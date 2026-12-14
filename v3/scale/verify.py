"""Serial, fail-closed Metamath checks. Retain every failed invocation for inspection."""

import argparse
import subprocess
from pathlib import Path

from metamath_generator.token_mm import TokenDatabase
from v3.reuse.assets import checksum


def verify(file, exe, *, repeat=1, timeout=30):
    file = Path(file)
    if repeat < 1:
        raise ValueError("at least one verification pass is required")
    digest = checksum(file)
    success = 0
    failures = 0
    logs = []
    while success < repeat:
        if checksum(file) != digest:
            raise ValueError("proof file changed during verification")
        try:
            run = subprocess.run(
                [str(Path(exe).resolve())],
                cwd=file.parent,
                timeout=timeout,
                capture_output=True,
                input=f"set scroll continuous\nread {file.name}\nverify proof *\nexit\n".encode(
                    "ascii"
                ),
            )
            log = run.stdout + run.stderr
            ok = (
                not run.returncode
                and b"?Error" not in log
                and b"All proofs in the database were verified" in log
            )
        except subprocess.TimeoutExpired as exc:
            log = (exc.stdout or b"") + (exc.stderr or b"") + b"\nTIMEOUT\n"
            ok = False
        logfile = file.with_name("verification-" + str(len(logs)) + ".log")
        while logfile.exists():
            logfile = logfile.with_name(
                "verification-" + str(int(logfile.stem.split("-")[-1]) + 1) + ".log"
            )
        logfile.write_bytes(log)
        logs.append((logfile.name, checksum(logfile), ok))
        if not ok:
            failures += 1
            if failures > 1:
                raise ValueError(f"Metamath repeatedly rejected {file}")
            # Never accept on a single retry. Require two consecutive clean replays
            # in new processes on the exact same bytes, in addition to TokenDatabase.
            repeat = max(repeat, 2)
            success = 0
            print("replaying", file, flush=True)
        else:
            success += 1
    if checksum(file) != digest:
        raise ValueError("proof file changed after verification")
    return {"sha256": digest, "logs": logs, "verifier": checksum(exe)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths", type=Path, nargs="+")
    p.add_argument("--metamath", required=True, type=Path)
    p.add_argument("--repeat", type=int, default=1)
    args = p.parse_args()
    for path in args.paths:
        print(
            path,
            TokenDatabase.from_file(path).verified_proofs,
            verify(path, args.metamath, repeat=args.repeat),
            flush=True,
        )
