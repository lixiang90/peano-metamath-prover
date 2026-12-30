"""Propose certified multi-action rules beyond observed statements and paths."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random

from .archive_patterns import skeleton
from .closure import Closure
from .hypotheses import additional
from .known import Inventory
from .ledger import EXE, checksum, key, read, seed_of, stop, write
from .pathquality import pilot
from .proof import Packet
from .reconstruct import double
from .recurrent import admissible
from .study import basis, grammar, manifest, parallel
from .synthesis import Frontier, Limits, action_count
from .terms import Clause, alpha_shape
from .validation import checked


def sample(g, n, cfg, bank, archive, other, a):
    limit = Limits(cfg["open"], cfg["scale"], cfg["max_actions"])
    atoms = [x.statement for x in g.blueprints]
    hist, fresh = pilot(archive, n, g, True)
    source = read(bank / n / "claims.json")
    if source["sha"] != checksum(bank / n / "claims.json.gz"):
        raise ValueError("different proven statements")
    known = Inventory(g, [Clause.read(x) for x, y in read(bank / n / "claims.json.gz")])
    public = {q.tag() for q in known.rows} | {q.tag() for q in fresh.rows}
    raw = []
    tags = set()
    observed = Counter()
    for m in cfg["modes"]:
        for j in range(cfg["blocks"]):
            stop(a.out)
            seed = seed_of(cfg["seed"], n, m, j)
            gen = Closure(g, atoms, seed, limit) if m == "closed" else Frontier(g, atoms, seed, limit, m)
            for trial in gen.run(cfg["draws"]):
                observed["generated"] += 1
                if m == "closed" and trial.q.premises:
                    continue
                if action_count(trial.path) < cfg["min_actions"] or not admissible(trial.q):
                    continue
                signature = skeleton(trial.path)
                if signature in hist:
                    continue
                if trial.q.tag() in public:
                    observed["known_tag"] += 1
                    continue
                raw.append((trial, m, j, signature))
                tags.add(trial.q.tag())
            observed["draws"] += gen.stats["draws"]
    rng = Random(seed_of(cfg["seed"], n, "permutation"))
    rng.shuffle(raw)
    observed.update(untested=len(raw), distinct=len(tags))
    used = set()
    patterns = set()
    chosen = []
    for item, m, b, pattern in raw:
        stop(a.out)
        q = item.q
        if q.tag() in used or pattern in patterns:
            continue
        used.add(q.tag())
        if other.direct(q) is not None or fresh.prior(q) is not None or known.prior(q) is not None:
            observed["specialization"] += 1
            continue
        patterns.add(pattern)
        chosen.append((item, m, b))
        if len(chosen) == 2 * cfg["per_split"]:
            break
    size = len(chosen) // 2
    observed.update(kept=2 * size, per_group=size)
    return chosen[: 2 * size], observed


def one(task):
    a, n, plan = task
    base = basis(a.root, n)
    g = grammar(base)
    if (
        checksum(a.bank / n / "claims.json") != read(a.bank / "complete.json")["systems"][n]
        or g.info["sha"] != read(a.bank / n / "claims.json")["origin"]
    ):
        raise ValueError("different sources")
    other = additional(g, a.fragments, a.cycles, n)
    collection, stats = sample(g, n, plan["settings"], a.bank, a.history, other, a)
    if not collection:
        raise ValueError("no unseen candidates")
    packet = Packet(base, g)
    folder = a.out / n
    records = []
    for item, m, j in collection:
        label = packet.append(item)
        records.append(dict(proof=item.public(), block=j, mode=m, label=label))
    stamp = checked(packet, folder, "new", True)
    double(packet, stamp)
    write(folder / "admitted.json.gz", records)
    write(
        folder / "public.json.gz",
        dict(
            statements=sorted(x.q.tag() for x, m, j in collection),
            shapes=sorted(set(alpha_shape(x.q, g.outputs) for x, m, j in collection)),
        ),
    )
    write(
        folder / "log.json",
        dict(
            design=key(plan),
            stats=stats,
            base=g.info["sha"],
            check=stamp,
            archived=checksum(folder / "admitted.json.gz"),
            tags=checksum(folder / "public.json.gz"),
        ),
    )
    return n, dict(stats)


def run(a):
    cfg = read(a.config)
    sources = [a.bank, a.history, a.fragments, a.cycles]
    plan = dict(
        settings=cfg, distinct_public=True, origins=[checksum(x / "complete.json") for x in sources]
    )
    manifest(a.out, plan)
    jobs = [(a, n, plan) for n in cfg["systems"] if not (a.out / n / "log.json").exists()]
    if not a.resume and len(jobs) != len(cfg["systems"]):
        raise ValueError("existing cohort")
    parallel(one, jobs, a.workers, [a.out, *sources, EXE, *(basis(a.root, n) for n in cfg["systems"])])
    summaries = {}
    for n in cfg["systems"]:
        f = a.out / n
        meta = read(f / "log.json")
        if (
            meta["design"] != key(plan)
            or checksum(f / "public.json.gz") != meta["tags"]
            or checksum(f / "admitted.json.gz") != meta["archived"]
        ):
            raise ValueError("inconsistent results")
        summaries[n] = checksum(f / "log.json")
    write(a.out / "complete.json", dict(plan=checksum(a.out / "plan.json"), systems=summaries))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "bank", "history", "fragments", "cycles", "config", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
