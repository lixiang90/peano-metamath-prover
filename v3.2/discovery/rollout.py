"""Look for cheaper proofs and quantify observable first-action alternatives."""

from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from pathlib import Path
from random import Random
from time import perf_counter
import argparse

from .records import check_time, guard, read, write, checksum, dump, load
from .core import Arena, Claim, Game, label_for, export
from .official import confirmed
from .search import legal, run, tie


def initialize(folder):
    global LIB
    guard(folder)
    LIB = Arena(folder)


def line(row):
    # No access to the generating proof, its root rule or its position.
    game = Game(LIB, Claim.read(row["q"]))
    root, work, cut = legal(game, game.root)
    if cut:
        raise ValueError("increase the enumeration budget")
    root.sort(key=lambda a: (a.cost, tie(game, a)))
    alts = root[:2]
    rng = Random(int(row["id"][:16], 16))
    if len(root) > 2:
        alts.append(rng.choice(root[2:]))
    trial = []
    # Each policy is evaluated independently, with the remaining work charged.
    for option in alts:
        r = run(game, option.after, limit=23, work=16000 - work)
        v = r.row()
        v.update(step=option.step, expanded=1 + r.expanded, work=work + r.work)
        trial.append(v)
    return dict(id=row["id"], trials=trial)


def build(args):
    t = perf_counter()
    guard(args.base, args.out, *(p / "public.jsonl.gz" for p in args.inputs))
    args.out.mkdir(parents=True, exist_ok=False)
    source = {}
    for folder in args.inputs:
        for r in load(folder / "public.jsonl.gz"):
            if set(r) != {"q", "id"}:
                raise ValueError("nonpublic input")
            source.setdefault(r["id"], r)
    print("read", len(source), "questions", flush=True)
    answers = []
    with ProcessPoolExecutor(args.workers, initializer=initialize, initargs=(args.base,)) as pool:
        for row in pool.map(line, source.values(), chunksize=8):
            answers.append(row)
            if len(answers) % 500 == 0:
                check_time(args.out)
                print(len(answers), round(perf_counter() - t, 1), flush=True)
    lib = Arena(args.base)
    wins = {}
    stats = Counter()
    for x in answers:
        q = Claim.read(source[x["id"]]["q"])
        stats["states"] += 1
        saved = []
        for y in x["trials"]:
            stats["actions"] += 1
            if y["won"]:
                saved.append(y)
                label = label_for(q, y["path"])
                wins[label] = (label, q, y["path"])
                y["label"] = label
        stats["any"] += bool(saved)
        stats["partial"] += 0 < len(saved) < len(x["trials"])
        stats["multiple"] += len(saved) > 1
    print(stats, "exporting", len(wins), flush=True)
    file = args.out / "replay.jsonl.gz"
    dump(file, answers)
    cert = export(lib, args.out / "replay.mm", wins.values())
    write(
        args.out / "summary.json",
        dict(
            counts=stats,
            sha256=checksum(file),
            certificate=cert,
            inputs={str(p): checksum(p / "public.jsonl.gz") for p in args.inputs},
            seconds=round(perf_counter() - t, 2),
        ),
    )


def read_trials(folder):
    info = read(folder / "summary.json")
    if info["certificate"]["sha256"] != confirmed(folder / "replay.mm")["sha256"]:
        raise ValueError("unverified paths")
    file = folder / "replay.jsonl.gz"
    if checksum(file) != info["sha256"]:
        raise ValueError("corrupt replay")
    return {r["id"]: r["trials"] for r in load(file)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("inputs", type=Path, nargs="+")
    p.add_argument("--workers", type=int, default=6)
    build(p.parse_args())
