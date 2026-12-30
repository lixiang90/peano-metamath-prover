"""Post-hoc control. Does a single scalar per rule already explain performance?"""

import argparse
from pathlib import Path
from .diagnostics import Counts
from .evaluate import study
from .records import checksum, guard


def main(a):
    guard(a.queries, a.base, a.out, *a.tables, *([a.extra] if a.extra else []))
    a.methods = []
    a.models = []
    a.prior = a.benefit = a.count = 0

    def controls(lib):
        for path in a.tables:
            yield path.parent.name, Counts(lib, path, True)

    study(a, ({f.parent.name: checksum(f) for f in a.tables}, controls), inputs=a.tables)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "queries", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("tables", nargs="+", type=Path)
    p.add_argument("--extra", type=Path)
    p.add_argument("--limit", type=int, default=24)
    p.add_argument("--work", type=int, default=16000)
    p.add_argument("--batch", type=int, default=128)
    main(p.parse_args())
