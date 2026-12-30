"""Exact costs of expanding a machine-derived lemma back into base-rule calls.

For each derived rule retain an affine form in the costs of its assumptions
and the maximum distance from the root to each such assumption. This handles
repeated use of a premise, even when the output proof would be very large.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .ledger import checksum, read, stop, write
from .proof import Derivation
from .study import basis, grammar
from .synthesis import action_count


@dataclass(frozen=True, slots=True)
class Expansion:
    calls: int
    depth: int
    count: tuple
    distance: tuple


@lru_cache(maxsize=256)
def original(n):
    return Expansion(1, 1, (1,) * n, (1,) * n)


@lru_cache(maxsize=256)
def assumption(n, j):
    if not 0 <= j < n:
        raise ValueError("invalid premise")
    return Expansion(
        0, 0, tuple(int(i == j) for i in range(n)), tuple(0 if i == j else -1 for i in range(n))
    )


def combine(op, args, n):
    calls = op.calls
    depth = op.depth
    counts = [0] * n
    distance = [-1] * n
    for m, h, part in zip(op.count, op.distance, args, strict=True):
        if m == 0:
            continue
        calls += part.calls * m
        depth = max(depth, h + part.depth)
        for k, usage in enumerate(part.count):
            if usage:
                counts[k] += usage * m
                distance[k] = max(distance[k], h + part.distance[k])
    return Expansion(calls, depth, tuple(counts), tuple(distance))


def measure(table, path, n):
    stack = []
    for i in reversed(path):
        if i < 0:
            stack.append(assumption(n, -i - 1))
            continue
        op = table[i]
        if len(op.count) > len(stack):
            raise ValueError("truncated proof")
        children = [stack.pop() for _ in op.count]
        stack.append(combine(op, children, n))
    if len(stack) != 1:
        raise ValueError("incomplete derivation")
    return stack[0]


class LibraryCost:
    def __init__(self, g, library):
        self.g = g
        self.library = library
        self.start = len(g.blueprints)
        self.table = [original(len(r.statement.premises)) for r in g.blueprints]
        self.levels = []
        self.cost = 0
        for item in library:
            v = self.compute(item)
            self.table.append(v)
            used = [self.levels[i - self.start] for i in item.path if i >= self.start]
            self.levels.append(1 + max(used, default=0))
            self.cost += action_count(item.path)

    def compute(self, item):
        return measure(self.table, item.path, len(item.q.premises))

    def unfold(self, item, max_calls=12000):
        expected = self.compute(item)
        if expected.calls > max_calls:
            raise ValueError("proof exceeds expansion limit")
        templates = []
        for j, entry in enumerate([*self.library, item]):
            # Lazy ropes avoid copying or expanding unrelated subproofs.
            stack = []
            for i in reversed(entry.path):
                if i < 0:
                    stack.append(i)
                else:
                    children = tuple(stack.pop() for _ in self.table[i].count)
                    stack.append((i, children))
            if len(stack) != 1:
                raise ValueError("wrong proof")
            templates.append(stack[0])
        answer = []

        def emit(node, context):
            if isinstance(node, int):
                if context is None:
                    answer.append(node)
                else:
                    emit(context[0][-1 - node], context[1])
                return
            idx, children = node
            if idx < self.start:
                answer.append(idx)
                for child in children:
                    emit(child, context)
            else:
                emit(templates[idx - self.start], (children, context))

        emit(templates[-1], None)
        actual = measure(self.table[: self.start], answer, len(item.q.premises))
        if actual != expected:
            raise ValueError("symbolic cost mismatch")
        return Derivation(item.q, tuple(answer))


def analyze(a):
    report = read(a.summary)
    if report["run"] != checksum(a.search / "complete.json"):
        raise ValueError("wrong run")
    registry = read(a.search / "complete.json")
    plan = read(a.search / "plan.json")
    if registry["plan"] != checksum(a.search / "plan.json"):
        raise ValueError("run plan changed")
    totals = defaultdict(Counter)
    systems = {}
    for n in report["origin"]:
        g = grammar(basis(a.root, n))
        if g.info["sha"] != report["origin"][n]["origin"]:
            raise ValueError("wrong system")
        local = systems[n] = defaultdict(Counter)
        compiled = {}
        citations = defaultdict(set)
        for task in plan["jobs"]:
            if task["name"] != n:
                continue
            stop()
            s = str(task["seed"])
            lfile = a.growth / n / s / "libraries.json.gz"
            qfile = a.panel / "public" / n / (s + ".json.gz")
            rfile = a.search / n / s / "answers.json.gz"
            if (
                task["job"]["knowledge"] != checksum(lfile)
                or task["job"]["public"] != checksum(qfile)
                or registry["receipts"][n][s] != checksum(rfile.parent / "receipt.json")
                or read(rfile.parent / "receipt.json")["files"]["answers.json.gz"] != checksum(rfile)
            ):
                raise ValueError("different inputs")
            results = read(rfile)["results"]
            shared = read(lfile.parent / "receipt.json").get("shared", False)
            libraries = {
                k: LibraryCost(g, [Derivation.read(x) for x in v]) for k, v in read(lfile).items()
            }
            libraries["base"] = LibraryCost(g, [])
            from .terms import Clause

            targets = [Clause.read(q) for q in read(qfile)]
            for arm, config in report["arms"].items():
                lib = libraries[config["using"]]
                nbase = lib.start
                total = local[arm]
                if not shared or arm not in compiled:
                    total.update(
                        library_cost=lib.cost,
                        library=len(lib.library),
                        library_reused=sum(x >= 2 for x in lib.levels),
                        depth_sum=sum(lib.levels),
                        worlds=1,
                    )
                if shared:
                    digest = task["job"]["knowledge"]
                    if compiled.setdefault(arm, digest) != digest:
                        raise ValueError("nonconstant library")
                total["chain"] = max(total["chain"], max(lib.levels, default=0))
                seen = citations[arm] if shared else set()
                initial = len(seen)
                ref = next(
                    (
                        label
                        for label, spec in report["arms"].items()
                        if spec.get("using") == "base"
                        and spec.get("engine") == config.get("engine")
                        and spec.get("guide") == config.get("guide")
                        and spec.get("budget") == config.get("budget")
                        and spec.get("settings") == config.get("settings")
                    ),
                    None,
                )
                cap = config.get("budget", {}).get("expansions", task["plan"]["budget"]["expansions"])
                for j, (q, (response, mask)) in enumerate(zip(targets, results[arm], strict=True)):
                    path = response[0]
                    if not path:
                        continue
                    steps = action_count(path)
                    total.update(solved=1, compressed=steps)
                    extra = {i - nbase for i in path if i >= nbase}
                    if not extra:
                        total.update(expanded=steps)
                        continue
                    seen.update(extra)
                    cost = measure(lib.table, path, len(q.premises))
                    new = int(not results["base"][j][0][0])
                    if ref is not None and not results[ref][j][0][0]:
                        total.update(same_policy_gain=1, same_policy_beyond=int(cost.calls > cap))
                    total.update(
                        cited=1,
                        expanded=cost.calls,
                        lifted=int(cost.calls > cap),
                        chained=int(max(lib.levels[i] for i in extra) > 1),
                        multirule=int(len(extra) >= 2),
                        gained_citation=new,
                        gained_lifted=new * int(cost.calls > cap),
                    )
                    total["max_calls"] = max(total["max_calls"], cost.calls)
                    total["max_depth"] = max(total["max_depth"], cost.depth)
                total.update(distinct_used=len(seen) - initial)
        for m, values in local.items():
            for k, v in values.items():
                if k in ("chain", "max_calls", "max_depth"):
                    totals[m][k] = max(totals[m][k], v)
                else:
                    totals[m][k] += v
    for k, r in totals.items():
        actual = report["overall"]["all"][k]
        if actual["solved"] != r["solved"] or actual["uses"] != r["cited"]:
            raise ValueError("bad joins")
        r["saved"] = r["expanded"] - r["compressed"] - r["library_cost"]
    return dict(run=report["run"], totals=totals, systems=systems)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "growth", "panel", "search", "summary", "out"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    out = analyze(a)
    write(a.out, out)
    for k, m in out["totals"].items():
        if m["library"]:
            print(k, m["distinct_used"], m["cited"], m["chained"], m["gained_lifted"], m["saved"])
