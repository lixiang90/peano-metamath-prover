"""Protect earlier high-support knowledge; fill unused capacity with new rules.

No theorem or formula names are used. The active condition is a necessary
condition on a rule interface under the previously fixed smaller-goal gate.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

import numpy as np

from .decks import compact_order
from .experiment import input_info, network, record, validate_output
from .features import context
from .fragments import load
from .harness import float_array
from .ledger import EXE, checksum, key, read, stop, write
from .proof import Derivation, Packet
from .reconstruct import double
from .recurrent import admissible
from .study import basis, manifest, parallel
from .validation import checked


def candidates(rows, folder):
    initial = read(folder / "summary.json")
    start = [Derivation.read(x["proof"]) for x in initial["start"]]
    core = [x for x in start if admissible(x.q)]
    pool = {x.q.tag() for x in start}
    older = [Derivation.read(r["proof"]) for r in rows]
    older = [v for v in older if v.q.tag() not in pool and admissible(v.q)]
    all_old = {q.q.tag() for q in start + older}
    newer = {}
    for method, sha in initial["files"].items():
        f = folder / (method + ".json.gz")
        if sha != checksum(f):
            raise ValueError("changed generation")
        for r in read(f)["stages"]:
            for entry in r["proposals"]:
                item = Derivation.read(entry["proof"])
                tag = item.q.tag()
                if tag in all_old or not admissible(item.q):
                    raise ValueError("ineligible new item")
                freq = entry["source"]["frequency"]
                # Two branches may rediscover the same claim on common goals.
                # Retain the most frequently observed single origin.
                if tag not in newer or newer[tag][0] < freq:
                    newer[tag] = (freq, item)
    return start, core, older, list(newer.values())


def arrange(sp, model, rates, start, core, older, newer, minimum=32, more=96):
    batch = [r for count, r in newer]
    tags = np.array([r.q.tag() for r in batch])
    table = rates.lookup(tags)
    if (table[:, 6:] != 0).any():
        raise ValueError("prior labels leaked into the novel set")
    obs = [sp.derived(x, []) for x in batch]
    history = [sp.derived(x, []) for x in core]
    ctx = context(obs, history)
    scores = model.items(float_array([q.vector for q in obs]), float_array(ctx), table)[0][:, 1]
    if not np.isfinite(scores).all():
        raise ValueError("bad prediction")
    tie = compact_order(batch)
    popularity = sorted(tie, key=lambda i: -newer[i][0])
    merit = sorted(tie, key=lambda i: -scores[i])
    space = min(minimum - len(core), len(batch), len(older))
    reserve = min(more, len(batch), len(older) - space)
    if space < 1 or reserve < 1:
        raise ValueError("no comparable capacity")

    def ordered(items):
        return [items[i] for i in compact_order(items)]

    def first(order, k):
        return ordered([batch[i] for i in order[:k]])

    matched = core + ordered(older[:space])
    archives = dict(
        start=start,
        core=core,
        historic=matched,
        renew=core + first(popularity, space),
        learned=core + first(merit, space),
        large=matched + ordered(older[space : space + reserve]),
        library=matched + first(popularity, reserve),
        forecast=matched + first(merit, reserve),
    )
    details = dict(
        core=len(core),
        space=space,
        reserve=reserve,
        candidates=len(batch),
        room=len(older),
        small_overlap=len(set(popularity[:space]) & set(merit[:space])),
        large_overlap=len(set(popularity[:reserve]) & set(merit[:reserve])),
    )
    for records in archives.values():
        if len({q.q.tag() for q in records}) != len(records):
            raise ValueError("duplicate claim")
    return archives, details


def assemble(args):
    a, n, tasks = args
    spec = tasks[0]["plan"]
    directory = a.out / n
    if (
        spec["inputs"] != input_info(a.root, a.models, n)
        or spec["previous"] != checksum(a.cycles / "complete.json")
        or spec["original"] != checksum(a.fragments / "complete.json")
    ):
        raise ValueError("different learners")
    sp, model, rates, meta = network(a.root, a.models, n, False)
    if read(a.cycles / "plan.json")["conditions"][n]["inputs"] != spec["inputs"]:
        raise ValueError("different model")
    if checksum(a.cycles / n / "summary.json") != read(a.cycles / "complete.json")["systems"][n]:
        raise ValueError("corrupt record")
    pools = candidates(load(a.fragments, n), a.cycles / n)
    entries, details = arrange(sp, model, rates, *pools)
    packet = Packet(basis(a.root, n), sp.g)
    stats = {}
    books = {}
    public = set()
    for label, library in entries.items():
        for item in library:
            packet.append(item)
            public.add(item.q.tag())
        books[label] = [r.public() for r in library]
        stats[label] = dict(accepted=len(library), words=sum(x.q.words() for x in library))
    check = checked(packet, directory, "shelf", True)
    double(packet, check)
    write(directory / "selection.json", dict(plan=key(spec), details=details, check=check))
    for t in tasks:
        stop(a.out)
        folder = directory / str(t["seed"])
        write(folder / "libraries.json.gz", books)
        write(folder / "public.json.gz", dict(statements=sorted(public)))
        record(
            folder,
            t,
            ["libraries.json.gz", "public.json.gz"],
            check=check,
            counts=stats,
            shared=True,
            selection=checksum(directory / "selection.json"),
        )
    return n, details


def run(a):
    config = read(a.config)
    names = config["systems"]
    rules = ["start", "core", "historic", "renew", "learned", "large", "library", "forecast"]
    params = {
        n: dict(
            inputs=input_info(a.root, a.models, n),
            pilot=False,
            methods={k: dict(policy=k) for k in rules},
            admission="retained",
            previous=checksum(a.cycles / "complete.json"),
            original=checksum(a.fragments / "complete.json"),
        )
        for n in names
    }
    tasks = [
        dict(plan=params[n], name=n, seed=s, job={})
        for s in range(config["start"], config["start"] + config["count"])
        for n in names
    ]
    manifest(a.out, dict(stage="growth", jobs=tasks))
    pending = []
    for n in names:
        batch = [t for t in tasks if t["name"] == n]
        if (a.out / n / "selection.json").is_file():
            if not a.resume:
                raise ValueError("existing result")
            if all((a.out / n / str(j["seed"]) / "receipt.json").is_file() for j in batch):
                continue
        pending.append((a, n, batch))
    parallel(
        assemble,
        pending,
        a.workers,
        [a.out, a.models, a.fragments, a.cycles, EXE, *(basis(a.root, n) for n in names)],
    )
    receipts = {}
    for t in tasks:
        n = t["name"]
        s = str(t["seed"])
        f = a.out / n / s
        report = validate_output(f, t)
        if report["selection"] != checksum(a.out / n / "selection.json"):
            raise ValueError("inconsistent choice")
        receipts.setdefault(n, {})[s] = checksum(f / "receipt.json")
    write(
        a.out / "complete.json",
        dict(stage="growth", plan=checksum(a.out / "plan.json"), receipts=receipts),
    )


def audit(a, n, g, base, jobs, target):
    if not all((a.models, a.recursive, a.fragments)):
        raise ValueError("missing algorithm inputs")
    expected = read(a.growth / n / "selection.json")
    if input_info(a.root, a.models, n) != jobs[0]["plan"]["inputs"]:
        raise ValueError("changed core")
    sp, net, rates, _ = network(a.root, a.models, n, False)
    books, stats = arrange(sp, net, rates, *candidates(load(a.fragments, n), a.recursive / n))
    if stats != expected["details"]:
        raise ValueError("wrong library size")
    packet = Packet(base, g)
    claimed = set()
    for entries in books.values():
        for x in entries:
            packet.append(x)
            claimed.add(x.q)
    if {q.tag() for q in claimed} & target:
        raise ValueError("answer leaked")
    summary = Counter(selected_verified=double(packet, expected["check"]), public_pool=len(claimed))
    canonical = key({name: [x.public() for x in items] for name, items in books.items()})
    adopted = {}
    for t in jobs:
        s = str(t["seed"])
        f = a.growth / n / s
        if key(read(f / "libraries.json.gz")) != canonical:
            raise ValueError("modified library")
        if validate_output(f, t)["check"] != expected["check"]:
            raise ValueError("invalid certificate")
        summary["worlds"] += 1
        adopted[s] = claimed
    return summary, adopted


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("root", "models", "fragments", "cycles", "config", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
