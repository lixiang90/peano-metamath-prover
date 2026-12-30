"""Compare ways of selecting a fixed library from training-only proof fragments.

As in the rollout protocol, the choice is committed before generating any
target. A single fixed library per system here is amortized across seeds.
"""

from argparse import ArgumentParser
from pathlib import Path
from random import Random
from time import process_time

import numpy as np

from .decks import compact_order
from .experiment import input_info, network, record, validate_output
from .features import context
from .fragments import load
from .harness import float_array
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .match import Table
from .proof import Derivation, Packet
from .reconstruct import double
from .study import basis, manifest, parallel
from .synthesis import action_count
from .validation import checked


def cover(records, items, order, count):
    """Greedy marginal coverage of different training failures, using a bitset."""
    masks = [sum(1 << i for i in row["cases"]) for row in records]
    if not all(x.bit_count() == r["fail"] for x, r in zip(masks, records, strict=True)):
        raise ValueError("bad occurrence data")
    seq = []
    known = 0
    support = [row["count"] for row in records]
    queue = list(order)
    for _ in range(min(count, len(order))):
        idx = max(queue, key=lambda i: ((masks[i] & ~known).bit_count(), support[i]))
        seq.append(idx)
        known |= masks[idx]
        queue.remove(idx)
    return seq + queue


def prioritize(g, net, rates, records, items, mode, count):
    short = compact_order(items)
    order = short
    if mode == "unseen":
        order = [i for i in short if records[i]["newshape"]]
    support = [r["count"] for r in records]
    if mode == "uniform":
        Random(seed_of("cut", g.g.info["sha"])).shuffle(order)
        return order
    if mode == "short":
        return order
    if mode == "coverage":
        return cover(records, items, order, count * 2)
    if mode in ("use", "unseen"):
        scores = support
    elif mode == "compress":
        scores = [c * (action_count(x.path) - 1) for c, x in zip(support, items, strict=True)]
    elif mode == "fail":
        scores = [r["fail"] for r in records]
    elif mode in ("mean", "history"):
        prior = rates.lookup(np.asarray([item.q.tag() for item in items]))
        if mode == "history":
            scores = prior[:, 1]
        else:
            v = [g.derived(x, []) for x in items]
            vec = float_array([x.vector for x in v])
            scores = net.items(vec, float_array(context(v, [])), prior)[0][:, 1]
    else:
        raise ValueError(mode)
    return sorted(order, key=lambda i: -scores[i])


def select(sp, net, rates, records, mode, k, committed=None):
    tic = process_time()
    items = [Derivation.read(t["proof"]) for t in records]
    order = prioritize(sp, net, rates, records, items, mode, k) if committed is None else committed
    block = Table(sp.g)
    chosen = []
    for i in order:
        q = items[i].q
        if committed is None and block.direct(q) is not None:
            continue
        block.add(q)
        chosen.append(i)
        if len(chosen) == k:
            break
    # Submission in the exact same public order for all arms.
    selected = set(chosen)
    ordered = [i for i in compact_order(items) if i in selected]
    history = [items[i] for i in ordered]
    coverage = set(t for i in ordered for t in records[i]["cases"])
    stats = dict(
        accepted=len(ordered),
        shortage=k - len(ordered),
        seen=sum(not records[i]["fresh"] for i in ordered),
        novel_shapes=sum(records[i]["newshape"] for i in ordered),
        covered=len(coverage),
        words=sum(x.q.words() for x in history),
        length=sum(action_count(x.path) for x in history),
        sum_support=sum(records[i]["count"] for i in ordered),
        closed=sum(not x.q.premises for x in history),
        selection=process_time() - tic,
    )
    return history, ordered, stats


