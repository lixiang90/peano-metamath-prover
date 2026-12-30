"""Export a clean PA+ database and mechanically translate its logical interface."""

import argparse
from collections import Counter
from pathlib import Path

from metamath_generator.parser import MetamathParser
from metamath_generator.token_mm import TokenDatabase, _uncomment
from v3.generic.trace import public_key
from .records import SOURCE, checksum, guard, write


def inherited():
    source = TokenDatabase.from_file(SOURCE)
    parts = _uncomment(source.source_tokens)
    removed = {n for n, r in source.assertions.items() if r.expression[0] == "statement"}
    out = []
    i = 0
    while i < len(parts):
        if parts[i] in removed and parts[i + 1] == "$a":
            i = parts.index("$.", i) + 1
        else:
            out.append(parts[i])
            i += 1
    reduced = TokenDatabase.from_text(" ".join(out))
    if reduced.assertions != {k: r for k, r in source.assertions.items() if k not in removed}:
        raise ValueError("source assertion drift")
    if any(r.kind != "$a" for r in reduced.assertions.values()):
        raise ValueError("audit the changed PA source before adding external proofs")
    return reduced, len(removed)


def build(path, *, logical=True):
    guard(SOURCE.parent, path)
    path.mkdir(parents=True, exist_ok=False)
    db, removed = inherited()
    clean = db.isolated_source()
    parser = MetamathParser()
    parsed = parser.parse_text(clean)
    if TokenDatabase.from_text(clean).assertions != db.assertions:
        raise AssertionError("changed scopes")
    blocks = [clean]
    ignored = []
    origins = {}
    if logical:
        # Logic compiler only. No v3 data, theorem list or sampling policy.
        from v3.extraction.extract import proposals, scope, conjunction, JOIN

        seen = {public_key(a) for a in db.assertions.values() if a.expression[0] == "|-"}
        blocks.append(conjunction(parsed))
        ignored.append(JOIN)
        candidates = {}
        for n, raw in db.assertions.items():
            if raw.expression[0] != "|-":
                continue
            for _, claim in proposals(parsed, parser, raw):
                if claim.goal in claim.inputs or len(claim.inputs) == len(raw.essential):
                    continue
                name = f"adapter{len(candidates)}"
                candidates[name] = n, scope(name, raw.variable_types, raw.disjoints, claim)
        check = TokenDatabase.from_text(
            "".join(blocks) + "".join(b for _, b in candidates.values())
        )
        for name, (n, block) in candidates.items():
            rule = check.assertions[name]
            parent = db.assertions[n]
            if (
                rule.kind != "$p"
                or rule.variable_types != parent.variable_types
                or rule.disjoints != parent.disjoints
            ):
                raise ValueError("adapter changed scope")
            ident = public_key(rule)
            if ident not in seen:
                origins[name] = n
                seen.add(ident)
                blocks.append(block)
    file = path / "base.mm"
    file.write_text("".join(blocks), encoding="utf8", newline="\n")
    check = TokenDatabase.from_file(file)
    if {n: r for n, r in check.assertions.items() if r.kind == "$a"} != db.assertions:
        raise AssertionError("axioms changed")
    arities = Counter(
        len(r.essential)
        for n, r in check.assertions.items()
        if r.expression[0] == "|-" and n not in ignored
    )
    report = dict(
        source={p.name: checksum(p) for p in SOURCE.parent.glob("peano*.mm")},
        base=checksum(file),
        removed=removed,
        original=len(parsed.logical_assertions),
        ignored=ignored,
        arities=arities,
        derived=origins,
        proofs=check.verified_proofs,
    )
    write(path / "base.json", report)
    print({k: v for k, v in report.items() if k not in ("source", "derived")}, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--raw", action="store_true")
    a = p.parse_args()
    build(a.output, logical=not a.raw)
