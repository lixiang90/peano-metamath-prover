"""Reconstruct admission and rerun the complete new-rule training tournament."""

from collections import Counter

from .archive_patterns import skeleton
from .crossed import subset
from .experiment import network, validate_output
from .ledger import checksum, key, read
from .proof import Derivation, Packet
from .reach import probes, rank, sources
from .reconstruct import double
from .recurrent import admissible
from .terms import Clause


def audit(a, n, g, base, jobs, target):
    public = a.growth / n
    plan = jobs[0]["plan"]
    cfg = plan["config"]
    note = read(public / "selection.json")
    if (
        plan["digest"] != [checksum(p / "complete.json") for p in (a.extra, a.recursive, a.tape)]
        or key(plan) != note["plan"]
        or note["scores"] != checksum(public / "scores.json.gz")
        or note["probes"] != checksum(public / "history.json.gz")
    ):
        raise ValueError("altered choices")
    trials = sources(a.extra, n, "log.json", ("admitted.json.gz", "archived"))
    qs = sources(a.tape, n, "rollout.json", ("public.json.gz", "digest"))
    catalog = read(next(subset(a.recursive, n, "growth"))[1] / "libraries.json.gz")
    historic, large = ([Derivation.read(v) for v in catalog[k]] for k in ("historic", "large"))
    candidates = [Derivation.read(t["proof"]) for t in trials]
    size = len(candidates) // 2
    tags = {x.q.tag() for x in candidates}
    if target & tags or tags != {*read(a.extra / n / "public.json.gz")["statements"]}:
        raise ValueError("target leak")
    if (
        not all(admissible(x.q) for x in candidates)
        or len(tags) != len(candidates)
        or len(set(skeleton(x.path) for x in candidates)) != len(candidates)
    ):
        raise ValueError("inadmissible program")
    pk = Packet(base, g)
    for item in candidates:
        pk.append(item)
    summary = Counter(proposals_verified=double(pk, read(a.extra / n / "log.json")["check"]))
    queries = [Clause.read(q) for q in qs]
    first, hold = candidates[:size], candidates[size:]
    sp, net, rates, _ = network(a.root, a.models, n, False)
    tests = Packet(base, g)
    initial, past = probes(sp, net, historic, first, queries, cfg, tests)
    ranking = rank(sp, net, rates, historic, first, hold, initial, cfg)
    if key(ranking) != key(read(public / "scores.json.gz")):
        raise ValueError("changed predictions")
    alternate, next_stage = probes(sp, net, historic, hold, queries, cfg, tests)
    if key(read(public / "history.json.gz")) != key(
        dict(A=initial, B=alternate, first=past, second=next_stage)
    ):
        raise ValueError("changed utility trials")
    summary["training_verified"] = double(tests, note["train"])
    amount = min(cfg["quota"], size, len(large) - len(historic))
    library = dict(historic=historic, retained=large[: len(historic) + amount])
    seq = ranking["orders"]
    seq["credit"] = sorted(seq["random"], key=lambda i: (-alternate[i]["lost"], -alternate[i]["cites"]))
    for k, order in seq.items():
        ids = sorted(order[:amount])
        if ids != note["chosen"][k]:
            raise ValueError("different decision")
        library[k] = historic + [hold[i] for i in ids]
    packet = Packet(base, g)
    for prior in library.values():
        for x in prior:
            packet.append(x)
    summary["selected_verified"] = double(packet, note["check"])
    digest = key({k: [x.public() for x in v] for k, v in library.items()})
    legal = {}
    available = {x.q for v in library.values() for x in v}
    if {q.tag() for q in available} & target:
        raise ValueError("copied statement")
    for j in jobs:
        seed = str(j["seed"])
        f = public / seed
        if (
            validate_output(f, j)["selection"] != checksum(public / "selection.json")
            or key(read(f / "libraries.json.gz")) != digest
            or j["plan"] != plan
        ):
            raise ValueError("wrong library")
        legal[seed] = available
    summary.update(worlds=len(jobs), public_pool=len(available))
    return summary, legal
