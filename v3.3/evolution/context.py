"""Observe how rules could connect before predicting a library's value.

Only static connections of publicly offered statements are represented.
No search for any future target takes place during selection. Fitted rows
come from the two training blocks, never from either evaluation block.
"""

from argparse import ArgumentParser
from dataclasses import replace
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np

from .contact import old_questions, play, report, score
from .demand import COUPLES, DUOS, Extension, predict, regression, targets
from .experiment import input_info, network
from .features import norm
from .fragments import load
from .harness import float_array
from .ledger import EXE, checksum, key, read, seed_of, write
from .match import Table
from .proof import Derivation
from .study import basis, manifest, parallel
from .synthesis import atom, connect
from .terms import leaves, size


def edge_representation(sp, net, items, limits):
    """Represent links in both directions in a four-rule group.

    A fresh placeholder for each input discards the proof path. Masked
    candidates and claims from previous groups do not enter these statistics.
    """
    limits = replace(limits, coalesce=0.0)
    rng = Random(0)
    primitives = [atom(x.q, i) for i, x in enumerate(items)]
    table = Table(sp.g, [x.q for x in items])
    tags = []
    messages = []
    vector = []
    for k, (u, v) in enumerate(COUPLES):
        for i, j in ((u, v), (v, u)):
            a, b = primitives[i], primitives[j]
            for slot, premise in enumerate(a.q.premises):
                product = connect(sp.g.outputs, a, slot, b, rng, limits)
                if product is None:
                    continue
                q = product.q
                vars_a = set(leaves(a.q.goal))
                vars_b = set(leaves(b.q.goal))
                features = [
                    1,
                    int(table.direct(q) is None),
                    norm(size(premise)),
                    norm(size(q.goal)),
                    norm(q.words()),
                    norm(len(q.premises)),
                    norm(len(q.sorts) - len(set(leaves(q.goal)))),
                    norm(len(set(leaves(premise)) - vars_a)),
                    norm(len(b.q.sorts) - len(vars_b)),
                    int(len(vars_a) == len(a.q.sorts)),
                    int(len(vars_b) == len(b.q.sorts)),
                    int(not q.premises),
                ]
                messages.append(features)
                vector.append(sp.inspect(q).vector)
                tags.append((k, i, j))
    hidden = net.encode(float_array(vector)) if tags else None
    width = (
        hidden.shape[1] if tags else net.encode(float_array([sp.inspect(items[0].q).vector])).shape[1]
    ) + 12
    outgoing = np.zeros((4, width))
    incoming = np.zeros_like(outgoing)
    edge = np.zeros((6, width))
    for loc, (k, i, j) in enumerate(tags):
        msg = np.concatenate((messages[loc], hidden[loc]))
        outgoing[i] += msg
        incoming[j] += msg
        edge[k] += msg
    return np.concatenate((outgoing, incoming), axis=-1), edge


def observe(sp, net, items, limits):
    x, z = score(sp, net, items)
    structural = [
        edge_representation(sp, net, items[i : i + 4], limits) for i in range(0, len(items), 4)
    ]
    nodes, edges = map(np.stack, zip(*structural, strict=True))
    # Symmetry of the unordered action is explicit. The first component
    # counts compatible directed slots, and is the independent link baseline.
    left, right = np.asarray(COUPLES).T
    sides = nodes[:, left] + nodes[:, right]
    return (
        x,
        z,
        np.concatenate((x, nodes), axis=-1),
        np.concatenate((z, edges, sides), axis=-1),
        edges[:, :, 0],
    )


