"""A value target based on actual restarts at live encounters.

The second half of each probe stream supplies labels for the first half and
vice versa. The records describe one candidate at a time. Each pair requires
two separate proof contexts and no mutual typed generalization.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time
import numpy as np

from evolution.dataset import save_npz
from evolution.known import Inventory
from evolution.ledger import checksum, key, read, write, stop
from evolution.proof import Derivation
from .common import bases, cli, declare, finish, load_base, parallel, pending, questions, require, seal
from .evidence import Use, layout, unrelated
from .generate import validate
from .joint import outside
from .policy import load
from .profiles import structural
from .stress import history

NAMES = (
    "visible",
    "matches",
    "fees",
    "partial",
    "last",
    "depth",
    "siblings",
    "restarts",
    "successful",
    "applied",
    "strict",
    "credit",
    "single",
    "closed",
    "acyclic",
    "clean",
    "deep",
    "hard",
    "outer",
    "batches",
    "sources",
    "repeat",
    "clean_repeat",
    "hard_repeat",
    "simple",
    "effort",
)
AT = {name: i for i, name in enumerate(NAMES)}
LABELS = ("strict", "clean", "hard", "independent")


def repeated(g, qs, uses):
    return any(unrelated(g, qs, a, b) for j, a in enumerate(uses) for b in uses[:j])


def extract(g, qs, schedule, observations, old, entries, archive, training, split):
    library = old + entries
    offset = len(g.blueprints) + len(old)
    # Only a direction's own history can be seen. Combined evidence is formed
    # separately for deployment; distinct contexts cannot be added as counts.
    parts = ("left", "right", "both")
    bins = {side: [[0.0] * len(NAMES) for _ in entries] for side in parts}
    refs = {side: defaultdict(list) for side in parts}
    support = {name: [[] for _ in entries] for name in ("strict", "clean", "hard")}
    flags = {}
    for i, (row, where) in enumerate(zip(observations, schedule, strict=True)):
        if not i % 100:
            stop()
        direct, base, exposure, outcomes, deep = row
        if direct is not None or base[0][0]:
            if exposure or outcomes or deep:
                raise ValueError("ineligible search counted")
            continue
        batch, mode = where
        side = "left" if batch < split else "right"
        local = bins[side]
        for j, record in exposure.items():
            attempts, cost, partial, last, dep, siblings = record
            cell = local[int(j)]
            cell[0] += 1
            cell[1] += attempts
            cell[2] += cost
            cell[3] += partial
            cell[4] += last
            cell[5] += dep
            cell[6] += siblings
        degree = sum(bool(present and verdict[1]) for j, ans, verdict, present in outcomes)
        if bool(degree) != bool(deep) or len(deep) not in (0, 2):
            raise ValueError("missing depth control")
        if degree:
            flags[i] = [archive.prior(qs[i]), training.prior(qs[i])]
        for j, ans, verdict, present in outcomes:
            if str(j) not in exposure:
                raise ValueError("absent action")
            cell = local[j]
            cell[AT["restarts"]] += 1
            cell[AT["effort"]] += ans[2]
            if not ans[0]:
                continue
            cell[AT["successful"]] += 1
            if not present:
                continue
            cell[AT["applied"]] += 1
            if not verdict[1]:
                continue
            context = outside(g, library, ans[0], [offset + j])
            if context is None or not degree:
                raise ValueError("no external use")
            use = Use(i, batch, mode, context)
            simple = not verdict[2]
            clean = simple and all(x is None for x in flags[i])
            stable = not any(item[0][0] for item in deep)
            hard = clean and stable
            cell[AT["strict"]] += 1
            cell[AT["credit"]] += 1 / degree
            cell[AT["single"]] += int(degree == 1)
            cell[AT["closed"]] += int(not qs[i].premises)
            cell[AT["acyclic"]] += int(simple)
            cell[AT["clean"]] += int(clean)
            cell[AT["deep"]] += int(stable)
            cell[AT["hard"]] += int(hard)
            cell[AT["simple"]] += int(use.context.count(-2) == 1 and simple)
            for field, valid in (("strict", True), ("clean", clean), ("hard", hard)):
                if valid:
                    support[field][j].append(i)
            for node in (side, "both"):
                refs[node][j].append((use, clean, hard))
    data = {field: np.asarray(value, dtype=np.float32) for field, value in bins.items()}
    data["both"] = data["left"] + data["right"]
    summary = {}
    for side in parts:
        matrix = data[side]
        for j, events in refs[side].items():
            scopes = [u for u, _, _ in events]
            matrix[j, AT["outer"]] = len({u.context for u in scopes})
            matrix[j, AT["batches"]] = len({u.batch for u in scopes})
            matrix[j, AT["sources"]] = len({u.mode for u in scopes})
            matrix[j, AT["repeat"]] = int(repeated(g, qs, scopes))
            matrix[j, AT["clean_repeat"]] = int(repeated(g, qs, [u for u, c, h in events if c]))
            matrix[j, AT["hard_repeat"]] = int(repeated(g, qs, [u for u, c, h in events if h]))
        summary[side] = dict(
            sums=dict(zip(NAMES, matrix.sum(axis=0, dtype=np.float64).tolist(), strict=True)),
            nonzero=dict(zip(NAMES, (matrix > 0).sum(axis=0).tolist(), strict=True)),
        )
    return data, support, summary, flags


def features(data, side, visible=True):
    x = data[side]

    def v(name):
        return x[:, AT[name]]

    scale = 2 if side == "both" else 1
    counts = np.log1p(x / scale)
    for field in ("repeat", "clean_repeat", "hard_repeat"):
        counts[:, AT[field]] = v(field)
    ratios = [
        v(a) / (1 + v(b))
        for a, b in (
            ("partial", "visible"),
            ("last", "visible"),
            ("restarts", "visible"),
            ("strict", "restarts"),
            ("clean", "strict"),
            ("hard", "strict"),
            ("single", "strict"),
            ("outer", "strict"),
            ("credit", "strict"),
            ("acyclic", "strict"),
            ("siblings", "matches"),
            ("fees", "matches"),
        )
    ]
    return np.column_stack(
        [
            data["encoding"],
            data["info"],
            data["structure"],
            np.full(len(x), float(visible)),
            counts * int(visible),
            np.column_stack(ratios) * int(visible),
        ]
    ).astype(np.float32)


def label(data, part):
    return data[part][:, [AT[k] for k in ("strict", "clean", "hard", "repeat")]]


def structure(rows):
    return np.asarray(
        [
            [np.log1p(r["topology"].get(name, 0)) for name in ("unary", "join", "balanced")]
            + [np.log1p(len(r["sources"]))]
            for r in rows
        ],
        dtype=np.float32,
    )


def worker(job):
    a, n, plan = job
    g = load_base(a.root, n)
    folder = a.out / n
    tic, cpu = perf_counter(), process_time()
    for path, field in ((a.needs, "observed"), (a.catalog, "book")):
        if checksum(path / "complete.json") != plan[field] or require(path, n)["base"] != g.info["sha"]:
            raise ValueError("changed experiment")
    if (
        checksum(a.source / "public" / n / "questions.json.gz") != plan["questions"][n]
        or checksum(a.training / n / "questions.json.gz") != plan["training"][n]
        or checksum(a.source / "hidden" / n / "sampling.json.gz") != plan["schedule"][n]
    ):
        raise ValueError("changed labels")
    bank = read(a.catalog / n / "catalog.json.gz")
    options = [Derivation.read(row["derivation"]) for row in bank]
    old = [Derivation.read(d) for d in read(a.catalog / n / "baseline.json.gz")]
    learned = Inventory(g, questions(a.training, n))
    archive = history(g, a.archive / n, plan["archive"][n])
    logs = read(a.needs / n / "logs.json.gz")
    targets = questions(a.source / "public", n)
    sources = layout(read(a.source / "hidden" / n / "sampling.json.gz"))
    values, cover, summary, flags = extract(
        g, targets, sources, logs, old, options, archive, learned, plan["half"]
    )
    values.update(structural(g, load(a.model), bank), structure=structure(bank))
    save_npz(folder / "features.npz", values)
    write(folder / "sets.json.gz", cover)
    write(folder / "novelty.json.gz", flags)
    note = dict(
        system=n,
        base=g.info["sha"],
        plan=key(plan),
        summary=summary,
        cpu=process_time() - cpu,
        seconds=perf_counter() - tic,
    )
    seal(folder, note, ["features.npz", "sets.json.gz", "novelty.json.gz"])
    counts = summary["both"]["sums"]
    return n, *[
        int(counts[f]) for f in ("strict", "clean", "hard", "repeat", "clean_repeat", "hard_repeat")
    ]


def inputs(src):
    rows = []
    plan = read(src / "plan.json")
    if plan["columns"] != list(NAMES) or plan["labels"] != list(LABELS):
        raise ValueError("wrong feature vocabulary")
    for n in plan["origins"]:
        require(src, n)
        with np.load(src / n / "features.npz", allow_pickle=False) as z:
            data = {k: z[k] for k in z.files}
        for a, b in [("left", "right"), ("right", "left")]:
            rows.append(
                (
                    features(data, a),
                    features(data, a, False),
                    label(data, b),
                    data["fold"],
                    data[a][:, AT["strict"]],
                )
            )
    return [np.concatenate(part) for part in zip(*rows)]


def main():
    p = cli(ArgumentParser(description=__doc__), config=False)
    for name in ("needs", "catalog", "source", "training", "archive", "model"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    run = read(a.needs / "plan.json")
    if (
        run["book"] != checksum(a.catalog / "complete.json")
        or run["model"] != checksum(a.model / "model.json")
        or run["limit"] is not None
        or run["config"]["source"] not in ("encounters", "crucible")
        or read(a.source / "plan.json")["config"]["stage"] != run["config"]["source"]
    ):
        raise ValueError("wrong development input")
    core = read(a.catalog / "plan.json")
    plan = dict(
        origins=run["origins"],
        questions=run["questions"],
        observed=checksum(a.needs / "complete.json"),
        book=run["book"],
        columns=list(NAMES),
        labels=list(LABELS),
        model=run["model"],
        training=core["memory"],
        archive=core["history"],
        half=read(a.source / "plan.json")["config"]["batches"] // 2,
        schedule={n: validate(a.source, n)["sampling.json.gz"] for n in a.systems},
    )
    a.training = a.training / "public"
    declare(a.out, plan)
    jobs = [(a, n, plan) for n in a.systems if pending(a.out, n, a.resume)]
    paths = [a.source / "hidden" / n / "sampling.json.gz" for n in a.systems]
    parallel(
        worker,
        jobs,
        [
            *bases(a),
            *paths,
            a.source / "public",
            a.training,
            a.catalog,
            a.model,
            a.needs,
            a.archive,
            a.out,
        ],
        a.workers,
    )
    finish(a.out, a.systems)
    for field in ("left", "right", "both"):
        print(
            field,
            sum((Counter(require(a.out, n)["summary"][field]["sums"]) for n in a.systems), Counter()),
        )
