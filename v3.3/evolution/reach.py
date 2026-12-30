"""Predict which previously unseen programs help on subsequent training problems.

The fitted head receives only responses to one disjoint group of new programs.
Another selector has the extra cost of directly probing the second group. The
blind panel is created only after the admission catalogs have been committed.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np

from .access import Access
from .control import Controller
from .crossed import subset
from .decks import compact_order
from .experiment import input_info, network, record, validate_output
from .features import context
from .harness import Decisions, float_array
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .open_head import calibrate, predict
from .proof import Derivation, Packet
from .reconstruct import double
from .search import Budget
from .study import basis, manifest, parallel
from .terms import Clause
from .validation import checked
from .withdraw import execute

METHODS = ("historic", "retained", "prior", "transfer", "short", "credit", "random")


def sources(directory, n, folder, group):
    src = directory / n / folder
    if checksum(src) != read(directory / "complete.json")["systems"][n]:
        raise ValueError("changed records")
    info = read(src)
    if checksum(directory / n / group[0]) != info[group[1]]:
        raise ValueError("changed source data")
    return read(directory / n / group[0])


def test_chunk(sp, model, old, chunk, queries, cfg, packet):
    library = old + chunk
    agent = Controller(sp, model, library)
    agent.pointwise = True
    agent.solver.access = Access("smaller")
    mask = (1 << len(library)) - 1
    prefix = len(old) + len(sp.g.blueprints)
    outcomes = [Counter(cites=0, lost=0) for x in chunk]
    packet.reset()
    for item in library:
        packet.append(item, True)
    results = []
    cap = Budget(**cfg["search_budget"])
    guide = Decisions(extension=0, agenda=3.2, rank_cap=12)
    for j, q in enumerate(queries):
        stop()
        result = execute(agent, q, cap, guide, mask)
        if not result.path:
            continue
        label = packet.append(Derivation(q, tuple(result.path)))
        comparisons = []
        for idx in sorted({i - prefix for i in result.path if i >= prefix}):
            test = execute(agent, q, cap, guide, mask ^ (1 << (len(old) + idx)))
            outcomes[idx].update(cites=1, lost=int(not test.path))
            alternate = None
            if test.path:
                alternate = packet.append(Derivation(q, tuple(test.path)))
            comparisons.append([idx, test.public(), alternate])
        results.append([j, result.public(), label, comparisons])
    return outcomes, results


def probes(sp, model, earlier, items, questions, cfg, packet):
    total = []
    history = []
    for i in range(0, len(items), cfg["group"]):
        section, track = test_chunk(
            sp, model, earlier, items[i : i + cfg["group"]], questions, cfg, packet
        )
        total.extend(section)
        history.append(dict(start=i, record=track))
    return total, history


def score(sp, net, history, library, items):
    states = [sp.derived(x, []) for x in items]
    conditioning = [sp.derived(x, []) for x in library]
    obs = float_array([x.vector for x in states])
    context_rows = float_array(context(states, conditioning))
    rates = history.lookup(np.array([x.q.tag() for x in items]))
    if (rates[:, 6:] != 0).any():
        raise ValueError("known historical score")
    prediction = net.items(obs, context_rows, rates)[0][:, 1]
    return obs, prediction


def rank(sp, model, table, old, a, b, initial, cfg):
    # No results from B are accessible here.
    inputs, _ = score(sp, model, table, old, a)
    labels = [int(row["lost"] > 0) for row in initial]
    head = calibrate(model, inputs, labels, cfg["penalty"])
    states, mean = score(sp, model, table, old, b)
    utility = predict(model, head, states)
    tie = list(range(len(b)))
    Random(seed_of(cfg["seed"], "tie")).shuffle(tie)
    orders = dict(
        random=tie,
        short=compact_order(b),
        prior=sorted(tie, key=lambda i: -mean[i]),
        transfer=sorted(tie, key=lambda i: -utility[i]),
    )
    return dict(head=head, prior=mean.tolist(), transfer=utility.tolist(), orders=orders)


def one(args):
    a, n, tasks = args
    stop(a.out)
    cfg = read(a.config)
    sp, net, table, info = network(a.root, a.models, n, False)
    g = sp.g
    out = a.out / n
    plan = tasks[0]["plan"]
    before, where = next(subset(a.previous, n, "growth"))
    if (
        before["plan"]["inputs"] != plan["inputs"]
        or read(a.tape / "plan.json")["training"] != read(a.features / n / "summary.json")["source"]
        or info["source"] != checksum(a.features / n / "summary.json")
    ):
        raise ValueError("wrong training history")
    base = basis(a.root, n)
    collection = read(where / "libraries.json.gz")
    historic, large = ([Derivation.read(v) for v in collection[k]] for k in ("historic", "large"))
    if large[: len(historic)] != historic:
        raise ValueError("different source library")
    records = sources(a.pool, n, "log.json", ("admitted.json.gz", "archived"))
    qs = sources(a.tape, n, "rollout.json", ("public.json.gz", "digest"))
    questions = [Clause.read(x) for x in qs]
    candidates = [Derivation.read(t["proof"]) for t in records]
    if {x.q.tag() for x in candidates} & {q.tag() for q in questions}:
        raise ValueError("copied training answer")
    size = len(candidates) // 2
    if not size or 2 * size != len(candidates):
        raise ValueError("bad split")
    first = candidates[:size]
    hold = candidates[size:]
    packet = Packet(base, g)
    initial, past = probes(sp, net, historic, first, questions, cfg, packet)
    ranking = rank(sp, net, table, historic, first, hold, initial, cfg)
    write(out / "scores.json.gz", ranking)
    locked = checksum(out / "scores.json.gz")
    alternate, next_stage = probes(sp, net, historic, hold, questions, cfg, packet)
    if checksum(out / "scores.json.gz") != locked:
        raise ValueError("scores changed")
    receipt = checked(packet, out, "train", True)
    double(packet, receipt)
    write(out / "history.json.gz", dict(A=initial, B=alternate, first=past, second=next_stage))
    amount = min(cfg["quota"], size, len(large) - len(historic))
    values = ranking["orders"].copy()
    values["credit"] = sorted(
        values["random"], key=lambda i: (-alternate[i]["lost"], -alternate[i]["cites"])
    )
    books = dict(historic=historic, retained=large[: len(historic) + amount])
    report = {}
    selected = {}
    for method, order in values.items():
        chosen = order[:amount]
        # Freeze within-library order so identical selections imply identical searches.
        selected[method] = sorted(chosen)
        books[method] = historic + [hold[i] for i in selected[method]]
        report[method] = dict(
            withdrawals=sum(alternate[i]["lost"] for i in chosen),
            citations=sum(alternate[i]["cites"] for i in chosen),
        )
    if set(books) != set(METHODS):
        raise ValueError("bad libraries")
    approved = Packet(base, g)
    for method, items in books.items():
        for x in items:
            approved.append(x)
    verified = checked(approved, out, "catalog", True)
    double(approved, verified)
    trials = 2 * len(past) * len(questions) + sum(v["cites"] for v in initial + alternate)
    detail = dict(
        candidates=size,
        capacity=amount,
        probes=trials,
        A=sum(v["lost"] > 0 for v in initial),
        B=sum(v["lost"] > 0 for v in alternate),
        cited=sum(v["cites"] > 0 for v in alternate),
        score=report,
    )
    write(
        out / "selection.json",
        dict(
            details=detail,
            chosen=selected,
            plan=key(plan),
            train=receipt,
            check=verified,
            scores=locked,
            probes=checksum(out / "history.json.gz"),
        ),
    )
    public = dict(statements=sorted({x.q.tag() for v in books.values() for x in v}))
    bundle = {k: [x.public() for x in v] for k, v in books.items()}
    for t in tasks:
        stop(a.out)
        f = out / str(t["seed"])
        write(f / "public.json.gz", public)
        write(f / "libraries.json.gz", bundle)
        record(
            f,
            t,
            ["libraries.json.gz", "public.json.gz"],
            shared=True,
            check=verified,
            selection=checksum(out / "selection.json"),
            counts={k: dict(accepted=len(v)) for k, v in books.items()},
        )
    return n, size, amount, detail["A"], detail["B"], trials


def run(a):
    cfg = read(a.config)
    names = cfg["systems"]
    digests = [checksum(f / "complete.json") for f in (a.pool, a.previous, a.tape)]
    if read(a.pool / "plan.json")["settings"] != cfg:
        raise ValueError("different plan")
    params = {
        n: dict(
            inputs=input_info(a.root, a.models, n),
            pilot=False,
            methods={k: dict(policy=k) for k in METHODS},
            admission="reach",
            digest=digests,
            config=cfg,
        )
        for n in names
    }
    tasks = [
        dict(plan=params[n], name=n, seed=s, job={})
        for s in range(cfg["start"], cfg["start"] + cfg["count"])
        for n in names
    ]
    manifest(a.out, dict(stage="growth", jobs=tasks))
    jobs = []
    for n in names:
        part = [t for t in tasks if t["name"] == n]
        if (a.out / n / "selection.json").exists():
            if not a.resume:
                raise ValueError("existing library")
            if all((a.out / n / str(t["seed"]) / "receipt.json").exists() for t in part):
                continue
        jobs.append((a, n, part))
    paths = [
        a.out,
        a.config,
        a.pool,
        a.models,
        a.tape,
        EXE,
        a.previous,
        *(basis(a.root, n) for n in names),
        *(a.features / n / "summary.json" for n in names),
    ]
    parallel(one, jobs, a.workers, paths)
    receipts = {}
    for t in tasks:
        n = t["name"]
        s = str(t["seed"])
        folder = a.out / n / s
        if validate_output(folder, t)["selection"] != checksum(a.out / n / "selection.json"):
            raise ValueError("different records")
        receipts.setdefault(n, {})[s] = checksum(folder / "receipt.json")
    write(
        a.out / "complete.json",
        dict(stage="growth", plan=checksum(a.out / "plan.json"), receipts=receipts),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "models", "features", "pool", "previous", "tape", "config", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
