"""Replay only the deployment path, starting from the original initialization.

The input archive contains five array tables and their metadata. It contains
neither weights nor optimizer state. A separate verification step compares
parameter bytes after training; those digests are never optimizer inputs.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import shutil

from .records import check_time, checksum, read, write

BANKS = ("compactMix", "mixedDev", "E1Data", "E2Data", "intMix")
NAMES = ("K1", "E1", "E2", "F")


def pack(source, archive):
    if archive.exists() or archive.suffix != ".zip":
        raise ValueError("choose a new training archive")
    meta = {}
    with ZipFile(archive, "x", compression=ZIP_STORED) as z:
        for bank in BANKS:
            folder = source / bank
            data = read(folder / "table.json")
            if data["sha"] != checksum(folder / "table.npz"):
                raise ValueError("changed training samples")
            meta[bank] = dict(rows=data["rows"], sha=data["sha"], codec=data["codec"])
            for file in ("table.json", "table.npz"):
                entry = ZipInfo(bank + "/" + file, (2026, 12, 21, 0, 0, 0))
                z.writestr(entry, (folder / file).read_bytes())
    expected = {name: read(source / name / "run.json")["best"] for name in NAMES}
    start = read(source / NAMES[0] / "run.json")
    write(
        archive.with_suffix(".json"),
        dict(
            sha256=checksum(archive),
            banks=meta,
            expected=expected,
            initial=start["initial"],
            software=start["version"],
            device=start["device"],
        ),
    )
    print(archive, archive.stat().st_size, "bytes", flush=True)


def extract(archive, path):
    info = read(archive.with_suffix(".json"))
    if info["sha256"] != checksum(archive):
        raise ValueError("training input checksum mismatch")
    with ZipFile(archive) as z:
        members = [name + "/table." + ext for name in BANKS for ext in ("json", "npz")]
        if (
            sorted(z.namelist()) != sorted(members)
            or sum(x.file_size for x in z.infolist()) > 64000000
        ):
            raise ValueError("unexpected archive contents")
        for bank in BANKS:
            folder = path / bank
            folder.mkdir()
            body = z.read(bank + "/table.npz")
            meta = z.read(bank + "/table.json")
            fields = json.loads(meta)
            if (
                sha256(body).hexdigest() != info["banks"][bank]["sha"]
                or fields["sha"] != info["banks"][bank]["sha"]
            ):
                raise ValueError("altered samples")
            (folder / "table.npz").write_bytes(body)
            (folder / "table.json").write_bytes(meta)
    return info


def run(archive, output, device, keep):
    output.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory(dir=output, prefix="stages-") as temp:
        root = Path(temp)
        lock = extract(archive, root)
        commands = [
            [
                "fit",
                root / "K1",
                root / "mixedDev",
                root / "compactMix",
                "--seed",
                32401,
                "--steps",
                6000,
            ],
            ["adapt", root / "K1", root / "E1Data", root / "E1", "--seed", 32811, "--steps", 500],
            ["adapt", root / "E1", root / "E2Data", root / "E2", "--seed", 32812, "--steps", 500],
            ["adapt", root / "E2", root / "intMix", root / "F", "--seed", 3354011, "--steps", 800],
        ]
        logs = {}
        for stage, (name, *args) in zip(NAMES, commands, strict=True):
            check_time(output)
            subprocess.run(
                [
                    sys.executable,
                    "-u",
                    "-m",
                    "discovery." + name,
                    *map(str, args),
                    "--device",
                    device,
                ],
                check=True,
            )
            row = read(root / stage / "run.json")
            logs[stage] = dict(
                initial=row["initial"],
                best=row["best"],
                seconds=row["elapsed"],
                training=row["training"],
                history=row["history"],
            )
            if stage == "K1":
                version = row["version"]
                hardware = row["device"]
        results = {
            k: v["best"]["hash"] == lock["expected"][k]["hash"]
            and v["best"]["step"] == lock["expected"][k]["step"]
            for k, v in logs.items()
        }
        initial = logs["K1"]["initial"] == lock["initial"]
        if keep:
            shutil.copyfile(root / "F" / "best.pt", output / "best.pt")
        write(
            output / "replication.json",
            dict(
                archive=checksum(archive),
                initial_matches=initial,
                parameters_match=results,
                version=version,
                device=hardware,
                runs=logs,
            ),
        )
        print("initial", initial, "parameters", results, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["pack", "run"])
    p.add_argument("source", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument("--device", choices=["cpu", "cuda"], default="cuda")
    p.add_argument("--keep", action="store_true", help="save one final checkpoint")
    a = p.parse_args()
    if a.command == "pack":
        pack(a.source, a.dest)
    else:
        run(a.source, a.dest, a.device, a.keep)
