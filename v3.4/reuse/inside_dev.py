"""Development comparison of online rules, never on test scores."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from .common import (
    HERE,
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    require,
    seal,
)
from .cuts import tree
from .generate import validate
from .interior import Live
from .lock import load_lock
from .panel import load_shelves
from .policy import load
from .tail import Engine


def inventory(g, lock, n, label, committed):
    prior, extra, _, indices = load_shelves(lock, n, [label])
    if committed <= 0 or committed > len(prior):
        raise ValueError("need committed entries")
    return prior[:-committed], prior[-committed:], extra, indices


def exposure(g, lock, n, old):
    from evolution.proof import Derivation

    bank = read(lock / "banks" / (n + ".json.gz"))["bank"]
    return Inventory(g, [d.q for d in old] + [Derivation.read(r["derivation"]).q for r in bank])


def composition(arities, path, offset):
    if not any(i >= offset for i in path):
        return Counter()
    stack = [(tree(arities, path), False)]
    counts = Counter()
    while stack:
        (i, branches), above = stack.pop()
        if i >= offset:
            counts.update(calls=1, inside=int(any(t[0] >= 0 for t in branches)), nested=int(above))
        stack.extend((t, above or i >= offset) for t in branches)
    counts["members"] = len({i for i in path if i >= offset})
    return counts


def survey(job):
    a, n, plan = job
    cfg = plan["config"]
    folder = a.out / n
    g = load_base(a.root, n)
    if (
        checksum(a.source / n / "questions.json.gz") != plan["questions"][n]
        or g.info["sha"] != plan["origins"][n]
    ):
        raise ValueError("source changed")
    old, early, new, indices = inventory(g, a.lock, n, cfg["book"], plan["early"])
    optional = early + new
    controller = load(a.lock / "core")
    qlist = questions(a.source, n)
    order = sorted(range(len(qlist)), key=lambda i: key([cfg["seed"], n, qlist[i].tag()]))[
        : cfg["limit"]
    ]
    inv = exposure(g, a.lock, n, old + early)
    qs = [qlist[i] for i in order]
    valid = [inv.prior(q) is None for q in qs]
    solver = Live(g, controller, old, optional, {**cfg, "mode": "ordinary"})
    late = Engine(g, controller, old + early, new, {**cfg, "committed": len(early)})
    arities = [len(x.statement.premises) for x in solver.db]
    masks = {"none": 0, "first": (1 << len(early)) - 1, "all": solver.full}
    rows = {}
    stats = {}
    tic = perf_counter()
    for name, choice in cfg["variants"].items():
        setting = {**cfg, **choice}
        delay = choice["mode"] == "late"
        mask = masks[choice["use"]]
        if not delay:
            solver.settings(setting)
        cells = []
        count = Counter()
        for i, q in enumerate(qs):
            if not i % 48:
                stop(a.out)
            t = process_time()
            ans = late.solve(q, late.index.full)[0] if delay else solver.solve(q, mask)
            cost = process_time() - t
            strict = solver.checked(q, ans.path) and valid[i]
            uses = composition(arities, ans.path, solver.offset)
            base = rows.get("base")
            reference = base[i] if base is not None else (ans.public(), strict)
            extra = bool(not reference[0][0] and strict)
            count.update(
                n=1,
                eligible=int(valid[i]),
                won=int(bool(ans.path)),
                strict=int(strict),
                up=int(strict and not reference[1]),
                down=int(not strict and reference[1]),
                lifted=int(extra and bool(uses)),
                used=int(bool(uses)),
                inside=int(extra and uses["inside"] > 0),
                nested=int(extra and uses["nested"] > 0),
                joint=int(extra and uses["members"] > 1),
                expanded=ans.expanded,
                tested=ans.tested,
                cpu=cost,
            )
            cells.append((ans.public(), int(strict)))
        rows[name] = cells
        stats[name] = count
    write(folder / "answers.json.gz", dict(ids=order, methods=rows))
    seal(
        folder,
        dict(
            system=n,
            base=g.info["sha"],
            plan=key(plan),
            results=stats,
            indices=indices,
            seconds=perf_counter() - tic,
        ),
        ["answers.json.gz"],
    )
    return n, len(qs), round(perf_counter() - tic, 1)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("corpus", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/successor")
    p.add_argument("--limit", type=int)
    a = p.parse_args()
    cfg = read(a.config)
    if a.limit is not None:
        cfg["limit"] = a.limit
    if cfg["source"] != "sandbox" or read(a.corpus / "plan.json")["config"]["stage"] != cfg["source"]:
        raise ValueError("development source required")
    if next(iter(cfg["variants"])) != "base":
        raise ValueError("baseline first")
    a.source = a.corpus / "public"
    ref = load_lock(a.lock)
    plan = dict(
        config=cfg,
        origins=origins(a),
        lock=checksum(a.lock / "lock.json"),
        early=ref["experiment"]["committed"],
        questions={n: validate(a.corpus, n, False)["questions.json.gz"] for n in a.systems},
    )
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    parallel(
        survey,
        jobs,
        [*bases(a), a.out, a.lock / "core", a.lock / "banks", a.lock / "admit", a.source],
        a.workers,
    )
    finish(a.out, a.systems)
    data = {label: Counter() for label in cfg["variants"]}
    for n in a.systems:
        for name, cnt in require(a.out, n)["results"].items():
            data[name].update(cnt)
    write(a.out / "totals.json", data)
    for label, v in data.items():
        print(
            label,
            *[v[k] for k in ("won", "strict", "up", "down", "inside", "joint", "nested", "tested")],
            round(v["cpu"], 2),
        )
