"""Unmodified v2.1 full heuristic search on every supported public problem."""

import argparse
from pathlib import Path
from time import perf_counter

from metamath_generator.parser import parse
from pa_prover_v21.atp import UnsupportedFragment, sha256
from pa_prover_v21.library import source_digest
from pa_prover_v21.search import SearchConfig, search
from pa_prover_v21.strategy import Session
from v3.research.induction import SOURCE, write_json
from .panel import panel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", type=Path, required=True)
    args = parser.parse_args()
    if not args.metamath.is_file():
        parser.error("expected a Metamath executable")
    args.out.mkdir(parents=True, exist_ok=False)
    db = parse(SOURCE)
    cfg = SearchConfig(seconds=4., seed=20261212)
    records = {}
    for case in panel():
        target = case.target
        try:
            Session(db, target)
        except UnsupportedFragment:
            records[target.name] = {"status": "unsupported_input"}
            continue
        directory = args.out / target.name
        start = perf_counter()
        try:
            result = search(db, SOURCE, target, directory, args.metamath, config=cfg)
        except ValueError as exc:
            row = {"status": "engine_error", "error": str(exc)}
        else:
            row = {k: result[k] for k in ("status", "certified", "expansions", "classical_calls")}
            if result["certified"]:
                row["sha256"] = sha256(directory / "fragment.mm")
            if result.get("verification"):
                row["verification"] = result["verification"]["status"]
        row["elapsed"] = round(perf_counter()-start, 4)
        records[target.name] = row
        print(target.name, row["status"], flush=True)
    write_json(args.out / "results.json", {"seconds": cfg.seconds, "cases": records,
               "source": source_digest(SOURCE), "verifier": sha256(args.metamath)})


if __name__ == "__main__":
    main()
