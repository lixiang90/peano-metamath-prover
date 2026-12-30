"""Feedback on interactions when random proof fragments meet on the same graph.

Test hypotheses are formed only after all selections have been committed.
Neither a proof program nor the identity of its parents enters the selector.
"""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
from pathlib import Path
from random import Random

import numpy as np

from .decks import compact_order
from .demand import (
    COUPLES,
    DUOS,
    MASKS,
    Extension,
    encodings,
    measure,
    predict,
    regression,
    results,
    targets,
)
from .experiment import input_info, network
from .fragments import load
from .harness import float_array
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .match import Table
from .proof import Derivation, Packet
from .reconstruct import double
from .slates import holm
from .stats import paired
from .study import basis, manifest, parallel
from .synthesis import connect
from .validation import checked


def joins(g, items, limits, rng):
    for j, (u, v) in enumerate(COUPLES):
        for i, k in ((u, v), (v, u)):
            for slot in range(len(items[i].q.premises)):
                item = connect(g.outputs, items[i], slot, items[k], rng, limits)
                if item is not None:
                    yield j, item


def links(g, items, limits):
    # A deterministic baseline without access to future goals.
    graph = Counter(i for i, _ in joins(g, items, replace(limits, coalesce=0), Random(0)))
    return [graph[j] for j in range(len(COUPLES))]


def generate(machine, items, seed, blocked, counts):
    g = machine.g
    cfg = machine.cfg
    direct = Table(g, [x.q for x in items])
    rng = Random(seed)
    raw = []
    for j, node in joins(g, items, machine.limits, rng):
        counts["joined"] += 1
        for depth in range(cfg["steps"] + 1):
            if depth:
                node = machine.grow(node, rng)
                if node is None:
                    break
            if depth in cfg["observe"]:
                raw.append((node, j, depth))
    rng.shuffle(raw)
    goals = []
    for node, j, depth in raw:
        identifier = node.q.tag()
        if identifier in blocked:
            counts["duplicates"] += 1
        elif direct.direct(node.q) is not None:
            counts["trivial"] += 1
        else:
            blocked.add(identifier)
            goals.append((node, j, depth))
            counts["targets"] += 1
            counts["steps_" + str(depth)] += 1
            if len(goals) >= cfg["cap"]:
                break
    return goals


def play(machine, sp, model, base, items, n, split, blocked, folder):
    packet = Packet(base, sp.g)
    games = []
    counts = Counter()
    cfg = machine.cfg
    for k in range(cfg["groups"]):
        stop()
        candidates = items[k * 4 : k * 4 + 4]
        packet.reset()
        raw = generate(machine, candidates, seed_of(cfg["seed"], n, split, k), blocked, counts)
        origins = [
            dict(proof=x.public(), parents=j, depth=depth, label=packet.append(x)) for x, j, depth in raw
        ]
        answers = measure(sp, model, [], candidates, [x.q for x, _, _ in raw], packet, cfg, shrink=False)
        games.append(dict(origins=origins, answers=answers))
    counts["trials"] = counts["targets"] * len(MASKS)
    receipt = checked(packet, folder, split, True)
    double(packet, receipt)
    file = folder / (split + ".json.gz")
    write(file, games)
    return games, dict(check=receipt, archive=checksum(file), stats=counts)


def score(sp, model, items):
    views = [sp.derived(x, []) for x in items]
    return encodings(model, views, float_array([v.vector for v in views]))


def choices(sp, model, machine, training, heldout, known, n):
    cfg = machine.cfg
    x, z = score(sp, model, training)
    lift, interaction = targets(known)
    single = regression(x, lift, cfg["penalty"])
    joint = regression(z, interaction, cfg["penalty"])
    x, z = score(sp, model, heldout)
    delta = predict(x, single)
    residual = predict(z, joint)
    policies = []
    for k in range(cfg["groups"]):
        group = heldout[4 * k : 4 * k + 4]
        ties = list(range(len(COUPLES)))
        Random(seed_of(cfg["seed"], n, "tie", k)).shuffle(ties)
        edges = links(sp.g, group, machine.limits)
        linked = [i for i in ties if edges[i]] or ties

        def best(values, options):
            return DUOS[max(options, key=lambda i: values[i])]

        additive = np.array([delta[k, u] + delta[k, v] for u, v in COUPLES])
        both = additive + residual[k]
        policies.append(
            dict(
                empty=0,
                uniform=DUOS[ties[0]],
                link=best(edges, ties),
                short=sum(1 << j for j in compact_order(group)[:2]),
                solo=best(additive, ties),
                joint=best(both, ties),
                linked_solo=best(additive, linked),
                linked_joint=best(both, linked),
            )
        )
    return dict(
        orders=policies,
        head=single,
        pairs=joint,
        nonzero=int(np.count_nonzero(lift)),
        changed=int(np.count_nonzero(interaction)),
        predictions=delta.tolist(),
        residual=residual.tolist(),
    )


def old_questions(folder, n, metadata):
    note = read(folder / n / "result.json")
    manifest = read(folder / n / "commit.json")
    if (
        checksum(folder / n / "result.json") != metadata
        or checksum(folder / n / "commit.json") != note["commit"]
    ):
        raise ValueError("wrong previous exposure")
    for series, source in (("learning", manifest), ("evaluation", note)):
        f = folder / n / (series + ".json.gz")
        if checksum(f) != source[series]:
            raise ValueError("modified previous goals")
        for group in read(f):
            for row in group["origins"]:
                yield Derivation.read(row["proof"]).q.tag()


