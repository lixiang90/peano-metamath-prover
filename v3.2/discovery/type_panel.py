"""Independent cast-removal challenges derived from verified old-library graphs.

All occurrences must accept the new type. Forget the parent proof. Call the
new statement a conjecture until it has been proved without extra assumptions.
"""

import argparse
from collections import Counter
from pathlib import Path
from .core import Arena, Claim, Game
from .records import guard, checksum, write, dump
from .pack import validated
from .novelty import index
from .partition import stratify
from .strengthen import objects
from .produce import one


def make(a):
    guard(a.base, a.extra, a.source, a.out, a.exclude)
    a.out.mkdir(parents=True, exist_ok=False)
    lib = Arena(a.base, a.extra)
    seen = set(lib.direct_keys) | index(a.exclude)["whole"]
    seen.update(r["id"] for r in validated(a.source))
    candidates = []
    counts = Counter()
    for row in validated(a.source):
        if not row["eligible"] or row["q"][1]:
            continue
        old = Claim.read(row["q"])
        changes = {t: slot for op, slot, t in objects(lib, old) if op == "widen"}
        counts["original"] += 1
        if not changes:
            continue
        counts["can_widen"] += 1
        q = Claim(old.goal, (), tuple((v, changes.get(v, t)) for v, t in old.types), old.distinct)
        k = q.identity()
        if k in seen:
            counts["overlap"] += 1
            continue
        seen.add(k)
        if one(Game(lib, q)):
            counts["direct"] += 1
            continue
        candidates.append(
            dict(
                id=k,
                q=q.public(),
                seed=row["seed"],
                changed=len(changes),
                old=row["id"],
                status="closed",
                name=row["name"],
            )
        )
    rows = stratify(candidates, a.seed, min(len(candidates), a.count))
    file = a.out / "questions.jsonl.gz"
    dump(file, ({"id": r["id"], "q": r["q"]} for r in rows))
    write(
        a.out / "audit.json",
        {r["id"]: {k: v for k, v in r.items() if k not in ("q", "id")} for r in rows},
    )
    report = dict(
        n=len(rows),
        counts=counts,
        pool=len(candidates),
        queries=checksum(file),
        library=lib.base,
        source=checksum(a.source / "summary.json"),
        changed=Counter(r["changed"] for r in rows),
        seed=a.seed,
    )
    write(a.out / "summary.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("base", "extra", "source", "exclude", "out"):
        p.add_argument(n, type=Path)
    p.add_argument("--count", type=int, default=512)
    p.add_argument("--seed", type=int, default=3318065)
    make(p.parse_args())
