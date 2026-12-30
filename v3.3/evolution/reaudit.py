"""Independently reconstruct each learned hierarchy and all of its training certificates."""

from collections import Counter

from .experiment import validate_output
from .league import Contest, utility
from .ledger import checksum, key, read, seed_of, stop
from .proof import Derivation, Packet
from .reconstruct import double
from .recurrent import extract, induced, mutations
from .search import Budget
from .terms import Clause


def recompute(packet, prior, questions, row):
    packet.reset()
    for rule in prior:
        packet.append(Derivation.read(rule["proof"]), True)
    answers = row["answers"]
    for query, ((path, e, t, reason), mask) in zip(questions, answers, strict=True):
        if mask is not None or e > 9 or t > 176 or bool(path) != (reason in ("solved", "assumption")):
            raise ValueError("wrong search record")
        if path:
            packet.append(Derivation(query, tuple(path)))
    if tuple(row["score"]) != utility(answers, Budget(9, 176, 9)):
        raise ValueError("wrong score")
    return len(answers)


def audit(a, n, g, base, jobs, target):
    if not (a.recursive and a.tape and a.extra and a.fragments):
        raise ValueError("provide recurrence data")
    folder = a.recursive / n
    record = read(folder / "summary.json")
    cfg = read(a.tape / "plan.json")
    spec = Contest(**cfg["config"])
    origin = read(a.recursive / "plan.json")
    if (
        origin["tape"] != checksum(a.tape / "complete.json")
        or cfg["pool"] != checksum(a.fragments / "complete.json")
        or cfg["training"] != read(a.fit / n / "summary.json")["source"]
    ):
        raise ValueError("changed input")
    models = extract(a.recursive, n)
    qs = [Clause.read(x) for x in read(a.tape / n / "public.json.gz")]
    source = read(a.fragments / n / "pool.json.gz")
    initial = record["start"]
    if any(
        row["proof"] != source[i]["proof"] for row, i in zip(initial, record["initial"], strict=True)
    ):
        raise ValueError("bad original set")
    tags = set()
    shapes = set()
    for root in (a.fit, a.extra, a.fragments):
        seen = read(root / n / "public.json.gz")
        tags.update(seen["statements"])
        shapes.update(seen["shapes"])
    archive = {Clause.read(x["proof"][0]).tag() for x in initial}
    packet = Packet(base, g)
    stats = Counter()
    for mode in ("flat", "recursive"):
        history = read(folder / (mode + ".json.gz"))
        prior = tags.copy()
        memory = initial
        for j, row in enumerate(history["stages"]):
            stop(a.out)
            stream = qs[j * spec.questions : (j + 1) * spec.questions]
            k = 3 * len(stream) // 4
            first, second = stream[:k], stream[k:]
            stats["training_searches"] += recompute(packet, memory, first, row["tree"])
            slate, usage, metrics = induced(
                g, memory, first, row["tree"]["answers"], mode, prior, shapes
            )
            if key(slate) != key(row["proposals"]):
                raise ValueError("changed causal order or proposal")
            stats["new_proposals"] += len(slate)
            packet.reset()
            for candidate in slate:
                item = Derivation.read(candidate["proof"])
                if item.q.tag() in prior:
                    raise ValueError("familiar claim")
                packet.append(item)
                prior.add(item.q.tag())
                archive.add(item.q.tag())
            groups = mutations(
                g, memory, slate, usage, seed_of(spec.seed, n, j, "offspring"), spec.challengers
            )
            all_items = [*memory, *slate]
            for ids, trial in zip(groups, row["compared"], strict=True):
                if ids != trial["ids"]:
                    raise ValueError("wrong sample")
                selected = [all_items[k] for k in ids]
                stats["training_searches"] += recompute(packet, selected, second, trial)
            memory = history["snapshots"][str(j + 1)]
    stats["training_verified"] = double(packet, record["check"])
    stats["public_pool"] = len(archive)
    if archive != set(read(folder / "public.json.gz")["statements"]) or target & archive:
        raise ValueError("incorrect exposures")
    legal = {}
    recorded = set(Clause.read(row[0]) for members in models.values() for row in members)
    for job in jobs:
        s = str(job["seed"])
        work = a.growth / n / s
        receipt = validate_output(work, job)
        if (
            receipt["selection"] != checksum(folder / "summary.json")
            or job["plan"]["source"] != checksum(a.recursive / "complete.json")
            or models != read(work / "libraries.json.gz")
            or set(read(work / "public.json.gz")["statements"]) != archive
        ):
            raise ValueError("different learned library")
        legal[s] = recorded
        stats["worlds"] += 1
    return stats, legal
