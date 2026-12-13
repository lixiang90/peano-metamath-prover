"""Small, independently certified, two-branch induction and witness panels."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random

from metamath_generator.model import Theorem
from metamath_generator.parser import parse
from pa_prover_v21.kernel import N, eq
from pa_prover_v21.search import SearchConfig
from v3.boundary.witness import run as witness_run
from v3.generic.study import save
from v3.research.induction import Case, observe
from v3.reuse.assets import SOURCE, checksum, write


def panel(first=False):
    rng = Random(120512)
    a, b = N("x0"), N("x1")

    def plus(x, y):
        return N("+", x, y)

    def times(x, y):
        return N("*", x, y)

    def suc(x):
        return N("S", x)

    if first:
        # The recursion parameter now occurs before the context variable.
        # Preserve this order after normalization: avoid x+S(y) on the right.
        for i in range(24):
            n, x = (a, b) if (i // 4 + i) % 2 else (b, a)
            t = [
                plus(x, x),
                times(x, x),
                plus(suc(x), x),
                times(suc(x), x),
                plus(x, times(x, x)),
                plus(x, plus(x, x)),
            ][i // 4]

            def context(w, t=t, x=x, kind=i % 4):
                return [plus(w, t), times(w, t), plus(suc(w), t), plus(plus(w, x), t)][kind]

            goal = eq(context(times(N("0"), n)), context(N("0")))
            yield "induct", Case(f"first_{i}", f"first{i % 4}", str(t), "train", goal)
        return
    for i in range(24):
        x, n = (a, b) if (i // 4 + i) % 2 else (b, a)
        variants = [
            suc(suc(x)),
            plus(x, suc(x)),
            times(x, x),
            plus(suc(x), x),
            times(suc(x), x),
            plus(x, plus(x, x)),
        ]
        t = variants[i // 4]
        lhs, rhs = [
            (plus(suc(t), n), suc(plus(t, n))),
            (plus(plus(x, t), n), plus(x, plus(t, n))),
            (plus(t, times(N("0"), n)), t),
            (plus(t, plus(N("0"), n)), plus(t, n)),
        ][i % 4]
        if rng.randrange(2):
            lhs, rhs = rhs, lhs
        yield "induct", Case(f"ind_{i}", f"group{i % 4}", str(t), "train", eq(lhs, rhs))
    w = N("x2")
    for i in range(24):
        x, y = (a, b) if i % 2 else (b, a)
        t = [x, plus(x, x), times(x, x), plus(x, y)][i // 6]
        body, rhs = (plus(w, y), plus(t, y)) if i % 2 else (plus(y, w), plus(y, t))
        for _ in range(1 + (i // 2) % 3):
            rhs = suc(rhs)
        goal = N("exists", w, eq(body, rhs))
        yield (
            "witness",
            Theorem(
                f"wit_{i}",
                [],
                N("|-", goal),
                d_constraints={("x0", "x2"), ("x1", "x2")},
                variable_types={v: "var" for v in ("x0", "x1", "x2")},
            ),
        )


def solve(job):
    kind, case, out, exe = job
    db = parse(SOURCE)
    if kind == "induct":
        cfg = SearchConfig(seconds=30, closure_seconds=4, max_nodes=600)
        result = observe(case, db, cfg, exe, out, normalize_root=True)
        branches = result["branches"]
        wins = [a for a, row in branches.items() if row["status"] == "certified"]
        usable = len(wins) == 1 and all(r["status"] in ("certified", "open") for r in branches.values())
        return {"kind": kind, "evidence": result, "usable": usable, "answer": wins}
    # Cost zero enumerates all public subterms. Extend the same grammar by three nodes.
    branches = [witness_run(db, case, k, exe, out / case.name / str(k), 30.0) for k in (0, 3)]
    ok = branches[0]["status"] == "grammar_exhausted" and branches[1]["certified"]
    return {"kind": kind, "evidence": branches, "usable": ok, "answer": branches[1].get("witness")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--first", action="store_true")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    jobs = [(k, c, a.out, a.metamath) for k, c in panel(a.first)]
    rows = []
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for r in pool.map(solve, jobs):
            rows.append(r)
            print(len(rows), r["kind"], r["usable"], r["answer"], flush=True)
    write(a.out / "evidence.jsonl", rows)
    save(
        a.out / "results.json",
        {
            "n": Counter(r["kind"] for r in rows),
            "usable": Counter(r["kind"] for r in rows if r["usable"]),
            "verifier": checksum(a.metamath),
            "evidence": checksum(a.out / "evidence.jsonl"),
        },
    )


if __name__ == "__main__":
    main()
