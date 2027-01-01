"""Serial read-only replays of retained verifier disagreements, using identical bytes."""

from argparse import ArgumentParser
from pathlib import Path
import subprocess
from time import perf_counter

from evolution.ledger import EXE, atomic, checksum, read, stop, write
from evolution.narrow import verify


def check_one(p, exe, path, repeats):
    trials = []
    before = checksum(p)
    for j in range(repeats):
        stop()
        tic = perf_counter()
        run = subprocess.run(
            [str(exe.resolve(strict=True))],
            cwd=p.parent,
            input=f"set scroll continuous\nread {p.name}\nverify proof *\nexit\n".encode("ascii"),
            capture_output=True,
            timeout=180,
        )
        log = run.stdout + run.stderr
        ok = (
            run.returncode == 0
            and b"All proofs in the database were verified" in log
            and b"?Error" not in log
            and b"?Sorry" not in log
            and b"incomplete" not in log.lower()
        )
        name = path / (str(j) + ".log")
        atomic(name, log)
        if before != checksum(p):
            raise ValueError("source changed")
        trials.append(
            dict(
                ok=ok,
                exit=run.returncode,
                log=checksum(name),
                seconds=perf_counter() - tic,
            )
        )
    return dict(exe=checksum(exe), trials=trials)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("runs", nargs="+", type=Path)
    p.add_argument("--other", type=Path)
    p.add_argument("--repeats", type=int, default=3)
    a = p.parse_args()
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    if a.repeats < 1:
        raise ValueError("invalid repeat count")
    programs = [EXE] + ([a.other] if a.other else [])
    results = []
    for folder in a.runs:
        for note in sorted(folder.rglob("*.rejected.json")):
            first = read(note)
            stem = note.name.removesuffix(".rejected.json")
            source = note.parent / ("review-" + stem) / (stem + ".mm")
            if first["sha"] != checksum(source):
                raise ValueError("different input from rejected file")
            counts = verify(source.read_bytes().decode("utf8").split())
            results.append(
                dict(
                    run=folder.name,
                    name=note.relative_to(folder).as_posix(),
                    sha=first["sha"],
                    counts=counts,
                    initial_log=checksum(note.with_suffix(".log")),
                    programs=[
                        check_one(source, exe, a.out / str(len(results)) / str(j), a.repeats)
                        for j, exe in enumerate(programs)
                    ],
                )
            )
            write(a.out / "recheck.json", results)
            print(
                folder.name,
                results[-1]["name"],
                [sum(t["ok"] for t in r["trials"]) for r in results[-1]["programs"]],
                flush=True,
            )
    if any(not t["ok"] for row in results for x in row["programs"] for t in x["trials"]):
        raise ValueError("some independent repeats failed")
    write(a.out / "recheck.json", results)
