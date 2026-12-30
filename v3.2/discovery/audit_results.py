"""Portable review of sealed endpoint scores, public exclusions and proof receipts."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory

from .balance import analyze
from .chronicle import verify
from .contest import load_panel
from .core import Claim
from .evidence_pack import BASIS
from .panels import exposure
from .records import check_time, checksum, load, read
from .surface import undirected


def exposed_paths(root, records):
    """Relocate only data paths produced by the original experiment commands."""
    for path in records:
        keys = PureWindowsPath(path).parts
        if not (3 <= len(keys) <= 4 and keys[:2] == ("outputs", "v32-dec27")):
            raise ValueError("not an experiment exposure path")
        parts = keys[2:]
        if not all(p.replace("_", "").isalnum() for p in parts):
            raise ValueError("unsafe experiment entry")
        if parts[0] == "batch_a":
            # The exposed pool in the intact delayed ledger includes unasked
            # proposals. No need to store a second copy of the training world.
            found = [
                root / d / parts[1]
                for d in ("lag1", "lag2")
                if (root / d / parts[1] / "events.jsonl.gz").exists()
            ]
            if len(found) != 1:
                raise ValueError("missing training pool")
            yield found[0]
        else:
            yield root.joinpath(*parts)


def reselect(root, panel, stream):
    meta, tasks = load_panel(root / panel)
    stream_file = root / stream / "stream.jsonl.gz"
    if meta["stream"] != checksum(stream_file) or meta["origin"] != BASIS:
        raise ValueError("public stream mismatch")
    seen, _ = exposure(exposed_paths(root, meta["sources"]))
    if len(seen) != meta["seen"]:
        raise ValueError("public candidate exposure changed")
    counts = Counter()
    dropped = Counter()
    selected = []
    for t in load(stream_file):
        check_time()
        group = f"{t['mechanism']}-{t['group']}"
        if counts[group] >= meta["take"]:
            continue
        q = Claim.read(t["q"])
        if q.identity() != t["id"]:
            raise ValueError("wrong public key")
        tag = undirected(q)
        if tag in seen:
            dropped[t["mechanism"]] += 1
            continue
        seen.add(tag)
        selected.append(t)
        counts[group] += 1
    if selected != tasks or counts != meta["counts"] or dropped != meta["dropped"]:
        raise ValueError("fresh-panel filtering changed")
    return meta


def review(root, name):
    stream = "test" if name == "main" else name
    meta = reselect(root, stream + "Panel", stream + "Stream")
    scores = root / (name + "Scores")
    result = analyze(scores, "short")
    if result != read(scores / "analysis.json") or result["panel"] != meta["panel"]:
        raise ValueError("not the original paired results")
    extra = read(root / (name + "Detail.json"))
    if (
        extra["source"] != result["sources"]
        or extra["panel"] != meta["panel"]
        or extra["audit"] != checksum(root / (name + "Audit.json"))
    ):
        raise ValueError("unlinked proof attribution")
    by_gen = list(result["comparisons"].values())
    if len(by_gen) != 1:
        raise ValueError("expected one endpoint per experiment")
    for k, v in extra["contrasts"]["value_vs_short"].items():
        if by_gen[0][k]["value"] != v and any(
            v[j] != by_gen[0][k]["value"][j]
            for j in (
                "n",
                "gain",
                "loss",
                "delta",
                "clusters",
                "sign_flip",
                "ci",
                "reference",
                "won",
            )
        ):
            raise ValueError("inconsistent contrast")
    print(name, meta["seen"], "prior public formulas", meta["n"], "fresh goals")
    for k in ("behavior", "mixed", "graph", "outside"):
        row = by_gen[0][k]["value"]
        print(k, row["reference"], row["won"], row["n"], row["gain"], row["loss"])


def supplements(root):
    """Recalculate historical-rate contrasts and every external withdrawal from ledgers."""
    from .external_forecast import aggregate
    from .memory_report import analyze as historical, method
    from .outside_credit import recipe

    for study in ("main", "switch", "shuffle"):
        check_time()
        recalculated = historical(root, study)
        if recalculated != read(root / (method(study) + "Scores") / "analysis.json"):
            raise ValueError("historical comparison changed")
        path = root / (study + "Forecast.json")
        replay = root / (study + "Replay")
        meta = read(replay / "complete.json")
        pred = read(path)
        if meta["source"] != checksum(root / (study + "Detail.json")) or pred["audit"] != checksum(
            root / (study + "Audit.json")
        ):
            raise ValueError("wrong audit in delayed comparison")
        result = aggregate(pred, recipe(root, study), replay, meta)
        result.update(source=checksum(path), replay=checksum(replay / "complete.json"))
        if result != read(root / (study + "Utility.json")):
            raise ValueError("different external withdrawal comparison")
        scores = recalculated["contrasts"]["value_vs_memory"]["all"]
        trials = sum(result["totals"][m]["all"]["calls"] for m in ("short", "value"))
        print(study, scores["n"], "paired goals", trials, "withdrawals", flush=True)


def certificates(root):
    single = root / "example"
    meta = read(single / "delayed.json")
    files = [(single / "delayed.mm.gz", meta)]
    if (root / "cases" / "cases.json").exists():
        for x in read(root / "cases" / "cases.json")["cases"]:
            p = Path(x["file"])
            if p.name != x["file"] or not p.name.endswith(".mm.gz"):
                raise ValueError("unexpected receipt file")
            files.append((root / "cases" / p, x))
    for section in ("novel", "later"):
        extra = root / section / "examples.json"
        if not extra.is_file():
            continue
        for x in read(extra)["cases"]:
            p = Path(x["file"])
            if p.name != x["file"] or not p.name.endswith(".mm.gz"):
                raise ValueError("unexpected example")
            files.append((extra.parent / p, x))
    with TemporaryDirectory() as tmp:
        for src, info in files:
            if checksum(src) != info["compressed"]:
                raise ValueError("changed compressed proof")
            with gzip.open(src, "rb") as f:
                data = f.read(64 * 1024**2 + 1)
            if (
                len(data) > 64 * 1024**2
                or sha256(data).hexdigest() != info["certificate"]["sha256"]
            ):
                raise ValueError("receipt digest or size mismatch")
            file = Path(tmp) / "review.mm"
            file.write_bytes(data)
            replay = verify(file)
            if replay["proofs"] != info["certificate"]["proofs"]:
                raise ValueError("different proof count")
            print(src.name, replay["proofs"], "verified")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("paired")
    r.add_argument("root", type=Path)
    r.add_argument("sections", choices=("main", "orig", "switch", "shuffle"), nargs="+")
    sub.add_parser("supplements").add_argument("root", type=Path)
    c = sub.add_parser("certificates")
    c.add_argument("evidence", type=Path)
    args = p.parse_args()
    if args.command == "paired":
        for section in args.sections:
            review(args.root, section)
    elif args.command == "supplements":
        supplements(args.root)
    else:
        certificates(args.evidence)
