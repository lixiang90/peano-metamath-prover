"""Reproducible stochastic proof graphs, train/test split by whole graph."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from random import Random
from time import perf_counter

from .core import Arena, Claim, Game, export, key
from .circuits import build as choose_generator
from .records import guard, check_time, checksum, dump, load, read, write
from .syntax import Grammar, diagnose


def one(game):
    """Try a single rule and complete its inputs exclusively with public facts."""
    for lab in game.lib.eligible(
        game.target.goal[0] if isinstance(game.target.goal, tuple) else game.target.goal
    ):
        if game.lib.arities[lab] and not game.hyp:
            continue
        child = game.apply(game.root, lab)
        if child is None:
            continue
        todo = [child]
        while todo:
            t = todo.pop()
            if not t.goals:
                if game.closed(t):
                    return t.path
            else:
                todo.extend(v for h in game.hyp if (v := game.apply(t, h)) is not None)
    return None


def structural(lib, path):
    """Hash an anonymized proof and keep the actual dependency edges."""
    stack = []
    shape = []
    edges = []
    fork = 0
    labels = []
    for a in reversed(path):
        if a.startswith("@"):
            stack.append(None)
            shape.append("h")
        else:
            n = lib.arities[a]
            shape.append(n)
            labels.append(a)
            if n:
                children = stack[-n:]
                del stack[-n:]
                edges.extend([a, v] for v in children if v is not None)
                fork += int(sum(x is not None for x in children) >= 2)
            stack.append(a)
    if len(stack) != 1:
        raise ValueError("bad tree")
    return key(shape), fork, edges


@lru_cache(maxsize=1)
def context(base, extra):
    return Arena(base, extra)


def job(args):
    base, extra, mode, seed, n, m, weights = args
    lib = context(base, extra)
    g = choose_generator(lib, seed, weights, mode)
    probes = Random(seed ^ 56781)
    syntax = Grammar(lib)
    stats = Counter()
    rows = []
    for idx, q, steps, p in g.grow(n):
        if idx % 100 == 0:
            check_time()
        shape, forks, edges = structural(lib, steps)
        truth, _ = diagnose(q, lib, probes)
        direct = one(Game(lib, q))
        stats[truth] += 1
        if direct:
            stats["direct"] += 1
        label = f"g{seed}.{idx}"
        row = dict(
            seed=seed,
            idx=idx,
            name=label,
            id=q.identity(),
            q=q.public(),
            steps=steps,
            depth=p.depth,
            parents=p.parents,
            shape=shape,
            forks=forks,
            edges=edges,
            status=truth,
            direct=bool(direct),
        )
        rows.append(row)
    unknown = []
    hyp = Random(seed ^ 77979)
    for i in range(m):
        if rows and hyp.getrandbits(1):
            original = hyp.choice(rows)
            q = syntax.mutate(Claim.read(original["q"]), hyp)
            parent = original["id"]
        else:
            q = syntax.fresh(hyp)
            parent = None
        status, assignment = diagnose(q, lib, probes, conjecture=True)
        unknown.append(
            dict(
                seed=seed,
                q=q.public(),
                id=q.identity(),
                status=status,
                parent=parent,
                assignment=assignment,
            )
        )
    return dict(seed=seed, **g.stats, **stats, draws=g.draws, uses=g.uses), rows, unknown


def effective(rows):
    c = Counter(rows)
    total = sum(c.values())
    return dict(
        n=total,
        unique=len(c),
        max_share=round(max(c.values(), default=0) / max(total, 1), 5),
        effective=round(total**2 / max(1, sum(x * x for x in c.values())), 2),
    )


def describe(rows):
    return dict(
        n=len(rows),
        depth=Counter(r["depth"] for r in rows),
        hypotheses=Counter(len(r["q"][1]) for r in rows),
        source=Counter(r["status"] for r in rows),
        proofs=effective(r["steps"][0] for r in rows),
        shape=effective(r["shape"] for r in rows),
        forks=sum(r["forks"] > 0 for r in rows),
        rules=len({n for r in rows for n in r["steps"] if not n.startswith("@")}),
        parents=len({r["seed"] for r in rows}),
    )


def combined(folders, kind="private"):
    for folder in folders:
        folder = Path(folder)
        info = read(folder / "summary.json")
        path = folder / (kind + ".jsonl.gz")
        if checksum(path) != info["files"][kind]:
            raise ValueError(f"dataset integrity failed {path}")
        yield from load(path)


def build(a):
    t = perf_counter()
    allowed = [a.base, a.out, *([a.extra] if a.extra else []), *([a.weights] if a.weights else [])]
    guard(*allowed)
    check_time()
    a.out.mkdir(parents=True, exist_ok=False)
    lib = context(a.base, a.extra)
    weights = read(a.weights)["weights"] if a.weights else None
    specs = [
        (a.base, a.extra, a.mode, s, a.attempts, a.unknown, weights)
        for s in range(a.seed, a.seed + a.graphs)
    ]
    seen, stats, rows, unknown, accepted = set(), [], [], [], []
    with ProcessPoolExecutor(a.workers, initializer=guard, initargs=tuple(allowed)) as workers:
        for counts, dataset, proposals in workers.map(job, specs):
            check_time(a.out)
            stats.append(counts)
            for r in dataset:
                r["unique"] = r["id"] not in seen
                seen.add(r["id"])
                r["eligible"] = (
                    r["unique"]
                    and not r["direct"]
                    and r["status"] != "conflict"
                    and r["depth"] >= a.minimum
                )
                if r["eligible"]:
                    accepted.append(r)
                rows.append(r)
            unknown.extend(proposals)
            if len(stats) % 8 == 0:
                print(
                    "graphs",
                    len(stats),
                    "generated",
                    len(rows),
                    "accepted",
                    len(accepted),
                    flush=True,
                )
    for r in unknown:
        r["unique"] = r["id"] not in seen
        seen.add(r["id"])
        r["eligible"] = (
            r["unique"]
            and r["status"] not in ("counterexample", "conflict")
            and r["q"][0] not in r["q"][1]
        )
    files = {}
    for name, data in (
        ("graph", stats),
        ("private", rows),
        ("unknown", unknown),
        ("public", ({"id": r["id"], "q": r["q"]} for r in accepted)),
        ("guesses", ({"id": r["id"], "q": r["q"]} for r in unknown if r["eligible"])),
    ):
        path = a.out / (name + ".jsonl.gz")
        dump(path, data)
        files[name] = checksum(path)
    print("export", len(rows), flush=True)
    cert = export(
        lib, a.out / "generated.mm", ((r["name"], Claim.read(r["q"]), r["steps"]) for r in rows)
    )
    report = dict(
        configuration={k: str(v) if isinstance(v, Path) else v for k, v in vars(a).items()},
        files=files,
        certificate=cert,
        generated=describe(rows),
        eligible=describe(accepted),
        unique=sum(int(r["unique"]) for r in rows),
        direct=sum(r["direct"] for r in rows),
        raw=sum(r["attempts"] for r in stats),
        unrecoverable=sum(r.get("unrecoverable", 0) for r in stats),
        unknown=dict(
            n=len(unknown),
            status=Counter(r["status"] for r in unknown),
            eligible=sum(int(r["eligible"]) for r in unknown),
        ),
        draws=effective(k for item in stats for k, n in item["draws"].items() for _ in range(n)),
        seconds=round(perf_counter() - t, 3),
    )
    write(a.out / "summary.json", report)
    print(report["eligible"], report["unknown"], report["seconds"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--extra", type=Path)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--graphs", type=int, default=32)
    p.add_argument("--attempts", type=int, default=600)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--unknown", type=int, default=100)
    p.add_argument("--minimum", type=int, default=2)
    p.add_argument("--weights", type=Path)
    p.add_argument(
        "--mode",
        choices=["uniform", "links", "reference", "closed", "frontier", "diverse"],
        default="uniform",
    )
    build(p.parse_args())
