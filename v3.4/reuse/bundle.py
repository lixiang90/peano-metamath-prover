"""Collect declared compact receipts and traces. Never stage raw work directories."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

from evolution.ledger import checksum, read, write
from .common import check, require


def pack(out, work, folders, extra):
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(out)
    stored = {}

    def save(rel):
        if Path(rel).is_absolute() or ".." in Path(rel).parts:
            raise ValueError("relative files only")
        origin = work / rel
        target = out / rel
        if target.exists() or origin.stat().st_size > 8 * 1024**2:
            raise ValueError(rel)
        target.parent.mkdir(exist_ok=True, parents=True)
        copyfile(origin, target)
        stored[Path(rel).as_posix()] = checksum(target)

    for group in folders:
        root = work / group
        done = read(root / "complete.json")
        save(group + "/complete.json")
        save(group + "/plan.json")
        for n in done["systems"]:
            note = require(root, n)
            save(group + "/" + n + "/receipt.json")
            for name in note:
                if name.endswith((".gz", ".json", ".npz", ".mm", ".csv")):
                    save(group + "/" + n + "/" + name)
    for name in extra:
        save(name)
    write(out / "files.json", stored)


def verify(out):
    files = read(out / "files.json")
    for name, digest in files.items():
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError(name)
        check(out / name, digest)
    print(len(files), "files checked", sum((out / name).stat().st_size for name in files))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--work", type=Path)
    p.add_argument("--folders", nargs="*", default=[])
    p.add_argument("--extra", nargs="*", default=[])
    a = p.parse_args()
    if a.work:
        pack(a.out, a.work, a.folders, a.extra)
    verify(a.out)
