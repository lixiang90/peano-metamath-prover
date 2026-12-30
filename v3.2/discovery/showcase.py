"""Project verified discoveries to a standalone, human-auditable PA+ proof DAG.

This tool runs AFTER search. The selection is for presentation only.
It never generates training data or supplies an input to proof search.
"""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from metamath_generator.token_mm import TokenDatabase
from .bootstrap import inherited
from .core import Claim, check_target
from .official import confirmed
from .prune import parse, closure
from .records import SOURCE, checksum, guard, load, read, write


def verify_file(path):
    core, removed = inherited()
    prefix = core.isolated_source().encode("utf8")
    blocks, parents = parse(prefix, path.read_bytes())
    db = TokenDatabase.from_file(path)
    if (
        ({k: r for k, r in db.assertions.items() if r.kind == "$a"} != core.assertions)
        or any(r.expression[0] == "statement" for r in db.assertions.values())
        or db.verified_proofs != len(blocks)
    ):
        raise ValueError("new axiom, named problem or proof count mismatch")
    return (
        db,
        blocks,
        parents,
        dict(
            removed=removed,
            original=len(core.assertions),
            judgments=sum(r.expression[0] == "|-" for r in core.assertions.values()),
            base=sha256(prefix).hexdigest(),
            sha256=checksum(path),
            proofs=len(blocks),
        ),
    )


def describe(path, roots, meta):
    db, blocks, parents, metrics = verify_file(path)
    entries = {}
    heights = {}
    for n, s in blocks.items():
        deps = Counter(parents[n])
        heights[n] = 1 + max((heights[k] for k in deps), default=0)
        steps = s.split(b" $= ", 1)[1].split(b" $.", 1)[0].split()
        entries[n] = dict(
            dependencies=deps,
            depth=heights[n],
            tokens=len(steps),
            bytes=len(s),
            hash=sha256(s).hexdigest(),
        )
        if n not in meta:
            continue
        row = meta[n]
        q = Claim.read(row["q"])
        check_target(db.assertions[n], q)
        if q.facts or q.identity() != row["id"]:
            raise ValueError("not a closed discovery")
        if set(deps) & set(meta) != set(row["steps"]) & set(meta):
            raise ValueError("inconsistent high-level proof dependencies")
        entries[n]["origin"] = dict(
            group=row["group"],
            q=q.public(),
            proposal=row["source"],
            seed=row["seed"],
            index=row["index"],
            actions=len(row["steps"]),
            earlier=[k for k in deps if k in meta],
            closure=len(closure([n], parents)),
        )
    metrics.update(roots=roots, proof_dag=entries)
    return metrics


def run(a):
    guard(SOURCE.parent, a.final, a.out, *a.traces, *a.overlay)
    core, removed = inherited()
    raw = core.isolated_source().encode("utf8")
    confirmed(a.final)
    blocks, deps = parse(raw, a.final.read_bytes())
    meta = {}
    for folder in a.traces:
        summary = read(folder / "summary.json")
        file = folder / "selected.jsonl.gz"
        if (
            summary["selected"] != checksum(file)
            or confirmed(folder / "found.mm")["sha256"] != summary["certificate"]["sha256"]
        ):
            raise ValueError("unverified discovery source")
        for row in load(file):
            meta.setdefault(
                row["label"],
                dict(row, group=folder.parent.name if folder.name == "after" else folder.name),
            )
    for layer in a.overlay:
        confirmed(layer)
        b, d = parse(raw, layer.read_bytes())
        for name, s in b.items():
            # Sibling searches can rediscover the same claim with another
            # proof. Only add the explicitly requested display targets.
            if not any(name.startswith(short) for short in a.pick):
                continue
            if name in blocks or name not in meta:
                continue
            if layer.parent.name != meta[name]["group"]:
                continue
            blocks[name] = s
            deps[name] = d[name]
    roots = []
    for short in a.pick:
        choices = [n for n in meta if n in blocks and n.startswith(short)]
        if len(choices) != 1:
            raise ValueError(f"ambiguous or missing display label {short}")
        roots.append(choices[0])
    selected = closure(roots, deps)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    if a.out.exists():
        raise FileExistsError("use a new file")
    a.out.write_bytes(raw + b"".join(s for n, s in blocks.items() if n in selected))
    info = describe(a.out, roots, meta)
    write(a.out.with_suffix(".json"), info)
    print(
        "proofs", info["proofs"], "roots", len(roots), "bytes", a.out.stat().st_size, info["sha256"]
    )


def check(path):
    info = read(path.with_suffix(".json"))
    db, blocks, parents, metrics = verify_file(path)
    if (
        any(info[k] != v for k, v in metrics.items())
        or closure(info["roots"], parents) != blocks.keys()
    ):
        raise ValueError("certificate manifest altered or unrelated proofs present")
    heights = {}
    if info["proof_dag"].keys() != blocks.keys():
        raise ValueError("unexpected node set")
    for n, s in blocks.items():
        row = info["proof_dag"][n]
        heights[n] = 1 + max((heights[k] for k in parents[n]), default=0)
        if (
            row["hash"] != sha256(s).hexdigest()
            or row["dependencies"] != dict(Counter(parents[n]))
            or heights[n] != row["depth"]
        ):
            raise ValueError(f"dependency mismatch {n}")
        if "origin" in row:
            q = Claim.read(row["origin"]["q"])
            check_target(db.assertions[n], q)
            if q.facts:
                raise ValueError("unexpected hypothesis")
    return metrics


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    b = sub.add_parser("build")
    b.add_argument("final", type=Path)
    b.add_argument("out", type=Path)
    b.add_argument("--traces", nargs="+", type=Path, required=True)
    b.add_argument("--overlay", nargs="+", type=Path, default=[])
    b.add_argument("--pick", nargs="+", required=True)
    c = sub.add_parser("check")
    c.add_argument("file", type=Path)
    args = p.parse_args()
    if args.mode == "build":
        run(args)
    else:
        print(check(args.file))
