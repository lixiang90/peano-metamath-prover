"""Bind a paired comparison to exact sources, policies, artifacts and splits."""

import argparse
from pathlib import Path
import platform
import zipfile
import sys

from .official import confirmed
from .records import ROOT, checksum, read, write


def seal(a):
    package = Path(__file__).resolve().parent
    source = [a.protocol, *sorted(package.glob("*.py"))]
    paths = [*source, *a.inputs]
    paired = []
    for name in a.pairs:
        models = name.split(",")
        starts = {}
        for item in models:
            folder = a.root / item
            info = read(folder / "run.json")
            starts[item] = info["initial"]
            checkpoint = folder / "best.pt"
            if checksum(checkpoint) != info["best"]["sha256"]:
                raise ValueError("unselected model")
            paths.extend([folder / "run.json", checkpoint])
        if len(set(starts.values())) != 1:
            raise ValueError("mismatched initialization")
        paired.append(starts)
    archive = a.root / (a.name + ".zip")
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for f in source:
            z.write(f, f.resolve().relative_to(ROOT))
        for f in (
            ROOT / "src/metamath_generator/token_mm.py",
            ROOT / "v3/generic/trace.py",
            ROOT / "v3/scale/calculus.py",
            ROOT / "v3/scale/ordering.py",
            ROOT / "v3/extraction/extract.py",
        ):
            if f.exists():
                paths.append(f)
    paths.append(archive)
    records = {}
    for f in paths:
        if f.suffix == ".mm":
            confirmed(f)
        records[f.resolve().relative_to(ROOT).as_posix()] = checksum(f)
    target = a.root / (a.name + ".json")
    if target.exists():
        raise FileExistsError(target)
    write(target, dict(files=records, paired=paired, python=sys.version, host=platform.platform()))
    print(target, len(records), checksum(target), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name")
    p.add_argument("protocol", type=Path)
    p.add_argument("--pairs", nargs="*", default=[])
    p.add_argument("--inputs", type=Path, nargs="*", default=[])
    seal(p.parse_args())
