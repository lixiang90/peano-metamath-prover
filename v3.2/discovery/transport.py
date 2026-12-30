"""Apply an automatically proved inference-preservation map to proof trees.

Read only the already checked logical labels in the source proof. Every output
is then re-solved by typed replay on the actual formulas, emitted as a $p and
checked again. No additional axiom, preselected relation or tactic chain.
"""

import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

from v3.scale.calculus import Library
from .contextual import contexts, mapped
from .core import Arena, Game, export
from .records import guard, checksum, read, write, check_time, dump


class Missing(Exception):
    pass


class Transport:
    def __init__(self, lib, source, seeds):
        self.lib = lib
        self.source = source
        self.rules = source.db.logical_assertions
        self.order = Library(
            SimpleNamespace(
                syntax={}, operators=source.operators, rules={None: list(self.rules.values())}
            ),
            major=True,
        ).order
        self.proofs = {}
        # Metamath serializes children in hypothesis order. Binding order in
        # the search kernel may differ, both before and after transformation.
        for name, row in source.raw.assertions.items():
            if name not in self.rules or row.kind != "$p":
                continue
            statement = source.text.split(name + " $p ", 1)[1].split("$.", 1)[0]
            proof = statement.split("$=", 1)[1].split()
            inputs = {h.label: self.order[name].index(i) for i, h in enumerate(row.essential)}
            stack = []
            for label in proof:
                if label in inputs:
                    stack.append(inputs[label])
                elif label in self.order:
                    order = self.order[label]
                    children = [stack.pop() for _ in order]
                    children.reverse()
                    stack.append((label, tuple(children[j] for j in order)))
            if len(stack) != 1:
                raise ValueError("incomplete logical projection")
            self.proofs[name] = stack[0]
        self.seeds = seeds

    @lru_cache(maxsize=8192)
    def abstract(self, name):
        if name in self.seeds:
            target = self.seeds[name]
            return (target, *self.lib.order[target])
        if not self.order[name] and name in self.lib.rules:
            if "*" not in self.seeds:
                raise Missing
            return (self.seeds["*"], name)
        if name not in self.proofs:
            raise Missing
        return self.visit(self.proofs[name])

    def visit(self, node):
        if isinstance(node, int):
            return (node,)
        name, children = node
        action = self.abstract(name)
        result = []
        for step in action:
            if isinstance(step, int):
                result.extend(self.visit(children[step]))
            else:
                result.append(step)
            if len(result) > 1500:
                raise Missing
        return tuple(result)


def compile_all(a):
    guard(a.base, a.out, a.seeds, *([a.extra] if a.extra else []))
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.seeds / "seeds.mm")
    origin = Arena(a.base, a.extra)
    info = read(a.seeds / "seeds.json")
    if lib.base != info["certificate"]["sha256"] or not lib.text.startswith(origin.text):
        raise ValueError("wrong context discovery")
    output = {}
    log = []
    counts = Counter()
    for i, ctx in enumerate(contexts(origin)):
        seeds = {x["source"]: x["label"] for x in info["tasks"] if x["ctx"] == i and x["path"]}
        if "*" not in seeds:
            continue
        machine = Transport(lib, origin, seeds)
        for name in machine.proofs:
            if name not in origin.rules or not origin.arities[name]:
                continue
            q = mapped(ctx, origin.rules_as_claims[name])
            counts["tested"] += 1
            try:
                plan = machine.abstract(name)
            except Missing:
                counts["unsupported"] += 1
                continue
            path = tuple(f"@{x}" if isinstance(x, int) else x for x in plan)
            lab = "map." + q.identity(with_d=True)
            if lab in output or q.identity() in lib.direct_keys:
                counts["duplicate"] += 1
                continue
            if not Game(lib, q).complete(path):
                counts["rejected"] += 1
                continue
            counts["proven"] += 1
            counts["nodes"] += len(path)
            output[lab] = (lab, q, path)
            log.append(dict(label=lab, ctx=i, source=name, q=q.public(), steps=path))
            if len(output) % 64 == 0:
                check_time()
                print(len(output), counts["nodes"], flush=True)
    file = a.out / "transport.jsonl.gz"
    dump(file, log)
    cert = export(lib, a.out / "transport.mm", output.values())
    write(
        a.out / "summary.json",
        dict(
            stats=counts,
            cert=cert,
            records=checksum(file),
            origin=origin.base,
            seeds=checksum(a.seeds / "seeds.json"),
        ),
    )
    print(counts, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("base", "seeds", "out"):
        p.add_argument(field, type=Path)
    p.add_argument("--extra", type=Path)
    compile_all(p.parse_args())