def assemble(args):
    a, name, tasks = args
    stop(a.out)
    plan = tasks[0]["plan"]
    if plan["inputs"] != input_info(a.root, a.models, name):
        raise ValueError("model changed")
    if plan["pool"] != checksum(a.pool / name / "evidence.json"):
        raise ValueError("wrong proposals")
    sp, net, rates, meta = network(a.root, a.models, name, False)
    sources = read(a.pool / "plan.json")["systems"][name]
    if sources["base"] != plan["inputs"]["axioms"] or sources["training"] != dict(
        initial=meta["source"], rollouts=meta["cycle"]["observations"]
    ):
        raise ValueError("pool was not derived from training data")
    records = load(a.pool, name)
    base = basis(a.root, name)
    packet = Packet(base, sp.g)
    structures = {}
    choices = {}
    counts = {}
    tags = set()
    for mode in plan["methods"]:
        saved = None
        if mode.split("_")[0] in ("evolve", "resample"):
            from .league import selected_indices

            saved = selected_indices(a.contest, name, mode, a.pool, plan["inputs"], plan["size"])
            if len(saved) != len(set(saved)) or len(saved) != plan["size"]:
                raise ValueError("different quota")
        history, selected, stats = select(sp, net, rates, records, mode, plan["size"], saved)
        if stats["shortage"]:
            raise ValueError("insufficient distinct rules in " + mode)
        for x in history:
            packet.append(x)
        structures[mode] = [x.public() for x in history]
        choices[mode] = selected
        counts[mode] = stats
        tags.update(x.q.tag() for x in history)
    target = a.out / name
    check = checked(packet, target, "fixed", True)
    double(packet, check)
    write(target / "selection.json", dict(plan=key(plan), check=check, choices=choices, counts=counts))
    # The inputs are identical for each random evaluation seed. Keep the same
    # commitment interface as the separate, per-seed growing-library protocol.
    for task in tasks:
        stop(a.out)
        folder = target / str(task["seed"])
        write(folder / "public.json.gz", dict(statements=sorted(tags)))
        write(folder / "libraries.json.gz", structures)
        record(
            folder,
            task,
            ["public.json.gz", "libraries.json.gz"],
            counts=counts,
            check=check,
            selection=checksum(target / "selection.json"),
            shared=True,
        )
    return name, {k: v["covered"] for k, v in counts.items()}


def commit(a):
    config = read(a.plan)
    data = read(a.pool / "complete.json")
    if checksum(a.pool / "plan.json") != data["plan"]:
        raise ValueError("changed pool")
    tasks = []
    names = config["systems"]
    plans = {
        n: dict(
            inputs=input_info(a.root, a.models, n),
            pilot=False,
            pool=data["systems"][n],
            source=checksum(a.pool / "complete.json"),
            methods={m: dict(policy=m) for m in config["methods"]},
            size=config["size"],
            admission="fixed",
        )
        for n in names
    }
    if a.contest is not None:
        for p in plans.values():
            p["contest"] = checksum(a.contest / "complete.json")
    for s in range(config["start"], config["start"] + config["count"]):
        for name in names:
            tasks.append(dict(name=name, seed=s, plan=plans[name], job={}))
    manifest(a.out, dict(stage="growth", jobs=tasks))
    pending = []
    for name in names:
        batch = [j for j in tasks if j["name"] == name]
        if (a.out / name / "selection.json").is_file():
            if not a.resume:
                raise ValueError("existing output")
            if all((a.out / name / str(j["seed"]) / "receipt.json").is_file() for j in batch):
                continue
        pending.append((a, name, batch))
    paths = [a.out, a.pool, a.models, EXE, *(basis(a.root, n) for n in names)]
    if a.contest:
        paths.append(a.contest)
    parallel(assemble, pending, a.workers, paths)
    receipts = {}
    for task in tasks:
        n = task["name"]
        s = str(task["seed"])
        f = a.out / n / s
        if validate_output(f, task)["selection"] != checksum(a.out / n / "selection.json"):
            raise ValueError("different selection")
        receipts.setdefault(n, {})[s] = checksum(f / "receipt.json")
    write(
        a.out / "complete.json",
        dict(stage="growth", plan=checksum(a.out / "plan.json"), receipts=receipts),
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for name in ("root", "models", "pool", "out", "plan"):
        p.add_argument(name, type=Path)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--contest", type=Path)
    p.add_argument("--resume", action="store_true")
    commit(p.parse_args())
