"""A non-neural next-action table for testing dependence on common proof motifs.

Fit only on the eight training sources. Keep the same unification, major-first
sibling ordering, root budget decision and search queue as the Transformer.
Every training premise has the *same* action symbol; at inference its mass
is shared by all visible premise slots. No complete proof is stored.
"""

import argparse
from collections import Counter, defaultdict
import json
from math import log
from pathlib import Path
from time import perf_counter

from v3.bridges.search import setup
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from .calculus import Library
from .certify import questions
from .ordering import rearrange
from .predict import make_problems, solve
from .search import STRATEGIES

TRAIN = (
    "warm",
    "bulk",
    "composeTrain",
    "composeMore",
    "composeHard",
    "contextual",
    "composeCompact",
    "instanceMixed",
)
METHOD = "reserve10"


def root_keys(obs):
    """Coarse goal shape, premise count and unordered premise head symbols."""
    types = obs["variable_types"]
    form = tuple(types.get(x, x) for x in obs["goal"].split()[:8])
    heads = (s.split(" ", 1)[0] for s in obs["premises"])
    heads = tuple(sorted(types.get(k, k) for k in heads))
    return [
        ("count", len(heads)),
        ("head", form[0], len(heads)),
        ("form", *form),
        ("joint", form, heads),
    ]


def unit(label):
    return "@" if label.startswith("@") else label


def transitions(path, arities):
    """For each non-root action, contextual keys from its preceding prefix."""
    pending = []
    last, before = "", ""
    for i, label in enumerate(path):
        tok = unit(label)
        if i:
            parent, slot = pending.pop()
            yield (
                tok,
                (
                    ("one", last),
                    ("slot", parent, slot),
                    ("pair", before, last),
                    ("tree", parent, slot, before, last),
                ),
            )
        if tok != "@":
            pending.extend((tok, k) for k in reversed(range(arities[tok])))
        before, last = last, tok
    if pending:
        raise ValueError("unfinished training tree")


def make(root, name):
    import torch

    begin = perf_counter()
    folder = root / "models" / name
    folder.mkdir(parents=True, exist_ok=False)
    libs = {
        k: Library(setup(root / "warm" / k, "expanded")[2], True) for k in ("pa", "k2")
    }
    tables = {k: defaultdict(Counter) for k in libs}
    lengths = {k: Counter() for k in libs}
    sources = {}
    report = Counter()
    for tag in TRAIN:
        meta = read(root / "data" / (tag + ".json"))
        path = root / "data" / (tag + ".jsonl")
        if checksum(path) != meta["sha256"]:
            raise ValueError("changed training source")
        sources[tag] = meta["sha256"]
        count = 0
        with path.open("rb") as f:
            for line in f:
                row = json.loads(line)
                family = row["family"]
                lib = libs[family]
                table, length = tables[family], lengths[family]
                seq = rearrange(row["steps"], lib.order)
                root_label = unit(seq[0])
                table[("root",)][root_label] += 1
                length[("root",)] += len(seq)
                for key in root_keys(row["observation"]):
                    table[key][root_label] += 1
                    length[key] += len(seq)
                for action, keys in transitions(seq, lib.arities):
                    table[("all",)][action] += 1
                    for key in keys:
                        table[key][action] += 1
                count += 1
                report["tokens"] += len(seq)
        if count != meta["n"]:
            raise ValueError("wrong row count")
        report["rows"] += count
        print(
            tag, count, report["tokens"], round(perf_counter() - begin, 2), flush=True
        )

    state = {}
    for family, source in tables.items():
        kept = {}
        for key, hist in source.items():
            n = hist.total()
            if n >= 3:
                kept[key] = (n, lengths[family].get(key, 0), dict(hist))
        state[family] = kept
        report[family + "_keys"] = len(kept)
    path = folder / "last.pt"
    torch.save(state, path)
    record = dict(
        model="conditional frequencies",
        train=sources,
        counts=report,
        seconds=round(perf_counter() - begin, 2),
        weights={"last": checksum(path)},
    )
    save(folder / "results.json", record)
    print(record)


