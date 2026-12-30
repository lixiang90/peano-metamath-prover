"""Trace the existing graph benchmark without changing proof search.

Distinguish action tests, passing the public unifier, surviving into the
ranked frontier, and being used by an accepted proof. No witness is opened.
"""

import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from .balance import evaluate, locate
from .contest import load_panel
from .core import Arena, Claim, Game, head
from .horizon import materialize
from .outside_credit import eligible
from .records import check_time, checksum, guard, write
from .search import run


class Trace(Game):
    def __init__(self, lib, q):
        super().__init__(lib, q)
        self.counts = Counter()

    def apply(self, state, step):
        self.counts["work"] += 1
        learned = step.startswith("closed.")
        new = super().apply(state, step)
        if learned:
            self.counts["tested"] += 1
            self.counts["matched"] += int(new is not None)
        if any(n.startswith("closed.") for n in state.path):
            self.counts["after_use"] += 1
        return new


def explain(lib, task, record):
    if task["mechanism"] != "graph" or task["id"] != record["id"]:
        raise ValueError("unknown graph task")
    q = Claim.read(task["q"])
    game = Trace(lib, q)
    trace = []
    answer = run(game, trace=trace, **task["config"])
    if (
        answer.work != game.counts["work"]
        or answer.work != record["work"]
        or answer.expanded != record["expanded"]
        or tuple(answer.path) != tuple(record["steps"])
        or [answer.reason] != record["trials"]
    ):
        raise ValueError("different search outcome")
    totals = game.counts
    for path, ranking in trace:
        for rank, (n, _) in enumerate(ranking):
            if n.startswith("closed."):
                totals["ranked"] += 1
                totals["queued"] += int(rank < task["config"]["width"])
    totals["in_proof"] = sum(n.startswith("closed.") for n in answer.path)
    if (
        not totals["queued"]
        <= totals["ranked"]
        <= totals["matched"]
        <= totals["tested"]
        <= totals["work"]
    ):
        raise ValueError("inconsistent frontier order")
    return dict(target=task["id"], root=head(q.goal), won=answer.won, counts=totals)


def inspect(a):
    guard(a.initial, a.base, a.root, a.dest.parent)
    start = perf_counter()
    root = a.root
    folder = root / "mainScores"
    meta, goals = load_panel(root / "testPanel")
    tasks = {row["id"]: row for row in goals if row["mechanism"] == "graph"}
    plan, answers, info = evaluate(folder)
    if plan["panel"] != meta["panel"]:
        raise ValueError("inconsistent panel")
    cohorts = []
    for s in sorted({s for s, j, m in info if m == "value"}):
        arms = {m: rows for (seed, j, m), rows in answers.items() if seed == s}
        shared = eligible(arms, answers[0, 0, "initial"])
        for arm in ("short", "value"):
            check_time()
            job = info[s, 4, arm]
            with TemporaryDirectory(dir=a.dest.parent) as tmp:
                path = Path(tmp) / "lib.mm"
                materialize(a.initial, locate(job, root), path, 4)
                if checksum(path) != job["library"]:
                    raise ValueError("incorrect library")
                lib = Arena(a.base, path, strict=False)
                rows = []
                for i in shared:
                    if i in tasks:
                        check_time()
                        rows.append(explain(lib, tasks[i], arms[arm][i]))
                cohorts.append(dict(seed=s, arm=arm, library=lib.base, rows=rows))
                lib.compile.cache_clear()
                del lib
        print(s, len(cohorts[-1]["rows"]), round(perf_counter() - start, 2), flush=True)
    totals = {}
    for arm in ("short", "value"):
        rows = [r for section in cohorts if section["arm"] == arm for r in section["rows"]]
        if len({r["target"] for r in rows}) != len(rows):
            raise ValueError("duplicate task")
        counts = Counter()
        distinct = Counter()
        for row in rows:
            counts.update(row["counts"])
            distinct.update(k for k, v in row["counts"].items() if v)
        totals[arm] = dict(
            targets=len(rows),
            won=sum(int(r["won"]) for r in rows),
            roots=Counter(r["root"] for r in rows),
            events=counts,
            distinct=distinct,
        )
        print(arm, counts, distinct)
    write(
        a.dest,
        dict(
            source=checksum(folder / "complete.json"),
            panel=meta["panel"],
            summary=totals,
            cohorts=cohorts,
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "root", "dest"):
        p.add_argument(k, type=Path)
    inspect(p.parse_args())
