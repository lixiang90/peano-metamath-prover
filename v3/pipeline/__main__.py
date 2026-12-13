"""Build a pilot round from PA+ and the immutable library in v3/reuse."""
import argparse
from pathlib import Path
import subprocess
import sys

from v3.generic.transfer import read
from v3.reuse.assets import SOURCE
from .control import propose
from .freeze import HERE, SPLITS, freeze
from .measure import measure
from .publish import publish


def build(out, plan_file, verifier, workers):
    plan = read(plan_file)
    seeds = [str(n) for split in SPLITS for n in plan["splits"][split]["seeds"]]
    if (len(set(seeds)) != len(seeds) or not 0 < plan["save_fraction"] < 1
            or min(plan["expansions"], plan["checks"], workers) < 1):
        raise ValueError("invalid search budget, worker count or seed reuse")
    out.mkdir(parents=True, exist_ok=False)
    raw, frozen = out/"raw", out/"frozen"
    subprocess.run([sys.executable, "-m", "v3.generic.study", str(raw), str(SOURCE),
                    "--metamath", str(verifier), "--workers", str(workers),
                    "--seeds", *seeds, "--modes", *plan["modes"],
                    "--steps", str(plan["attempts_per_batch"])], check=True)
    freeze(raw, frozen, plan_file)
    measure(raw, frozen, out/"measured", verifier, workers=workers)
    measure(raw, frozen, out/"control", verifier, propose)
    publish(frozen, out/"measured", out/"control", out/"release")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--plan", type=Path, default=HERE/"plan.json")
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=4)
    args = p.parse_args()
    build(args.out, args.plan, args.metamath, args.workers)
