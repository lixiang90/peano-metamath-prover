"""Run a v3.3 module with the repository parser and no previous training code."""

import os
import subprocess
import sys
from pathlib import Path


def main():
    here = Path(__file__).resolve().parent
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("python v3.3/run.py MODULE [arguments]")
        print("See v3.3/RUNBOOK.md. Available modules:")
        print(
            " ".join(
                sorted(
                    f.stem
                    for f in (here / "evolution").glob("*.py")
                    if not f.name.startswith("_") and "__main__" in f.read_text(encoding="utf8")
                )
            )
        )
        return 0
    module = sys.argv[1]
    if (
        not module.isidentifier()
        or module.startswith("_")
        or not (here / "evolution" / (module + ".py")).is_file()
    ):
        raise SystemExit("Unknown research command")
    env = dict(
        os.environ,
        PYTHONPATH=os.pathsep.join([str(here), str(here.parent / "src")]),
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONIOENCODING="utf-8",
        PYTHONHASHSEED="0",
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
    )
    return subprocess.run(
        [sys.executable, "-u", "-m", "evolution." + module, *sys.argv[2:]], env=env, cwd=here.parent
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
