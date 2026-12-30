"""Paired interventions: the identical prover with one added machine lemma."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from random import Random
from time import perf_counter

from .core import Arena, Claim, Game, export, label_for
from .evaluate import panel
from .mine import candidates
from .records import check_time, checksum, dump, guard, load, read, write
from .official import confirmed
from .search import run


class Subset:
    def __init__(self, lib, keep):
        self.lib = lib
        self.rules = lib.rules
        self.compile = lib.compile
        self.types = lib.types
        self.outputs = lib.outputs
        self.arities = lib.arities
        self.ref = lib.ref
        disabled = set(lib.lemmas) - set(keep)
        self.labels = tuple(n for n in lib.labels if n not in disabled)
        self.prefix = {k: tuple(n for n in v if n not in disabled) for k, v in lib.prefix.items()}

    def eligible(self, obj):
        return (
            self.labels
            if isinstance(obj, int)
            else (*self.prefix.get(obj, ()), *self.prefix.get(None, ()))
        )


def setup(base, previous, source):
    global BANK, LABELS
    guard(base, source, *([previous] if previous else []))
    lib = Arena(base, source)
    prior = Arena(base, previous)
    if not lib.text.startswith(prior.text):
        raise ValueError("library chain broken")
    LABELS = [name for name in lib.lemmas if name not in prior.lemmas]
    BANK = [Subset(lib, prior.lemmas)]
    for lab in LABELS:
        BANK.append(Subset(lib, (*prior.lemmas, lab)))


def trial(task):
    k, q, limit, work = task
    outcomes = []
    for lib in BANK:
        r = run(Game(lib, q), limit=limit, work=work)
        outcomes.append((r.expanded, r.work, r.path))
    return k, outcomes


def measure(a):
    start = perf_counter()
    source = a.library / "candidates.mm"
    guard(a.library, a.base, a.out, a.queries, *([a.previous] if a.previous else []))
    a.out.mkdir(parents=True, exist_ok=False)
    pool = candidates(a.library)
    lib = Arena(a.base, source)
    rows = panel(a.queries)[a.offset : a.offset + a.count]
    if len(rows) != a.count:
        raise ValueError("insufficient probes")
    jobs = [(k, q, a.limit, a.work) for k, q in rows]
    truths = dict(rows)
    answers = []
    unique = {}
    with ProcessPoolExecutor(
        a.workers, initializer=setup, initargs=(a.base, a.previous, source)
    ) as workers:
        for k, outcomes in workers.map(trial, jobs, chunksize=1):
            if len(answers) % 64 == 0:
                check_time(a.out)
                print("causal probes", len(answers), round(perf_counter() - start, 1), flush=True)
            q = truths[k]
            if len(outcomes) != len(pool) + 1:
                raise ValueError("lost comparison")
            data = []
            for i, (n, w, p) in enumerate(outcomes):
                if n > a.limit or w > a.work:
                    raise ValueError("overspent")
                name = label_for(q, p) if p else None
                if p:
                    unique[name] = (name, q, p)
                used = {x for x in p if x in lib.lemmas}
                if a.previous is None and used - (set() if i == 0 else {pool[i - 1]["label"]}):
                    raise ValueError("wrong added lemma")
                data.append((n, w, name, sum(not x.startswith("@") for x in p)))
            answers.append(dict(id=k, results=data))
    cert = export(lib, a.out / "solutions.mm", unique.values())
    results = a.out / "trial.jsonl.gz"
    dump(results, answers)
    meta = dict(
        certificate=cert,
        solutions=len(unique),
        seconds=round(perf_counter() - start, 2),
        inputs=checksum(a.queries),
        labels=[x["label"] for x in pool],
        offset=a.offset,
        n=len(rows),
        limit=a.limit,
        work=a.work,
        sha=checksum(results),
    )
    write(a.out / "summary.json", meta)
    print(len(unique), "proofs", meta["seconds"], flush=True)


def select(a):
    pool = candidates(a.library)
    earlier = Arena(a.base, a.previous)
    info = read(a.out / "summary.json")
    file = a.out / "trial.jsonl.gz"
    if (
        info["sha"] != checksum(file)
        or info["certificate"]["sha256"] != confirmed(a.out / "solutions.mm")["sha256"]
        or info["labels"] != [x["label"] for x in pool]
    ):
        raise ValueError("probe identity changed")
    targets = read(a.queries.parent / "audit.json")
    rows = list(load(file))
    summary = []
    avoid = {r["id"] for r in rows}
    for i, r in enumerate(pool, 1):
        stats = Counter()
        gain = set()
        for z in rows:
            ref, now = z["results"][0], z["results"][i]
            aok = bool(ref[2])
            bok = bool(now[2])
            stats["before"] += aok
            stats["after"] += bok
            stats["base_work"] += ref[1]
            stats["total_work"] += now[1]
            if bok and not aok:
                if now[3] <= 1:
                    stats["direct"] += 1
                    continue
                stats["added"] += 1
                gain.add(targets[z["id"]]["seed"])
            elif aok and not bok:
                stats["lost"] += 1
            if aok and bok:
                stats["saved"] += ref[0] - now[0]
            stats["capped_delta"] += (ref[0] if aok else info["limit"]) - (
                now[0] if bok else info["limit"]
            )
        stats["net"] = stats["added"] - stats["lost"]
        stats["graphs"] = len(gain)
        summary.append(dict(rank=i, label=r["label"], freq=len(r["sources"]), **stats))
    useful = sorted(
        (x for x in summary if x["net"] > 0 and x["graphs"] >= 2 and x["label"][6:] not in avoid),
        key=lambda x: (-x["net"], -x["capped_delta"], x["total_work"], x["label"]),
    )[: a.limit_lemmas]
    n = len(useful)
    print("net positive", sum(x["net"] > 0 for x in summary), "promotable", n, flush=True)
    ranked = [x["rank"] - 1 for x in useful]
    selected = dict(
        promote=ranked, frequency=list(range(n)), random=Random(a.seed).sample(range(len(pool)), n)
    )
    manifests = {}
    for k, which in selected.items():
        cert = export(
            earlier,
            a.out / (k + ".mm"),
            ((pool[i]["label"], Claim.read(pool[i]["q"]), pool[i]["steps"]) for i in which),
        )
        manifests[k] = dict(indices=which, certificate=cert)
    write(a.out / "ranking.json", dict(rows=summary, selected=manifests))
    for x in useful[:6]:
        r = pool[x["rank"] - 1]
        print(x["rank"], x["net"], x["graphs"], Claim.read(r["q"]).describe()[:140], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("op", choices=["measure", "select"])
    p.add_argument("base", type=Path)
    p.add_argument("library", type=Path)
    p.add_argument("queries", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--previous", type=Path)
    p.add_argument("--limit", type=int, default=16)
    p.add_argument("--work", type=int, default=16000)
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--count", type=int, default=512)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--limit-lemmas", type=int, default=12)
    p.add_argument("--seed", type=int, default=328651)
    a = p.parse_args()
    (measure if a.op == "measure" else select)(a)
