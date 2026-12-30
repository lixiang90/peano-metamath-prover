"""Replay the raw logical search and the alignment to the archived declarations.

Only the last stage needs data from the prior study. It copies the verified
93-rule overlay, never any of the six-generation conjectures or weights.
"""

from argparse import ArgumentParser
from pathlib import Path
import subprocess
import sys

from .official import confirmed
from .records import EXE, check_time, checksum, write, read


def replay(study, out, exe):
    out.mkdir(exist_ok=False, parents=True)
    raw = out / "core"
    full = out / "autoBasis"
    history = {}

    def run(name, *args):
        check_time(out)
        subprocess.run(
            [sys.executable, "-u", "-m", "discovery." + name, *map(str, args)], check=True
        )

    def certify(target, *, empty=False):
        run("official", target, "--exe", exe, *(["--allow-empty"] if empty else []))
        checked = confirmed(target)
        history[target.relative_to(out).as_posix()] = dict(
            sha=checked["sha256"], proofs=checked["proofs"]
        )

    run("bootstrap", raw, "--raw")
    certify(raw / "base.mm", empty=True)
    previous = None
    for i, stage in enumerate(("prefix", "aliases", "diagonal", "unary", "binary", "factor"), 1):
        dest = out / f"logic{i}"
        if stage in ("unary", "binary"):
            run("formation", raw, previous, dest, stage)
        else:
            run("autologic", raw, dest, stage, *(["--extra", previous] if previous else []))
        previous = dest / "logic.mm"
        certify(previous)
    # The original interface and overlay are first read at this point.
    run("realign", raw, previous, study / "base", full, "--layers", study / "relay1/relay.mm")
    certify(full / "base.mm")
    certify(full / "relay1-relay.mm")
    for src, reference in (
        ("core/base.mm", "core/base.mm"),
        ("autoBasis/base.mm", "autoBasis/base.mm"),
        ("autoBasis/relay1-relay.mm", "autoBasis/relay.mm"),
    ):
        if checksum(out / src) != checksum(study / reference):
            raise ValueError("a recovered layer differs from the archive")
    for i in range(1, 7):
        target = read(study / f"logic{i}/summary.json")["certificate"]["sha256"]
        if checksum(out / f"logic{i}/logic.mm") != target:
            raise ValueError("intermediate logic search changed")
    write(out / "verified.json", history)
    print("byte-identical layers", len(history))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("study", type=Path, help="directory unpacked from study.zip")
    p.add_argument("out", type=Path)
    p.add_argument("--exe", type=Path, default=EXE)
    args = p.parse_args()
    replay(args.study, args.out, args.exe)
