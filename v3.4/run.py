"""Repository-local entry point. All random streams have explicit names and seeds."""

import importlib
import os
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for var in ("MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[var] = "1"
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
if "END34" in os.environ:
    ending = datetime.fromisoformat(os.environ["END34"].replace("Z", "+00:00"))
    if ending.tzinfo is None:
        raise ValueError("include a time zone in END34")
    os.environ["DEADLINE33"] = str(ending.timestamp())
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(ROOT / "v3.3"), str(ROOT / "src")]


def main():
    if len(sys.argv) < 2 or not sys.argv[1].isidentifier():
        raise SystemExit("usage: python v3.4/run.py <stage> [arguments]")
    stage = importlib.import_module("reuse." + sys.argv.pop(1))
    from evolution.ledger import stop

    stop()
    stage.main()


if __name__ == "__main__":
    main()
