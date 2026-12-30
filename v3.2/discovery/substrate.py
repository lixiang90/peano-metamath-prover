"""Build an experimental rule snapshot, isolated from the released library.

Revisit every syntax context after proving the first maps. Add only verified
short machine facts from the training catalog. Trial tools are never axioms.
"""

import argparse
from pathlib import Path
from .contextual import contexts, embed, shallow
from .core import Arena, Claim, Game, export
from .mine import candidates
from .records import write, guard, checksum


def make(a):
    guard(a.base, a.start, a.extra, a.out, a.catalog)
    a.out.mkdir(parents=True, exist_ok=False)
    first = Arena(a.base, a.start)
    lib = Arena(a.base, a.extra)
    if not lib.text.startswith(first.text):
        raise ValueError("wrong transport stage")
    result = []
    seen = set(lib.direct_keys)
    for ctx in contexts(first):
        q = embed(ctx)
        ans, work = shallow(Game(first, q), a.nodes, a.work)
        if ans is None or q.identity() in seen:
            continue
        name = "context." + q.identity()
        result.append((name, q, ans))
        print(ctx, ans, work, flush=True)
        seen.add(q.identity())
    count = len(result)
    for r in candidates(a.catalog):
        x = Claim.read(r["q"])
        if x.facts or x.words() > a.words or x.identity() in seen:
            continue
        if not Game(lib, x).complete(r["steps"]):
            raise ValueError("invalid machine fact")
        result.append((r["label"], x, r["steps"]))
        seen.add(x.identity())
    cert = export(lib, a.out / "tools.mm", result)
    write(
        a.out / "summary.json",
        dict(
            contexts=count,
            closed=len(result) - count,
            certificate=cert,
            catalog=checksum(a.catalog / "summary.json"),
            records=[dict(name=n, q=q.public(), path=p) for n, q, p in result],
        ),
    )
    print("new contexts", count, "facts", len(result) - count, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "start", "extra", "catalog", "out"):
        p.add_argument(name, type=Path)
    p.add_argument("--words", type=int, default=6)
    p.add_argument("--nodes", type=int, default=3)
    p.add_argument("--work", type=int, default=48000)
    make(p.parse_args())
