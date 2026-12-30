"""Immutable experiment inputs, stable keys and a cooperative stop condition."""

from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "formal/peano-pa-plus.mm"
EXE = ROOT / "outputs/tools/metamath/metamath.exe"


def text(obj):
    return json.dumps(
        obj, ensure_ascii=True, separators=(",", ":"), sort_keys=True, allow_nan=False
    )


def key(obj):
    return sha256(text(obj).encode("ascii")).hexdigest()[:32]


def checksum(path):
    with Path(path).open("rb") as f:
        import hashlib

        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def write(path, obj):
    path = Path(path)
    temp = path.with_suffix(path.suffix + ".part")
    temp.write_text(
        json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf8", newline="\n"
    )
    # A progress observer or indexer can briefly hold the destination open
    # on Windows. Keep the same bytes and atomic replacement on each retry.
    for attempt in range(7):
        try:
            os.replace(temp, path)
            break
        except PermissionError:
            if os.name != "nt" or attempt == 6:
                raise
            time.sleep(0.025 * 2**attempt)


def dump(path, rows):
    path = Path(path)
    with (
        path.open("wb") as buf,
        gzip.GzipFile(filename="", fileobj=buf, mode="wb", mtime=0, compresslevel=3) as f,
    ):
        for row in rows:
            f.write((text(row) + "\n").encode("ascii"))


def load(path):
    with gzip.open(path, "rt", encoding="ascii") as f:
        for line in f:
            yield json.loads(line)


def guard(*allowed):
    """Reject accidental reads of old run files, old question banks or weights.

    A provenance guard for research code, not an OS security sandbox.
    """
    roots = [Path(p).resolve() for p in allowed]
    roots.extend(
        p.with_suffix(suffix)
        for p in tuple(roots)
        if p.suffix == ".mm"
        for suffix in (".verified.json", ".log")
    )
    protected = ["outputs", "formal", "v3", "v3.1", "v3.2", "v2", "v2_1", "docs"]
    cache = set()

    def audit(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes)):
            return
        path, mode, flags = args
        if flags & os.O_WRONLY or path in cache:
            return
        path = os.fsdecode(path)
        if path.endswith((".py", ".pyc", ".pyd", ".dll", ".so", ".lib")):
            return
        dest = Path(path).resolve()
        if dest.is_relative_to(ROOT) and dest.relative_to(ROOT).parts[:1] in [
            (name,) for name in protected
        ]:
            if not any(dest == p or dest.is_relative_to(p) for p in roots):
                raise PermissionError(f"Data outside declared experiment inputs: {dest}")
        cache.add(path)

    sys.addaudithook(audit)


def check_time(folder=None):
    if time.time() >= float(os.environ.get("DEADLINE32", 1e12)) or (
        folder is not None and (Path(folder) / "STOP").exists()
    ):
        raise TimeoutError("experiment time limit reached")
