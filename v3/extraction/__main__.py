"""Extract certified PA+ rules and optionally generate one random graph."""

import argparse
from pathlib import Path

from .extract import K2, build
from .study import generate, visible


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dest", type=Path, help="new output directory")
    p.add_argument("--archive", nargs="?", type=Path, const=K2, help="use K2 or a specified rounds snapshot")
    p.add_argument("--metamath", type=Path, help="also run the official verifier")
    p.add_argument("--rules-only", action="store_true")
    p.add_argument(
        "--arm",
        choices=("base", "single", "axioms", "multi", "all", "unseeded", "staged", "staged_axioms"),
        default="staged",
    )
    p.add_argument("--steps", type=int, default=600)
    p.add_argument("--seed", type=int, default=10007)
    a = p.parse_args()
    if a.steps < 1:
        p.error("steps must be positive")
    manifest = build(a.dest, a.archive, a.metamath)
    print(a.dest / "rules.mm", "arity", dict(manifest["arity"]), "verified proofs", manifest["verified"])
    if not a.rules_only:
        _, arm, seed, n, cuts = generate((a.dest, a.arm, a.seed, a.steps, a.metamath))
        print(a.dest / arm / str(seed), len(visible(manifest, arm)), "actions", n, "judgments", cuts, "cuts")


if __name__ == "__main__":
    main()
