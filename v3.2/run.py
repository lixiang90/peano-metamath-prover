"""Start a v3.2 research command from the repository root on Windows or POSIX."""

from pathlib import Path
import os
import subprocess
import sys


def main():
    here = Path(__file__).resolve().parent
    repo = here.parent
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("python v3.2/run.py MODULE [ARGUMENTS]")
        print("Use MODULE --help for options. See v3.2/RUNBOOK.md for worked commands.")
        print("Evidence: showcase, official, bundle, review, reproduce, retrain, control, ancestry")
        print(
            "Discovery: bootstrap, foundation, autologic, produce, behavior, lineage, replication"
        )
        print("Learning: lessons, fit, adapt, evaluate, opportunity")
        print("Delayed value    evidence_pack, reproduce_value, horizon, delayed, peers, time_data")
        print("                 forecaster, panels, contest, balance, truncation, casebook")
        print("See v3.2/long-term/RUNBOOK.md for the paired comparison.")
        return 0
    name = sys.argv[1]
    if (
        not name.isidentifier()
        or name.startswith("_")
        or not (here / "discovery" / (name + ".py")).is_file()
    ):
        raise SystemExit("Unknown v3.2 command")
    paths = [here, repo, repo / "src", repo / "v2_1", repo / "v2"]
    env = dict(
        os.environ,
        PYTHONPATH=os.pathsep.join(map(str, paths)),
        PYTHONIOENCODING="utf-8",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONHASHSEED="0",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
    )
    return subprocess.run(
        [sys.executable, "-u", "-m", f"discovery.{name}", *sys.argv[2:]], env=env
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
