"""Measure v2.1's unmodified deterministic best-first policy at two wall budgets."""

import argparse
import json
from contextlib import nullcontext
from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from metamath_generator.parser import parse
from pa_prover_v21.atp import sha256
from pa_prover_v21.library import source_digest
from pa_prover_v21.search import SearchConfig, search
from pa_prover_v21.strategy import Session
from v3.research.induction import SOURCE, write_json
from .panel import frozen_panel, panel


class GuardedSession(Session):
    """Diagnostic control for exactly the unavailable alpha_3 conversion observed in v2.1."""

    def structural(self, state, index):
        try:
            return super().structural(state, index)
        except ValueError as error:
            if str(error) != "missing distinct-variable conditions for alpha_3":
                raise
            return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--metamath", required=True, type=Path)
    parser.add_argument("--budgets", nargs="+", type=float, default=[4., 16.])
    parser.add_argument("--frozen-cases", type=Path, help="use every test case in a v2.1 cases.jsonl")
    parser.add_argument("--cases", nargs="+", help="run just these case IDs")
    parser.add_argument("--guard-renames", action="store_true", help="skip a rejected alpha_3 tactic")
    args = parser.parse_args()
    if not args.metamath.is_file() or any(s <= 0 for s in args.budgets):
        parser.error("expected a verifier executable and positive budgets")
    configs = [SearchConfig(seconds=s, seed=20261212) for s in args.budgets]
    args.out.mkdir(parents=True, exist_ok=False)
    db = parse(SOURCE)
    cases = frozen_panel(args.frozen_cases, db) if args.frozen_cases else panel()
    if args.cases and not set(args.cases) <= {c.name for c in cases}:
        parser.error("unknown case ID")
    cases = [c for c in cases if not args.cases or c.name in args.cases]
    write_json(args.out / "manifest.json", {"cases": [c.record() for c in cases],
               "source": source_digest(SOURCE), "verifier_sha256": sha256(args.metamath),
               "cases_file_sha256": sha256(args.frozen_cases) if args.frozen_cases else None,
               "guard_renames": args.guard_renames,
               "configs": [asdict(cfg) for cfg in configs], "library": [], "vampire": None})
    factory = patch("pa_prover_v21.search.Session", GuardedSession) if args.guard_renames else nullcontext()
    with factory, (args.out / "observations.jsonl").open("w", encoding="utf-8") as stream:
        for i, case in enumerate(cases):
            for cfg in (configs if i % 2 == 0 else configs[::-1]):
                directory = args.out / case.name / f"{cfg.seconds:g}s"
                start = perf_counter()
                try:
                    result = search(db, SOURCE, case.theorem(), directory, args.metamath, config=cfg)
                except ValueError as error:
                    # Preserve a branch-construction error separately from bounded search failure.
                    row = {"certified": False, "status": "engine_error", "error": str(error)}
                else:
                    row = {k: result[k] for k in ("certified", "status", "expansions", "classical_calls")}
                    if result["certified"]:
                        row.update(fragment_sha256=sha256(directory / "fragment.mm"),
                                   verification=result["verification"]["status"])
                row.update(id=case.name, budget=cfg.seconds, elapsed=round(perf_counter()-start, 4))
                stream.write(json.dumps(row) + "\n")
                stream.flush()
                print(case.name, cfg.seconds, row["status"], row["elapsed"], flush=True)


if __name__ == "__main__":
    main()