def conditional(keys, table, base):
    """Recursive interpolation, with twenty pseudo-observations per finer key."""
    n, total, freq = table[(base,)]
    values = {tok: (v + 0.01) / (n + 1) for tok, v in freq.items()}
    cost = total / n
    for key in keys:
        if key not in table:
            continue
        count, size, hist = table[key]
        if size:
            cost = (size + 20 * cost) / (count + 20)
        # All events in a conditional must also exist in the marginal.
        values = {
            t: (hist.get(t, 0) + 20 * p) / (count + 20) for t, p in values.items()
        }
    return values, cost


class Table:
    def __init__(self, state):
        self.state = state
        self.calls = 0

    def prepare(self, items):
        # The batch was compiled by make_problems from these public fields.
        self.keys = [(q["family"], root_keys(q["observation"])) for q in items]

    def scope(self, problems):
        self.problems = problems
        self.stack = {}

    def address(self, i, prefix):
        """Return the pending child slots after the given partial program."""
        if not prefix:
            return ()
        key = i, prefix
        if key not in self.stack:
            last = prefix[-1]
            if last.startswith("@"):
                slots = ()
            else:
                arity = self.problems[i].lib.arities[last]
                slots = tuple((last, k) for k in range(arity))
            self.stack[key] = slots + self.address(i, prefix[:-1])[1:]
        return self.stack[key]

    def ranking(self, i, prefix):
        p = self.problems[i]
        family, root = self.keys[i]
        table = self.state[family]
        if not prefix:
            prob, cost = conditional(root, table, "root")
        else:
            parent, slot = self.address(i, prefix)[0]
            before = unit(prefix[-2]) if len(prefix) > 1 else ""
            last = unit(prefix[-1])
            prob, cost = conditional(
                [
                    ("one", last),
                    ("slot", parent, slot),
                    ("pair", before, last),
                    ("tree", parent, slot, before, last),
                ],
                table,
                "all",
            )
        actions = [(k, prob.get(k, 1e-11)) for k in p.lib.labels]
        if p.hyp:
            mass = prob.get("@", 1e-11) / len(p.hyp)
            actions.extend((k, mass) for k in p.hyp)
        norm = sum(v for _, v in actions)
        actions.sort(key=lambda x: -x[1])
        return [(k, log(v / norm)) for k, v in actions], cost

    def predict(self, active):
        self.calls += len(active)
        rows = [self.ranking(i, k) for i, k in active]
        self.estimates = [cost for _, cost in rows]
        return [scores for scores, _ in rows]


def run(a):
    import torch

    torch.set_num_threads(1)
    begin = perf_counter()
    inputs = questions(a.root, a.split)
    dest = a.root / "runs" / a.name
    dest.mkdir(exist_ok=False)
    table = Table(torch.load(a.weights, weights_only=True, map_location="cpu"))
    problems = make_problems(a.root, inputs, True)
    caps = {METHOD: a.cap}
    solutions = []
    for i in range(0, len(inputs), a.batch):
        items = inputs[i : i + a.batch]
        batch = problems[i : i + a.batch]
        table.scope(batch)
        rows = solve(items, batch, {METHOD: STRATEGIES[METHOD]}, caps, table)
        solutions.extend(rows)
        print(
            a.name,
            len(solutions),
            sum(q["results"][METHOD]["won"] for q in solutions),
            round(perf_counter() - begin, 1),
            flush=True,
        )
    write(dest / "predictions.jsonl", solutions)
    save(
        dest / "plan.json",
        dict(
            split=a.split,
            caps=caps,
            weights=checksum(a.weights),
            public=checksum(a.root / "data" / (a.split + ".public.jsonl")),
            batch=a.batch,
            seconds=round(perf_counter() - begin, 3),
            prefixes=table.calls,
            predictions=checksum(dest / "predictions.jsonl"),
        ),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split")
    p.add_argument("name")
    p.add_argument("--weights", type=Path)
    p.add_argument("--batch", type=int, default=192)
    p.add_argument("--cap", nargs=2, type=int, default=[24, 16000])
    p.add_argument("--methods", nargs=1, choices=[METHOD], default=[METHOD])
    args = p.parse_args()
    if args.split == "fit":
        make(args.root, args.name)
    elif args.weights:
        run(args)
    else:
        p.error("specify a frequency table, or use fit")
