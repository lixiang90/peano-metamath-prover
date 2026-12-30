"""Small, deterministic experiment records, deadlines and data provenance."""

import gzip
import json
import os
import sys
import time
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXE = ROOT / "outputs/tools/metamath/metamath.exe"


def packed(x):
    return json.dumps(
        x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def key(x):
    return sha256(packed(x)).hexdigest()[:32]


def checksum(path):
    with Path(path).open("rb") as f:
        import hashlib

        return hashlib.file_digest(f, "sha256").hexdigest()


def seed_of(*identifiers):
    return int(key(identifiers)[:15], 16)


def stop(folder=None):
    if time.time() >= float(os.environ.get("DEADLINE33", 1e12)) or (
        folder is not None and (Path(folder) / "STOP").exists()
    ):
        raise TimeoutError("end of experiment budget")


def read(path):
    p = Path(path)
    if p.suffix == ".gz":
        with gzip.open(p, "rt", encoding="utf8") as f:
            return json.load(f)
    return json.loads(p.read_text(encoding="utf8"))


def atomic(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".partial")
    tmp.write_bytes(data)
    for i in range(6):
        try:
            os.replace(tmp, p)
            return
        except PermissionError:
            if i == 5:
                raise
            time.sleep(0.02 * 2**i)


def write(path, x):
    p = Path(path)
    if p.suffix == ".gz":
        atomic(p, gzip.compress(packed(x) + b"\n", compresslevel=4, mtime=0))
    else:
        atomic(p, (json.dumps(x, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("utf8"))


def guard(*paths):
    """Detect accidental reads of other experiments. Not a security boundary."""
    exact = {Path(p).resolve() for p in paths}
    allowed = tuple(p for p in exact if not p.is_file())
    cache = set()

    def audit(event, args):
        if event != "open" or not isinstance(args[0], (bytes, str)):
            return
        name, _, flags = args
        if flags & os.O_WRONLY or name in cache:
            return
        name = os.fsdecode(name)
        if name.endswith((".py", ".pyc", ".pyd", ".dll", ".so", ".lib")):
            return
        dest = Path(name).resolve()
        if dest.is_relative_to(ROOT):
            head = dest.relative_to(ROOT).parts[:1]
            if head and head[0] in {
                "v2",
                "v2_1",
                "v3",
                "v3.1",
                "v3.2",
                "v3.3",
                "formal",
                "outputs",
                "tests",
                "docs",
                "build",
            }:
                if dest not in exact and not any(dest.is_relative_to(p) for p in allowed):
                    raise PermissionError(f"outside declared inputs: {dest}")
        cache.add(name)

    sys.addaudithook(audit)


def freeze(x):
    return tuple(map(freeze, x)) if isinstance(x, (tuple, list)) else x
