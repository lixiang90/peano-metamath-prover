"""Learn future *effective* applications on the frozen shared action encoder."""

from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from time import perf_counter
import numpy as np
from evolution.dataset import save_npz
from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from evolution.proof import Derivation, rules
from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    parallel,
    pending,
    questions,
    raw,
    require,
    seal,
)
from .evidence import Use, layout
from .joint import outside
from .lock import load_lock
from .payout import AT, features, repeated
from .roles import used
from .diagnostics import ancestor_repeat

LABELS = ("strict", "clean", "qualified", "qualified_repeat")


def admissible(g, db, old, q, d, v, path):
    instances = used(g, db, q, d, v, path)
    return all(
        len(d.q.premises) == len(x.q.premises)
        and x.q.goal not in x.q.premises
        and old.prior(x.q) is None
        and not ancestor_repeat(g, x)
        for x in instances
    )


def worker(job):
    a, n, plan = job
    tic = perf_counter()
    g = load_base(a.root, n)
    for f in [a.needs, a.profiles]:
        if require(f, n)["base"] != g.info["sha"]:
            raise ValueError("wrong source")
    questions_ = a.source / "public" / n / "questions.json.gz"
    sampling = a.source / "hidden" / n / "sampling.json.gz"
    if checksum(questions_) != plan["questions"][n] or checksum(sampling) != plan["schedule"][n]:
        raise ValueError("unexpected data")
    book = read(a.lock / "banks" / (n + ".json.gz"))
    prior = [Derivation.read(x) for x in book["prior"]]
    entries = [Derivation.read(x["derivation"]) for x in book["bank"]]
    history = Inventory(
        g, raw(g) + [d.q for d in prior] + [Derivation.read(v).q for v in book["installed"]]
    )
    db = rules(g, prior + entries)
    offset = len(g.blueprints) + len(prior)
    qs = questions(a.source / "public", n)
    schedule = layout(read(sampling))
    logs = read(a.needs / n / "logs.json.gz")
    cover = read(a.profiles / n / "sets.json.gz")
    clean = {(j, i) for j, cases in enumerate(cover["clean"]) for i in cases}
    confirmed = set()
    supports = [[] for _ in entries]
    events = defaultdict(list)
    for i, (q, (b, m), record) in enumerate(zip(qs, schedule, logs, strict=True)):
        if not i % 100:
            stop()
        for j, result, verdict, present in record[3]:
            if (j, i) not in clean:
                continue
            if not present or not verdict[1] or verdict[2] or record[1][0][0]:
                raise ValueError("bad acquisition")
            confirmed.add((j, i))
            path = result[0]
            if admissible(g, db, history, q, entries[j], offset + j, path):
                context = outside(g, prior + entries, path, [offset + j])
                if not context:
                    raise ValueError("inert action")
                events[j].append(Use(i, b, m, context))
                supports[j].append(i)
    if confirmed != clean:
        raise ValueError("missing outcomes")
    with np.load(a.profiles / n / "features.npz", allow_pickle=False) as file:
        z = {k: file[k] for k in file.files}
    extra = {}
    for side in ("left", "right", "both"):
        scores = np.zeros((len(entries), 2), dtype=np.float32)
        for j, items in events.items():
            scope = [e for e in items if side == "both" or (side == "left") == (e.batch < plan["half"])]
            scores[j, 0] = len(scope)
            scores[j, 1] = repeated(g, qs, scope)
        if np.any(scores[:, 0] > z[side][:, AT["clean"]]):
            raise ValueError("label count exceeds clean observations")
        extra["q_" + side] = scores
    folder = a.out / n
    save_npz(folder / "features.npz", {**z, **extra})
    write(folder / "support.json.gz", supports)
    info = dict(
        base=g.info["sha"],
        plan=key(plan),
        system=n,
        seconds=perf_counter() - tic,
        labels={k: v.sum(0).tolist() for k, v in extra.items()},
        clean=len(clean),
        positive=len(events),
    )
    seal(folder, info, ["features.npz", "support.json.gz"])
    return n, len(clean), len(events), info["labels"]["q_both"]


def inputs(folder):
    plan = read(folder / "plan.json")
    if plan["labels"] != list(LABELS):
        raise ValueError("wrong targets")
    data = []
    for n in plan["origins"]:
        require(folder, n)
        with np.load(folder / n / "features.npz", allow_pickle=False) as z:
            x = {k: z[k] for k in z.files}
        for side, other in [("left", "right"), ("right", "left")]:
            labels = np.column_stack([x[other][:, [AT["strict"], AT["clean"]]], x["q_" + other]])
            data.append(
                (
                    features(x, side),
                    features(x, side, False),
                    labels,
                    x["fold"],
                    x[side][:, AT["strict"]],
                )
            )
    return [np.concatenate(column) for column in zip(*data)]


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for name in ("source", "profiles", "needs"):
        p.add_argument(name, type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/future")
    a = p.parse_args()
    frozen = load_lock(a.lock)
    plan = read(a.profiles / "plan.json")
    if (
        frozen["training"] != plan
        or plan["observed"] != checksum(a.needs / "complete.json")
        or read(a.lock / "value/value.json")["sources"] != [checksum(a.profiles / "complete.json")]
    ):
        raise ValueError("not the frozen discovery stream")
    plan.update(
        labels=LABELS, lock=checksum(a.lock / "lock.json"), source=checksum(a.profiles / "complete.json")
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    schedule = [a.source / "hidden" / n / "sampling.json.gz" for n in a.systems]
    parallel(
        worker,
        jobs,
        [*bases(a), a.out, a.lock / "banks", a.needs, a.profiles, a.source / "public", *schedule],
        a.workers,
    )
    finish(a.out, a.systems)
