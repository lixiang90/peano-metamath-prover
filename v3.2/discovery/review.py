"""Unpack and independently replay the archived study without keeping temporary copies."""

from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import subprocess
import sys

from .bundle import TRACKS, PANELS, CASCADE, unpack
from .records import check_time, checksum, write


def test(root, tasks):
    start = perf_counter()
    check_time(root.parent)
    command = [sys.executable, "-u", "-m", "discovery.reproduce", str(root), *tasks]
    result = subprocess.run(command, check=True, text=True, stdout=subprocess.PIPE, encoding="utf8")
    print(result.stdout, flush=True)
    return dict(
        tasks=tasks, seconds=round(perf_counter() - start, 3), report=result.stdout.splitlines()
    )


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=2)
    a = p.parse_args()
    a.out.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(prefix="review-", dir=a.out.parent) as d:
        root = Path(d) / "study"
        unpack(a.archive, root)
        commands = [
            ["model", *PANELS],
            *[[g] for g in CASCADE],
            *[[g] for g in TRACKS],
            ["continuation"],
            ["survey"],
            ["joint"],
            ["scale"],
        ]
        with ThreadPoolExecutor(a.workers) as pool:
            jobs = [pool.submit(test, root, cmd) for cmd in commands]
            results = [job.result() for job in jobs]
        write(a.out, dict(source=checksum(a.archive), reports=results))
    print("verified groups", len(results), flush=True)


if __name__ == "__main__":
    main()
