"""Replace the initialization proofs while preserving the visible interface.

It reads the old action declarations only after the independent raw search
is frozen. The old proof bodies are never copied into the new initialization.
"""

import argparse
from collections import defaultdict
from itertools import permutations
from pathlib import Path

from v3.scale.calculus import encode
from metamath_generator.token_mm import TokenDatabase
from .core import Arena, Claim, Game, export
from .official import confirmed
from .records import check_time, checksum, guard, write


def original(arena, name):
    r = arena.db.logical_assertions[name]
    row = arena.raw.assertions[name]
    params = tuple((e.expression[1], e.expression[0]) for e in row.floating)
    d = tuple(sorted(tuple(sorted((a, b))) for a, b in row.disjoints))
    return Claim(
        encode(r.conclusion.args[0], {}),
        tuple(encode(h.expr.args[0], {}) for h in r.hypotheses),
        params,
        d,
    )


def signature(raw):
    return (
        raw.kind,
        raw.expression,
        tuple(h.expression for h in raw.hypotheses),
        raw.variable_types,
        frozenset(tuple(sorted(x)) for x in raw.disjoints),
    )


def compile_base(a):
    guard(a.core, a.input, a.reference, a.out, *a.layers)
    a.out.mkdir(parents=True, exist_ok=False)
    generated = Arena(a.core, a.input)
    prev = Arena(a.reference)
    if not generated.text.startswith((a.core / "base.mm").read_text("utf8")):
        raise ValueError("source mismatch")
    ids = defaultdict(list)
    for n, q in generated.rules_as_claims.items():
        ids[q.identity(with_d=True)].append(n)
    paths = {}
    body = []
    for n, row in prev.raw.assertions.items():
        if row.kind == "$a":
            if generated.raw.assertions[n] != row:
                raise ValueError("axiom drift")
            continue
        if n in generated.raw.assertions:
            raise ValueError("unexpected name collision")
        check_time()
        q = original(prev, n)
        game = Game(generated, q)
        k = q.identity(with_d=True)
        steps = next(
            (
                (label, *order)
                for label in sorted(ids[k])
                for order in permutations(game.hyp)
                if game.complete((label, *order))
            ),
            None,
        )
        if steps is None:
            raise ValueError(f"no exact match for {n}: {q.describe()}")
        body.append((n, q, steps))
        paths[n] = steps
    target = a.out / "base.mm"
    cert = export(generated, target, body)
    ignored = [*prev.manifest["ignored"], *generated.lemmas]
    write(
        a.out / "base.json",
        dict(
            base=checksum(target),
            source=generated.manifest["source"],
            generated=generated.base,
            ignored=ignored,
            paths=paths,
            proofs=len(body) + len(generated.lemmas),
            certificate=cert,
            reference=prev.base,
        ),
    )
    new = Arena(a.out, strict=False)
    if (
        new.labels != prev.labels
        or new.rules_as_claims != prev.rules_as_claims
        or new.order != prev.order
        or new.arities != prev.arities
        or new.types != prev.types
    ):
        raise ValueError("visible declarations changed")
    for n, x in prev.raw.assertions.items():
        if signature(new.raw.assertions[n]) != signature(x):
            raise ValueError(f"changed order for {n}")
    print(
        "initial",
        len(generated.lemmas),
        "reproved",
        len(body),
        "visible",
        len(new.labels),
        flush=True,
    )
    overlays = []
    for layer in a.layers:
        if not layer.is_file():
            raise FileNotFoundError(layer)
        old = confirmed(layer)
        raw = layer.read_bytes()
        pre = (a.reference / "base.mm").read_bytes()
        if not raw.startswith(pre):
            raise ValueError("not a descendant")
        name = layer.parent.name + "-" + layer.name
        dest = a.out / name
        dest.write_bytes(target.read_bytes() + raw[len(pre) :])
        db = TokenDatabase.from_file(dest)
        if db.verified_proofs != old["proofs"] + len(generated.lemmas):
            raise ValueError("unverified suffix")
        overlays.append(
            dict(
                file=name,
                sha=checksum(dest),
                parent=old["sha256"],
                added=old["proofs"] - len(body),
                proofs=db.verified_proofs,
            )
        )
        print(name, overlays[-1]["proofs"], flush=True)
    write(a.out / "layers.json", overlays)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("core", "input", "reference", "out"):
        p.add_argument(key, type=Path)
    p.add_argument("--layers", type=Path, nargs="*", default=[])
    compile_base(p.parse_args())
