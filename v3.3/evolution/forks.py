"""Extract actual, legal alternatives from automatically generated training proofs.

The solver's order of unresolved goals is retained. A recorded proof selects
one admissible successor. The model sees only the alternatives, not future
variable bindings, future moves or the reason a trace ended.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np

from .board import Board, Problem, representatives
from .branching import decision_rows
from .dataset import save_npz
from .decks import restore
from .features import Space
from .ledger import checksum, read, seed_of, stop, write
from .search import Budget
from .study import basis, grammar, parallel, validate_receipt


@dataclass(frozen=True)
class Options:
    per_window: int = 12
    per_proof: int = 2
    width: int = 7
    local_limit: int = 176
    depth: int = 14

    def __post_init__(self):
        if min(self.per_window, self.per_proof, self.width - 1, self.depth, self.local_limit) < 1:
            raise ValueError("invalid sample budget")


def addresses(clauses, path):
    goals = [()]
    idx = {}
    for step in path:
        if not goals:
            raise ValueError("long trace")
        place = goals.pop()
        idx[place] = step
        if step >= 0:
            goals.extend((*place, j) for j in reversed(range(len(clauses[step].premises))))
    if goals:
        raise ValueError("short trace")
    return idx


def steps(problem, reference, options, counts):
    nodes = addresses(problem.solver.table.clauses, reference)
    state = problem.start
    visited = {state.key()}
    for _ in range(options.depth):
        turn = problem.expand(state, options.local_limit, visited)
        if turn.finish:
            counts["completed"] += 1
            return
        target = nodes[turn.address]
        selected = next((m for m in turn.moves if m.idx == target), None)
        if selected is None:
            counts["blocked"] += 1
            return
        moves = representatives(turn, target)
        if len(moves) > 1:
            counts["branch"] += 1
            yield turn, selected, [m for m in moves if m.idx != target]
        else:
            counts["forced"] += 1
        state = selected.node
        visited.add(selected.sig)
    counts["depth"] += 1


def subset(others, width, rng):
    if len(others) <= width:
        return list(others)
    pool = sorted(others, key=lambda m: (m.rank, m.idx))
    # Mix strong competitors and a uniform sample of the remainder.
    front = width // 2
    return pool[:front] + rng.sample(pool[front:], width - front)


class Records:
    def __init__(self, g, options):
        self.g = g
        self.space = Space(g)
        self.options = options
        self.rows = defaultdict(list)
        self.bank = {}
        self.counts = Counter()
        self.history = defaultdict(Counter)
        self.n = 0

    def sample(self, solver, q, trace, rng, seed):
        self.counts["traces"] += 1
        problem = Problem(solver, q, None, Budget())
        choices = list(steps(problem, trace, self.options, self.counts))
        if not choices:
            return
        self.counts["has_branch"] += 1
        for turn, positive, others in rng.sample(choices, min(self.options.per_proof, len(choices))):
            if positive.idx < 0:
                self.counts["premise"] += 1
            self.counts["rows"] += 1
            candidates = [positive, *subset(others, self.options.width - 1, rng)]
            before, actions, relations, deltas = decision_rows(self.space, problem, turn, candidates)
            ids = []
            for view in actions:
                if view.q not in self.bank:
                    self.bank[view.q] = len(self.bank)
                    self.rows["values"].append(view.vector)
                ids.append(self.bank[view.q])
            for i, m in enumerate(candidates):
                token = "@" if m.idx < 0 else actions[i].q.tag()
                values = self.history[token]
                values["options"] += 1
                values["chosen"] += int(i == 0)
            self.counts["offered"] += len(ids)
            self.counts["symbolic_first"] += int(
                min(candidates, key=lambda m: (m.rank, m.idx)) is positive
            )
            self.rows["chance"].append(1 / len(ids))
            while len(ids) < self.options.width:
                ids.append(-1)
                relations.append([0.0] * len(relations[0]))
                deltas.append([0.0] * len(deltas[0]))
            self.rows["seeds"].append(seed)
            self.rows["goals"].append(before.vector)
            self.rows["options"].append(ids)
            self.rows["relations"].append(relations)
            self.rows["changes"].append(deltas)

    def add(self, data):
        seed = data["seed"]
        rng = Random(seed_of(seed, "resolved-decisions"))
        opts = self.options
        for turn, rows in zip(restore(data["trace"]), data["outcomes"], strict=True):
            stop()
            proposals = [turn["pool"][k] for k in turn["chosen"]]
            for future, batch in zip(turn["windows"], rows, strict=True):
                prior = turn["history"] + future["common"] + proposals
                solver = Board(self.g, [v.q for v in prior])
                for k in sorted(rng.sample(range(len(batch)), min(len(batch), opts.per_window))):
                    (_, witness), outcome = future["batch"][k], batch[k]
                    paths = outcome["paths"]
                    trace = min(paths, key=len) if paths else witness.path
                    self.counts["successful_search"] += int(bool(paths))
                    self.sample(solver, witness.q, trace, rng, seed)
        self.n += 1

    def arrays(self):
        return {
            k: np.asarray(x, dtype=np.int32 if k in ("options", "seeds") else np.float32)
            for k, x in self.rows.items()
        }


def load(path):
    meta = read(path / "forks.json")
    if (
        checksum(path / "forks.npz") != meta["arrays"]
        or checksum(path / "empirical.json") != meta["history"]
    ):
        raise ValueError("damaged action data")
    with np.load(path / "forks.npz", allow_pickle=False) as a:
        data = {k: a[k] for k in a.files}
    if len(data["goals"]) != meta["stats"]["rows"] or len(data["options"]) != len(data["goals"]):
        raise ValueError("wrong decision count")
    return meta, data


def job(payload):
    a, name, plan = payload
    tic = perf_counter()
    folder = a.out / name
    opts = Options(**plan["options"])
    src = read(a.source / "plan.json")
    ids = read(a.source / "complete.json")["systems"][name]["receipts"]
    records = Records(grammar(basis(a.root, name)), opts)
    for task in src["jobs"]:
        if task["name"] != name:
            continue
        stop(a.out)
        trial = a.source / name / str(task["seed"])
        validate_receipt(a.source, task, not a.pilot)
        if checksum(trial / "receipt.json") != ids[str(task["seed"])]:
            raise ValueError("source drift")
        records.add(read(trial / "episode.json.gz"))
        if a.count and records.n >= a.count:
            break
    data = records.arrays()
    folder.mkdir(exist_ok=True, parents=True)
    save_npz(folder / "forks.npz", data)
    write(folder / "empirical.json", records.history)
    duration = perf_counter() - tic
    stats = records.counts
    info = dict(
        plan=plan,
        arrays=checksum(folder / "forks.npz"),
        history=checksum(folder / "empirical.json"),
        elapsed=duration,
        episodes=records.n,
        stats=stats,
        actions=len(records.history),
        chance=float(data["chance"].mean()),
        dimension=data["changes"].shape[-1],
    )
    write(folder / "forks.json", info)
    return name, len(data["goals"]), stats["traces"], round(duration, 1)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("root", "source", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--count", type=int, default=0)
    p.add_argument("--per-window", type=int, default=12)
    p.add_argument("--per-proof", type=int, default=2)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--pilot", action="store_true", help="allow development-only, token-verified samples")
    a = p.parse_args()
    tasks = []
    for n in a.names:
        plan = dict(
            system=n,
            source=checksum(a.source / "complete.json"),
            limit=a.count,
            options=asdict(Options(a.per_window, a.per_proof)),
        )
        if a.pilot:
            plan["pilot"] = True
        if (a.out / n / "forks.json").exists():
            if not a.resume:
                raise ValueError("existing samples")
            if load(a.out / n)[0]["plan"] != plan:
                raise ValueError("mismatched settings")
        else:
            tasks.append((a, n, plan))
    parallel(job, tasks, a.workers, [a.out, a.source, *(basis(a.root, n) for n in a.names)])