def one(args):
    a, n, plan = args
    cfg = plan["config"]
    folder = a.out / n
    sp, model, _, _ = network(a.root, a.models, n, False)
    base = basis(a.root, n)
    if (
        input_info(a.root, a.models, n) != plan["inputs"][n]
        or checksum(a.pool / n / "evidence.json") != plan["pool"][n]
    ):
        raise ValueError("different encoding or sources")
    items = [Derivation.read(v["proof"]) for v in load(a.pool, n)]
    b = 4 * cfg["groups"]
    if len(items) < 2 * b or cfg["group_size"] != 4:
        raise ValueError("missing candidates")
    rng = Random(seed_of(cfg["seed"], n, "split"))
    rng.shuffle(items)
    training, heldout = items[:b], items[b : 2 * b]
    if {x.q.tag() for x in training} & {x.q.tag() for x in heldout}:
        raise ValueError("overlapping fragment statements")
    blocked = set(old_questions(a.previous, n, plan["earlier"][n]))
    for f, digest in zip(a.exclude, plan["exclude"][n], strict=True):
        src = f / n / "public.json.gz"
        if checksum(src) != digest:
            raise ValueError("old exposure mismatch")
        blocked.update(read(src)["statements"])
    machine = Extension(sp.g, cfg)
    games, early = play(machine, sp, model, base, training, n, "learn", blocked, folder)
    ranking = choices(sp, model, machine, training, heldout, games, n)
    write(folder / "book.json", ranking)
    frozen = checksum(folder / "book.json")
    write(
        folder / "commit.json",
        dict(
            early=early,
            decisions=frozen,
            design=key(plan),
            split=key([x.q.exact() for x in items[: 2 * b]]),
        ),
    )
    evaluation, late = play(machine, sp, model, base, heldout, n, "future", blocked, folder)
    if checksum(folder / "book.json") != frozen:
        raise ValueError("policy changed")
    write(folder / "result.json", dict(commit=checksum(folder / "commit.json"), late=late))
    return n, early["stats"]["targets"], late["stats"]["targets"], ranking["changed"]


def compute(rows, design):
    def col(method):
        return np.array([r[method] for r in rows])

    tests = {}
    for method in design["primary"]:
        u, v = method.split("/")
        tests[method] = paired(col("n"), col(u), col(v))
    holm(tests)
    return tests


def report(a, plan):
    cfg = plan["config"]
    rows = [Counter() for _ in range(cfg["groups"])]
    systems = {}
    totals = Counter()
    for n in plan["inputs"]:
        folder = a.out / n
        log = read(folder / "result.json")
        commit = read(folder / "commit.json")
        if (
            checksum(folder / "commit.json") != log["commit"]
            or commit["decisions"] != checksum(folder / "book.json")
            or commit["design"] != key(plan)
            or commit["early"]["archive"] != checksum(folder / "learn.json.gz")
            or log["late"]["archive"] != checksum(folder / "future.json.gz")
        ):
            raise ValueError("wrong conclusions")
        book = read(folder / "book.json")
        games = read(folder / "future.json.gz")
        local = Counter()
        _, joint = targets(games)
        for k, (trial, chosen) in enumerate(zip(games, book["orders"], strict=True)):
            response, count = results(trial)
            gains = Counter({m: int(response[MASKS.index(code)]) for m, code in chosen.items()})
            gains.update(
                n=count,
                oracle=int(response[5:].max()),
                minimum=int(response[5:].min()),
                nontrivial=int(np.ptp(response[5:]) > 0),
                groups=1,
                changed=int(chosen["solo"] != chosen["joint"]),
                positive=int((joint[k] > 0).sum()),
                negative=int((joint[k] < 0).sum()),
            )
            if "linked_solo" in chosen:
                gains["linked_changed"] += int(chosen["linked_solo"] != chosen["linked_joint"])
            if "context" in chosen:
                gains["joint_changes"] += int(chosen["context"] != chosen["together"])
                gains["direct_changes"] += int(chosen["context"] != chosen["direct"])
            for c in (local, totals, rows[k]):
                c.update(gains)
        systems[n] = dict(
            trial=local,
            first=commit["early"],
            second=log["late"],
            nonzero=book["nonzero"],
            interactions=book["changed"],
        )
    stats = compute(rows, cfg)
    write(
        a.out / "summary.json.gz",
        dict(
            plan=checksum(a.out / "plan.json"),
            totals=totals,
            systems=systems,
            rows=rows,
            contrasts=stats,
        ),
    )
    print(dict(totals))
    for t, v in stats.items():
        print(t, v["net"], v["ci"], v["holm"])


def run(a):
    names = list(read(a.pool / "complete.json")["systems"])
    spec = dict(
        config=read(a.config),
        inputs={n: input_info(a.root, a.models, n) for n in names},
        pool={n: checksum(a.pool / n / "evidence.json") for n in names},
        earlier={n: checksum(a.previous / n / "result.json") for n in names},
        exclude={n: [checksum(f / n / "public.json.gz") for f in a.exclude] for n in names},
    )
    manifest(a.out, spec)
    jobs = [(a, n, spec) for n in names if not (a.out / n / "result.json").exists()]
    if len(jobs) != len(names) and not a.resume:
        raise ValueError("existing run")
    parallel(
        one,
        jobs,
        a.workers,
        [
            a.out,
            a.pool,
            a.previous,
            a.models,
            EXE,
            *(basis(a.root, n) for n in names),
            *(f / n / "public.json.gz" for f in a.exclude for n in names),
        ],
    )
    report(a, spec)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "models", "pool", "previous", "config", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--exclude", nargs="+", type=Path, required=True)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--workers", type=int, default=4)
    run(p.parse_args())
