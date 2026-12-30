"""Discover theorems requiring no hypotheses by random forward saturation.

The state is a growing set of verified fragments. A join consumes exactly
one compatible open premise. No particular symbol or logic is required.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter

from .ledger import EXE, read, seed_of, stop, write
from .proof import Packet
from .study import basis, grammar, parallel
from .synthesis import Frontier, Limits, action_count, height
from .terms import alpha_shape
from .validation import checked


class Closure(Frontier):
    """Prefer pending clauses with at least one outstanding, fillable slot."""

    def __init__(self, g, available, seed, limits):
        super().__init__(g, available, seed, limits, "pool")

    def fulfill(self, i):
        item = self.pieces[i]
        q = item.q
        possible = []
        for slot, t in enumerate(q.premises):
            allowed = self.products.mask(t, q.sorts)
            choices = allowed & self.closed
            # Treat a slot without a closed head match as an opportunity to
            # bind other slots first. An open fragment can still be tried.
            if choices:
                possible.append((choices.bit_count(), self.rng.random(), slot, choices))
        if not possible:
            return None
        _, _, s, options = min(possible)
        idx = self.take(options, ~self.old_products, 0.54)
        return i, s, idx

    def draw(self):
        rng = self.rng
        focus = self.focus
        # Keep the original generator in the support, even when few closed
        # starting facts exist. A proof with assumptions may be valuable later.
        if rng.random() < 0.11:
            return super().draw()
        if focus is not None and self.cost[focus] < self.limits.actions and rng.random() < 0.8:
            item = self.pieces[focus]
            if item.q.premises:
                step = self.fulfill(focus)
                if step is not None:
                    return step
            else:
                valid = self.edges.mask(item.q.goal, item.q.sorts)
                if valid:
                    slot = self.take(valid, self.old_edges, 0.68)
                    i, s = self.inputs[slot]
                    return i, s, focus
        # Relative to purely uniform sampling this spends more joins on
        # closing partial proofs before starting a new branch.
        if self.active and self.closed:
            for _ in range(3):
                i = self.take(self.active, ~self.old_products, 0.42)
                if self.cost[i] >= self.limits.actions:
                    continue
                step = self.fulfill(i)
                if step is not None:
                    return step
        return super().draw()


def compare_job(args):
    a, n, s = args
    tic = perf_counter()
    base = basis(a.root, n)
    g = grammar(base)
    library = [x.statement for x in g.blueprints]
    old = set()
    for src in a.exclude:
        old.update(read(src / n / "public.json.gz")["statements"])
    stats = {}
    packet = Packet(base, g)
    directory = a.out / n / str(s)
    for method in a.methods:
        stop(a.out)
        cfg = Limits(a.open, a.scale, a.actions)
        seed = seed_of(s, "closed", method)
        if method == "closure":
            gen = Closure(g, library, seed, cfg)
        else:
            gen = Frontier(g, library, seed, cfg, method)
        table = Counter()
        shapes = set()
        traces = set()
        public = set()
        kept = []
        for item in gen.run(a.draws):
            if item.q.premises:
                continue
            tag = item.q.tag()
            if tag in public:
                continue
            public.add(tag)
            length = action_count(item.path)
            h = height(item.path, library)
            table.update(closed=1, steps=length, depth=h)
            if tag in old:
                continue
            table["fresh"] += 1
            if length < a.min_steps:
                continue
            table.update(long=1, deep=int(h >= 5))
            shapes.add(alpha_shape(item.q, g.outputs))
            traces.add(item.path)
            packet.append(item)
            kept.append(item.public())
        stats[method] = dict(table, shapes=len(shapes), patterns=len(traces), events=gen.stats)
        write(directory / (method + ".json.gz"), kept)
    if not packet.n:
        raise ValueError("no admissible statements")
    check = checked(packet, directory, "closed", a.official)
    write(directory / "closed.json", dict(stats=stats, seed=s, system=n, check=check))
    return n, s, packet.n, round(perf_counter() - tic, 1)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--methods", nargs="+", default=["pool", "walk", "branch", "closure"])
    p.add_argument("--draws", type=int, default=900)
    p.add_argument("--min-steps", type=int, default=3)
    p.add_argument("--scale", type=int, default=92)
    p.add_argument("--actions", type=int, default=15)
    p.add_argument("--open", type=int, default=4)
    p.add_argument("--start", type=int, default=433000)
    p.add_argument("--count", type=int, default=1)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--official", action="store_true")
    p.add_argument("--exclude", type=Path, nargs="*", default=[])
    a = p.parse_args()
    tasks = [(a, n, s) for s in range(a.start, a.start + a.count) for n in a.names]
    parallel(
        compare_job, tasks, a.workers, [a.out, EXE, *a.exclude, *(basis(a.root, n) for n in a.names)]
    )
    totals = {}
    for _, n, s in tasks:
        notes = read(a.out / n / str(s) / "closed.json")["stats"]
        for m, row in notes.items():
            if row["events"]["draws"] != a.draws:
                raise ValueError("attempts")
            totals.setdefault(n, {}).setdefault(m, Counter()).update(
                {k: x for k, x in row.items() if k != "events"}
            )
    write(a.out / "summary.json", totals)
    for n, by_method in totals.items():
        print(n, [(k, v["long"], v["deep"]) for k, v in by_method.items()])
