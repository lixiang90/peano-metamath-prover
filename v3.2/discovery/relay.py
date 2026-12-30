"""Propagate previously discovered contexts through new proved library blocks."""

import argparse
from collections import Counter
from pathlib import Path

from .contextual import mapped
from .core import Arena, Game, export
from .frame import infer
from .records import guard, write, dump, checksum
from .transport import Missing, Transport


def main(a):
    guard(a.base, a.prefix, a.extra, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    start = Arena(a.base, a.prefix)
    lib = Arena(a.base, a.extra)
    if not lib.text.startswith(start.text):
        raise ValueError("non-nested snapshots")
    counts = Counter()
    output = []
    records = []
    seen = set(lib.direct_keys)
    for op, m in infer(lib).items():
        ctx = (op, ("wff", "wff"), m.body - 1)
        z = Transport(lib, lib, {**m.bridge, "*": m.embed})
        for n in lib.lemmas:
            if n in start.rules or not lib.arities[n]:
                continue
            q = mapped(ctx, lib.rules_as_claims[n])
            if q.goal in q.facts or q.identity() in seen:
                counts["present"] += 1
                continue
            try:
                path = tuple(f"@{x}" if isinstance(x, int) else x for x in z.abstract(n))
            except Missing:
                counts["opaque"] += 1
                continue
            if not Game(lib, q).complete(path):
                counts["rejected"] += 1
                continue
            seen.add(q.identity())
            lab = "relay." + q.identity(with_d=True)
            output.append((lab, q, path))
            records.append(dict(label=lab, context=ctx, source=n, q=q.public(), steps=path))
            counts["proven"] += 1
    dump(a.out / "relay.jsonl.gz", records)
    cert = export(lib, a.out / "relay.mm", output)
    write(
        a.out / "summary.json",
        dict(
            stats=counts,
            cert=cert,
            records=checksum(a.out / "relay.jsonl.gz"),
            origin=lib.base,
            prefix=start.base,
        ),
    )
    print(counts)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("base", "prefix", "extra", "out"):
        p.add_argument(field, type=Path)
    main(p.parse_args())
