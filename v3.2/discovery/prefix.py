"""Recover an earlier library cut without inheriting any reference proof body."""

import argparse
from pathlib import Path
from metamath_generator.token_mm import TokenDatabase
from .records import guard
from .official import confirmed


def recover(base, legacy, old, descendant, out):
    guard(base, legacy, old, descendant, out)
    current = confirmed(base)
    previous = confirmed(legacy)
    target = confirmed(old)
    confirmed(descendant)
    left = legacy.read_bytes()
    ref = old.read_bytes()
    cut = base.stat().st_size + len(ref) - len(left)
    data = descendant.read_bytes()[:cut]
    if not ref.startswith(left) or data != base.read_bytes() + ref[len(left) :]:
        raise ValueError("unrelated ancestors")
    if out.exists():
        raise FileExistsError("use a new file")
    out.write_bytes(data)
    db = TokenDatabase.from_file(out)
    expected = current["proofs"] + target["proofs"] - previous["proofs"]
    if db.verified_proofs != expected:
        raise ValueError("changed proof inventory")
    print("depth", expected, "overlay", target["proofs"] - previous["proofs"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "legacy", "old", "descendant", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    recover(**vars(args))
