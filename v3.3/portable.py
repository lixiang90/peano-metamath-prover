"""Create a local archive for offline CPU verification, inference and PA+ tests.

Includes exactly the public experiment, the repository's token verifier, and
the PA+ and type-theory input fixtures. No raw runs or executables.
"""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from evolution.ledger import ROOT, checksum, read, stop

HERE = Path(__file__).resolve().parent


def sources():
    for path in (
        "LICENSE",
        "formal/peano.mm",
        "formal/peano-number-theory.mm",
        "formal/peano-pa-plus.mm",
        "v3/lean/dependent-pi.mm",
        "src/metamath_generator/token_mm.py",
    ):
        yield path, (ROOT / path).read_bytes()
    # Keep the small verifier an isolated import, with no older research code.
    yield (
        "src/metamath_generator/__init__.py",
        b'"""Offline subset with the repository token checker."""\n',
    )
    for folder, pattern in (
        (".", "*.md"),
        (".", "*.py"),
        ("tests", "*.py"),
        ("evolution", "*.py"),
        ("plans", "*.json"),
    ):
        for p in sorted((HERE / folder).glob(pattern)):
            yield p.relative_to(ROOT).as_posix(), p.read_bytes()
    rules = HERE / ".gitattributes"
    yield rules.relative_to(ROOT).as_posix(), rules.read_bytes()
    evidence = HERE / "evidence"
    index = read(evidence / "integrity.json")
    for name, digest in sorted({**index, "README.md": None, "integrity.json": None}.items()):
        f = evidence / name
        if not f.resolve().is_relative_to(evidence.resolve()):
            raise ValueError("unexpected file name")
        data = f.read_bytes()
        if digest is not None and sha256(data).hexdigest() != digest:
            raise ValueError("evidence differs " + name)
        yield f.relative_to(ROOT).as_posix(), data


def pack(dest):
    if dest.resolve().is_relative_to(HERE):
        raise ValueError("use a separate output directory")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(dest, "x", compression=ZIP_DEFLATED) as z:
        for label, data in sources():
            stop()
            info = ZipInfo(label, (2026, 12, 30, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    with ZipFile(dest) as z:
        if z.testzip() is not None or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError("bad ZIP")
        print(len(z.namelist()), "files,", dest.stat().st_size, "bytes, SHA-256", checksum(dest))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    pack(parser.parse_args().destination)
