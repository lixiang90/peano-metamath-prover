"""Select an irredundant sequence of machine judgments under a finite prover."""

import argparse
from collections import Counter, defaultdict
from copy import copy
from pathlib import Path
from random import Random

from metamath_generator.token_mm import TokenDatabase

from .core import Arena, Claim, Game, check_target, head
from .finite import Agenda, Solver
from .frame import flatten
from .interfaces import Tools
from .official import confirmed
from .produce import one
from .prune import parse
from .records import guard, check_time, checksum, load, read, write


def visible(full, labels):
    local = copy(full)
    local.labels = tuple(sorted(labels))
    local.prefix = defaultdict(list)
    for n in local.labels:
        t = head(local.compile(n, 0).conclusion)
        local.prefix[None if isinstance(t, int) else t].append(n)
    for field in ("rules", "rules_as_claims", "arities", "order", "ref"):
        source = getattr(full, field)
        setattr(local, field, {n: source[n] for n in local.labels})
    local.lemmas = tuple(n for n in full.lemmas if n in labels)
    local.direct_keys = {c.identity() for c in local.rules_as_claims.values()}
    return local


def lottery(labels, count, seed):
    """Fixed-seed sampling without replacement, independent of ledger order."""
    if count < 0:
        raise ValueError("negative quota")
    pool = sorted(labels)
    return Random(seed).sample(pool, min(count, len(pool)))


def screen(a):
    guard(a.base, a.previous, a.folder, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    fullfile = a.folder / "found.mm"
    prefix = confirmed(a.previous)
    full = confirmed(fullfile)
    meta = read(a.folder / "summary.json")
    ledger = a.folder / "selected.jsonl.gz"
    if (
        meta["certificate"]["sha256"] != full["sha256"]
        or meta["library"] != prefix["sha256"]
        or meta["selected"] != checksum(ledger)
    ):
        raise ValueError("input provenance mismatch")
    blocks, deps = parse(a.previous.read_bytes(), fullfile.read_bytes())
    if any(deps.values()):
        raise ValueError("dependent proposals")
    lib = Arena(a.base, fullfile)
    labels = set(lib.labels) - set(blocks)
    base = Arena(a.base, a.previous)
    if labels != set(base.labels):
        raise ValueError("unexpected candidate vocabulary")
    rows = {t["label"]: t for t in load(ledger)}

    def order(n):
        t = rows[n]
        q = Claim.read(t["q"])
        return (q.words(), -len(q.types), len(t["steps"]), n)

    draw = getattr(a, "lottery", None)
    if draw is not None:
        if any(t["mode"] != "structural" or t["short"] for t in rows.values()):
            raise ValueError("the random control expects only structural discoveries")
        sampled = lottery(rows, a.limit, draw)
    maps = Tools(base).maps
    agenda = Agenda(Tools(base, maps=maps))
    kept = []
    reasons = {}
    stats = Counter()
    for label in sorted(rows, key=order):
        check_time()
        row = rows[label]
        q = Claim.read(row["q"])
        check_target(lib.raw.assertions[label], q)
        if q.facts or not Game(base, q).complete(row["steps"]):
            raise ValueError("not a closed proof over the previous snapshot")
        current = agenda.tools.lib
        game = Game(current, q)
        path = one(game)
        if draw is not None:
            if path:
                raise ValueError("direct match in the structural trial")
            reason = "kept" if label in sampled else "random_skip"
            if reason == "kept":
                kept.append(label)
        elif row["short"]:
            reason = "previous_chart"
            path = row["short"]
        elif path:
            reason = "subsumed"
        elif len(kept) >= a.limit:
            reason = "capacity"
        else:
            trial = Solver(agenda, q, a.cap, a.rounds).solve(q.goal)
            path = flatten(trial) if trial else None
            if path and game.complete(path):
                reason = "current_chart"
            else:
                reason = "kept"
                path = None
                kept.append(label)
                labels.add(label)
                agenda = Agenda(Tools(visible(lib, labels), maps=maps))
        if path and (not game.complete(path) or set(path) - set(current.labels)):
            raise ValueError("non-public dependency")
        reasons[label] = dict(decision=reason, steps=path, q=q.public(), cost=len(row["steps"]))
        stats[reason] += 1
    file = a.out / "snapshot.mm"
    file.write_bytes(a.previous.read_bytes() + b"".join(blocks[n] for n in kept))
    db = TokenDatabase.from_file(file)
    if db.verified_proofs != prefix["proofs"] + len(kept):
        raise ValueError("missing proof after selection")
    write(
        a.out / "summary.json",
        dict(
            **({"lottery": draw} if draw is not None else {}),
            stats=stats,
            parent=prefix["sha256"],
            source=full["sha256"],
            cap=a.cap,
            rounds=a.rounds,
            limit=a.limit,
            kept=kept,
            reasons=reasons,
            sha=checksum(file),
            bytes=file.stat().st_size,
        ),
    )
    print(stats, flush=True)
    for n in kept[:10]:
        print(n[:13], Claim.read(rows[n]["q"]).describe(), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "previous", "folder", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--limit", type=int, default=24)
    p.add_argument("--cap", type=int, default=24)
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--lottery", type=int)
    screen(p.parse_args())