def train(sp, net, training, test, games, machine, n):
    cfg = machine.cfg
    start = perf_counter()
    x, z, v, w, _ = observe(sp, net, training, machine.limits)
    single, interaction = targets(games)
    dual = np.stack([single[:, i] + single[:, j] for i, j in COUPLES], axis=1) + interaction
    data = dict(
        solo=(x, single),
        joint=(z, interaction),
        context=(v, single),
        together=(w, interaction),
        direct=(w, dual),
    )
    heads = {k: regression(features, truth, cfg["penalty"]) for k, (features, truth) in data.items()}
    fitted = perf_counter()
    x, z, v, w, degree = observe(sp, net, test, machine.limits)

    def add(field, observed):
        values = predict(observed, heads[field])
        return np.stack([values[:, i] + values[:, j] for i, j in COUPLES], axis=1)

    solo = add("solo", x)
    local = add("context", v)
    scores = dict(
        link=degree,
        solo=solo,
        joint=solo + predict(z, heads["joint"]),
        context=local,
        together=local + predict(w, heads["together"]),
        direct=predict(w, heads["direct"]),
    )
    decisions = []
    for j in range(len(test) // 4):
        salt = list(range(6))
        Random(seed_of(cfg["seed"], n, "tie", j)).shuffle(salt)
        decisions.append(
            dict(
                empty=0,
                uniform=DUOS[salt[0]],
                **{k: DUOS[max(salt, key=lambda i: values[j, i])] for k, values in scores.items()},
            )
        )
    return dict(
        orders=decisions,
        heads=heads,
        nonzero=int(np.count_nonzero(single)),
        changed=int(np.count_nonzero(interaction)),
        fit=fitted - start,
        select=perf_counter() - fitted,
    )


def previous(source, n, config, required, blocked):
    """Only A outcomes are supplied. B contributes public exclusion tags."""
    folder = source / n
    commit = read(folder / "commit.json")
    if (
        checksum(folder / "commit.json") != required
        or checksum(folder / "learn.json.gz") != commit["early"]["archive"]
        or key(config) != commit["design"]
    ):
        raise ValueError("different training series")
    first = read(folder / "learn.json.gz")
    for group in first:
        for v in group["origins"]:
            blocked.add(Derivation.read(v["proof"]).q.tag())
    return first, commit["split"]


def public_tags(source, n):
    folder = source / n
    result = read(folder / "result.json")
    if checksum(folder / "future.json.gz") != result["late"]["archive"]:
        raise ValueError("exposures")
    return sorted(
        {
            Derivation.read(v["proof"]).q.tag()
            for group in read(folder / "future.json.gz")
            for v in group["origins"]
        }
    )


def one(args):
    a, n, plan = args
    cfg = plan["config"]
    folder = a.out / n
    sp, model, _, _ = network(a.root, a.models, n, False)
    base = basis(a.root, n)
    if input_info(a.root, a.models, n) != plan["inputs"][n]:
        raise ValueError("different encoder")
    old = read(a.first / "plan.json")
    if key(old) != plan["previous"] or old["pool"][n] != checksum(a.pool / n / "evidence.json"):
        raise ValueError("unrelated training blocks")
    blocked = set(old_questions(a.previous, n, old["earlier"][n]))
    for f, digest in zip(a.exclude, old["exclude"][n], strict=True):
        if checksum(f / n / "public.json.gz") != digest:
            raise ValueError("wrong exclusions")
        blocked.update(read(f / n / "public.json.gz")["statements"])
    more = read(folder / "exclusions.json.gz")
    if key(more) != plan["exclusions"][n]:
        raise ValueError("wrong B public tags")
    blocked.update(more)
    earlier, split = previous(a.first, n, old, plan["first"][n], blocked)
    items = [Derivation.read(row["proof"]) for row in load(a.pool, n)]
    Random(seed_of(old["config"]["seed"], n, "split")).shuffle(items)
    b = 4 * cfg["groups"]
    if (
        old["config"]["groups"] != cfg["groups"]
        or len(items) != 4 * b
        or len({x.q.tag() for x in items}) != 4 * b
        or key([x.q.exact() for x in items[: 2 * b]]) != split
    ):
        raise ValueError("incorrect allocation")
    machine = Extension(sp.g, cfg)
    fitting, heldout = items[2 * b : 3 * b], items[3 * b :]
    more_games, early = play(machine, sp, model, base, fitting, n, "learn", blocked, folder)
    ranking = train(sp, model, items[:b] + fitting, heldout, earlier + more_games, machine, n)
    write(folder / "book.json", ranking)
    frozen = checksum(folder / "book.json")
    write(folder / "commit.json", dict(early=early, decisions=frozen, design=key(plan)))
    _, late = play(machine, sp, model, base, heldout, n, "future", blocked, folder)
    if checksum(folder / "book.json") != frozen:
        raise ValueError("changed policy")
    write(folder / "result.json", dict(commit=checksum(folder / "commit.json"), late=late))
    return n, early["stats"]["targets"], late["stats"]["targets"], round(ranking["select"], 3)


def run(a):
    old = read(a.first / "plan.json")
    names = list(old["inputs"])
    allowed = [
        a.out,
        a.pool,
        a.previous,
        a.models,
        EXE,
        a.first / "plan.json",
        *(basis(a.root, n) for n in names),
        *(f / n / "public.json.gz" for f in a.exclude for n in names),
    ]
    excluded = {}
    for n in names:
        allowed.extend([a.first / n / "commit.json", a.first / n / "learn.json.gz"])
        tags = public_tags(a.first, n)
        excluded[n] = key(tags)
        write(a.out / n / "exclusions.json.gz", tags)
    spec = dict(
        config=read(a.config),
        inputs=old["inputs"],
        previous=key(old),
        first={n: checksum(a.first / n / "commit.json") for n in names},
        exclusions=excluded,
    )
    manifest(a.out, spec)
    jobs = [(a, n, spec) for n in names if not (a.out / n / "result.json").exists()]
    if len(jobs) != len(names) and not a.resume:
        raise ValueError("existing trial")
    parallel(one, jobs, a.workers, allowed)
    report(a, spec)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "models", "pool", "previous", "first", "config", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--exclude", nargs="+", type=Path, required=True)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--workers", type=int, default=4)
    run(p.parse_args())
