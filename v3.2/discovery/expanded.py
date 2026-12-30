"""Exact shape diversity after expanding large machine proof DAGs.

Hash-consed integer identifiers represent actual ordered trees. Neither timestamps
nor label spelling are used for the anonymous shape statistic. The kernel has
already checked the composed proof and the library in each bundle.
"""

import argparse
from functools import lru_cache
from pathlib import Path
from statistics import median

from .core import Arena, Claim
from .memory import lineage
from .pack import validated
from .produce import effective
from .partition import stratify
from .records import guard, read, write, checksum, check_time


class Fold:
    def __init__(self, lib):
        self.arity = lib.arities
        self.order = {
            n: tuple(seq.index(j) for j in range(len(seq))) for n, seq in lib.order.items()
        }
        self.plans = {k: tuple(x["steps"]) for k, x in lineage(lib).items()}
        self.complete = {}
        self.anonymous = {}
        self.join = lru_cache(maxsize=None)(self._join)

    def _join(self, name, args):
        if name in self.plans:
            bound = tuple(args[i] for i in self.order[name])
            return self.run(self.plans[name], bound)
        shape = tuple(x[0] for x in args)
        plan = (name, tuple(x[1] for x in args))
        return (
            self.anonymous.setdefault(shape, len(self.anonymous)),
            self.complete.setdefault(plan, len(self.complete)),
            1 + sum(x[2] for x in args),
            1 + max((x[3] for x in args), default=0),
        )

    def run(self, path, bindings=()):
        stack = []
        for s in reversed(path):
            if s.startswith("@"):
                stack.append(bindings[int(s[1:])])
                continue
            children = tuple(stack.pop() for _ in range(self.arity[s]))
            stack.append(self.join(s, children))
        if len(stack) != 1:
            raise ValueError("unused nodes")
        return stack.pop()


def describe(rows):
    return dict(
        n=len(rows),
        reused=sum(x["used"] for x in rows),
        composite=sum(x["compound"] for x in rows),
        **{
            k: median(r[k] for r in rows)
            for k in ("logical", "flat_height", "visible", "height", "words")
        },
        **{k: effective(r[k] for r in rows) for k in ("shape", "plan", "stored", "root")},
    )


def report(a):
    guard(a.base, a.out, *a.libraries, *a.folders, a.anchor)
    sizes = {}
    inputs = {}
    additions = read(a.anchor)["promotions"]
    for folder, f in zip(a.folders, a.libraries, strict=True):
        lib = Arena(a.base, f)
        calc = Fold(lib)
        raw = read(folder / "summary.json")
        if lib.base != raw["certificate"]["library"]:
            raise ValueError("different producers")
        rows = []
        for r in validated(folder):
            if not r["eligible"] or r["q"][1]:
                continue
            path = r["steps"]
            q = Claim.read(r["q"])
            struct, plan, n, d = calc.run(path)
            rows.append(
                dict(
                    seed=r["seed"],
                    stored=r["shape"],
                    root=path[0],
                    shape=struct,
                    plan=plan,
                    logical=n,
                    flat_height=d,
                    visible=len(path),
                    height=r["depth"],
                    words=q.words(),
                    used=any(x in additions for x in path),
                    compound=any(x in additions for x in path[1:]),
                )
            )
        sizes[folder.name] = rows
        inputs[folder.name] = dict(
            sha=checksum(folder / "summary.json"),
            budget=raw["raw"],
            library=lib.base,
            full=describe(rows),
        )
        print(
            folder.name,
            len(rows),
            "reused",
            inputs[folder.name]["full"]["reused"],
            "height",
            inputs[folder.name]["full"]["flat_height"],
            flush=True,
        )
        check_time()
    n = min(map(len, sizes.values()))
    for name, rows in sizes.items():
        cuts = [describe(stratify(rows, 3364000 + j, n)) for j in range(20)]
        inputs[name]["equal"] = dict(
            n=n,
            draws=20,
            **{
                k: {
                    stat: median(c[k][stat] for c in cuts)
                    for stat in ("unique", "effective", "max_share")
                }
                for k in ("shape", "plan", "stored", "root")
            },
        )
    write(a.out, inputs)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("anchor", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--folders", nargs="+", type=Path)
    p.add_argument("--libraries", nargs="+", type=Path)
    report(p.parse_args())
