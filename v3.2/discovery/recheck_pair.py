"""Repeat the registered first seed and compare its proof and proposal bytes."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from .horizon import read_world, run
from .records import read


def compare(original, repeated):
    for field in ("origin", "suffix", "model", "spec"):
        if original[field] != repeated[field]:
            raise ValueError("trajectory changed: " + field)
    for a, b in zip(original["rounds"], repeated["rounds"], strict=True):
        for field in (
            "generation",
            "seed",
            "committed",
            "search",
            "screening",
            "kept",
            "ranking",
            "decisions",
            "output",
            "ledger",
            "pool",
        ):
            if a[field] != b[field]:
                raise ValueError(f"changed {field} in generation {a['generation']}")


def check(a):
    config = Path(__file__).resolve().parents[1] / "long-term" / "plans" / "pair.json"
    base = a.root / "autoBasis"
    rows = read(config)
    old = {r["name"]: read_world(a.root / "main0" / r["name"]) for r in rows}
    with TemporaryDirectory(dir=a.root) as tmp:
        output = Path(tmp) / "new"
        run(
            SimpleNamespace(
                base=base,
                initial=base / "relay.mm",
                plan=config,
                out=output,
                workers=a.workers,
                weights=a.root / "models",
                resume=False,
            )
        )
        for name, before in old.items():
            replay = read_world(output / name)
            compare(before, replay)
            print(name, "verified", replay["rounds"][-1]["output"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--workers", type=int, default=2)
    check(p.parse_args())
