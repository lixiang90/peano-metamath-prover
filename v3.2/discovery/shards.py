"""Run the official checker on byte-exact blocks of independent judgments.

The input must be an exported file beginning with exactly the chosen library.
The chunk boundaries are scopes produced by core.export; all blocks are
included in order, without editing any source token. Thus a proof cannot
accidentally use a label supplied by an earlier chunk.
"""

import argparse
import hashlib
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from metamath_generator.token_mm import TokenDatabase
from .records import check_time, checksum, write, EXE
from .official import verify, confirmed


def blocks(base, full, max_bytes):
    if not full.startswith(base) or not base.endswith(b"\n"):
        raise ValueError("wrong library prefix")
    if not full[len(base) :].startswith(b"$" + b"{\n"):
        raise ValueError("expected isolated scopes")
    source = full[len(base) :]
    current = 0
    for m in re.finditer(rb"(?m)^\$\{\n", source):
        pos = m.start()
        if pos - current >= max_bytes:
            part = source[current:pos]
            if not part.endswith(b"$}\n"):
                raise ValueError("not a complete scope")
            yield part
            current = pos
    if current < len(source):
        yield source[current:]


def run(lib, file, exe=EXE, max_bytes=3200000):
    info = confirmed(lib)
    base = lib.read_bytes()
    data = file.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if file.with_suffix(".verified.json").exists():
        raise FileExistsError("choose an uncertified file")
    if data == base:
        verify(file, exe)
        print("verified empty supplement", file, flush=True)
        return
    num = 0
    entries = []
    state = hashlib.sha256(base)
    logs = []
    with TemporaryDirectory(prefix="check_", dir=file.parent) as temp:
        for i, part in enumerate(blocks(base, data, max_bytes)):
            check_time()
            state.update(part)
            current = Path(temp) / f"chunk{i:04}.mm"
            current.write_bytes(base + part)
            entry = verify(current, exe)
            n = entry["proofs"] - info["proofs"]
            if n <= 0:
                raise ValueError("empty verification block")
            logs.append(current.with_suffix(".log").read_bytes())
            entry.update(payload=len(part), added=n)
            entries.append(entry)
            num += n
            print("part", i, n, flush=True)
    if state.hexdigest() != sha or checksum(file) != sha:
        raise ValueError("file changed or missing data")
    total = TokenDatabase.from_file(file).verified_proofs
    if total != num + info["proofs"]:
        raise ValueError("proof-count mismatch")
    log = file.with_suffix(".log")
    if log.exists():
        previous = file.with_suffix(".rejected.log")
        if not previous.exists():
            previous.write_bytes(log.read_bytes())
    log.write_bytes(b"\n".join(logs))
    write(
        file.with_suffix(".verified.json"),
        dict(
            file=file.name,
            sha256=sha,
            proofs=total,
            verifier=checksum(exe),
            log=checksum(log),
            prefix=info["sha256"],
            blocks=entries,
            cap=max_bytes,
        ),
    )
    print("verified in blocks", file, num, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lib", type=Path)
    p.add_argument("file", type=Path)
    p.add_argument("--max-bytes", type=int, default=3200000)
    p.add_argument("--exe", type=Path, default=EXE)
    a = p.parse_args()
    run(a.lib, a.file, a.exe, a.max_bytes)
