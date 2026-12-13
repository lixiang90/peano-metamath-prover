"""Re-measure the next generation on the original probes before a second holdout."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .assets import Materials
from .credit import WORK, probe
from .evaluate import policies
from .generate import MODES


def refresh(mode, calibration, generated, dest, exe):
    data = Materials()
    banks = {}
    policies(data, calibration, generated, banks=banks)
    (dest/mode).mkdir()
    probe(data, dest/mode, exe, bank=banks[mode], work_limit=WORK)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("calibration", "generated", "out"):
        p.add_argument(field, type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(refresh, m, args.calibration, args.generated, args.out,
                            args.metamath) for m in MODES]
        for job in jobs:
            job.result()
