"""Reproducible, bounded archive of delayed-value research and verified proofs.

Include only public formulas, small ledgers, chronological proof suffixes and
metrics. No executables, temporary full snapshots, optimizer or scratch runs.
"""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .bundle import pack_files, safe, unpack
from .horizon import read_world
from .records import check_time, checksum, read

BASIS = "bddd4805ea3f6d2e1ae20eaaa0f1f0e9611d03a8dd5c8ef4151a4f7600ec1d15"
PRIMARY = "9b9dbaa449a3b42e58360fa0af7c791de10711a327bccb6309b91dec430fcde9"


def histories(root):
    registered = read(root / "plan.json")
    yield root / "plan.json"
    for cfg in registered:
        folder = root / cfg["name"]
        data = read_world(folder)
        if data["spec"] != cfg or data["origin"] != BASIS:
            raise ValueError("unregistered trajectory")
        yield folder / "world.json"
        yield folder / "suffix.mm.gz"
        for j in range(1, cfg["generations"] + 1):
            for k in ("p", "g"):
                yield folder / f"{k}{j}.jsonl.gz"


def observations(root):
    yield root / "summary.json"
    peer = root.name.startswith("peers")
    if peer:
        yield root / "plan.json"
    files = sorted(root.glob("*/report.json"))
    if not files:
        raise ValueError("no mature trajectory reports")
    for p in files:
        yield p
        info = read(p)
        entries = [("peers", "ledger")] if peer else [("events", "events"), ("without", "without")]
        for name, field in entries:
            f = p.parent / (name + ".jsonl.gz")
            if checksum(f) != info[field]:
                raise ValueError("changed observation")
            yield f


def scores(root):
    yield root / "analysis.json"
    yield root / "complete.json"
    path = root / "plan.json"
    yield path
    complete = read(root / "complete.json")
    if complete["plan"] != checksum(path):
        raise ValueError("changed scoring plan")
    for job in read(path)["jobs"]:
        folder = root / job["name"]
        p = folder / "result.json"
        ledger = folder / "solutions.jsonl.gz"
        if complete["results"][job["name"]] != checksum(p) or checksum(ledger) != read(p)["ledger"]:
            raise ValueError("changed score record")
        yield p
        yield ledger


def draw(root):
    for k in ("stream.jsonl.gz", "witnesses.jsonl.gz", "draw.json"):
        yield root / k


def panel(root):
    for k in ("summary.json", "panel.jsonl.gz"):
        yield root / k
    if (root / "witness.json").is_file():
        yield root / "witness.json"


def collect(src, section):
    if section == "basis":
        root = src / "autoBasis"
        if checksum(root / "relay.mm") != BASIS:
            raise ValueError("wrong PA+ origin")
        yield root / "base.json"
        for name in ("base", "relay"):
            for suffix in (".mm", ".verified.json", ".log"):
                yield root / (name + suffix)
    elif section == "training":
        for name in ("lag0", "lag1", "lag2", "peers0", "peers1", "peers2", "beyond", "lagFour"):
            yield from observations(src / name)
        for data in ("cohort", "unfamiliar", "four", "fourBlind"):
            yield src / data / "manifest.json"
        for model in ("pilot", "value", "scramble", "unfamiliar", "four", "fourBlind"):
            for artifact in ("model.json", "held.json", "late.json"):
                if model == "pilot" and artifact == "late.json":
                    continue
                yield src / "models" / model / artifact
        yield src / "audit.json"
    elif section == "development":
        for name in ("limits_check", "dev0", "dev1", "hard0", "hard1", "hard2"):
            yield from histories(src / name)
        for name in ("streamDev", "devProblems", "hardQuestions"):
            yield from draw(src / name)
        for name in ("devPanel", "hardPanel"):
            yield from panel(src / name)
        for name in ("devScores", "hardScores"):
            yield from scores(src / name)
    elif section in ("main0", "main1", "isolate", "original", "switcher", "shuffled"):
        yield from histories(src / section)
    elif section in ("mainScores", "origScores", "switchScores", "shuffleScores"):
        prefix = section.removesuffix("Scores")
        goals = "test" if prefix == "main" else prefix
        yield from draw(src / (goals + "Stream"))
        yield from panel(src / (goals + "Panel"))
        yield from scores(src / section)
        yield src / (prefix + "Audit.json")
        yield src / (prefix + "Detail.json")
    elif section in ("cuts", "switchCuts", "origCuts", "timeMain", "timeSwitch"):
        yield from scores(src / section)
    elif section in ("switchMemory", "shuffleMemory"):
        yield from histories(src / section)
        yield from scores(src / (section + "Scores"))
        yield src / (section + "Audit.json")
    elif section == "memory":
        yield from histories(src / "memory")
        yield from scores(src / "memoryScores")
        yield src / "memoryAudit.json"
        yield src / "models" / "memory" / "model.json"
        yield src / "models" / "memory" / "averages.json"
    elif section in ("mainReplay", "switchReplay", "shuffleReplay"):
        prefix = section.removesuffix("Replay")
        yield src / (prefix + "Forecast.json")
        yield src / (prefix + "Utility.json")
        parent = src / section
        yield parent / "complete.json"
        for name, sha in read(parent / "complete.json")["reports"].items():
            p = parent / name / "summary.json"
            f = parent / name / "alternatives.jsonl.gz"
            if checksum(p) != sha or checksum(f) != read(p)["ledger"]:
                raise ValueError("changed held-out replays")
            yield p
            yield f
    elif section in ("tailLag", "switchLag", "shuffleLag"):
        prefix = section.removesuffix("Lag")
        if prefix == "tail":
            yield from histories(src / "tail")
            yield src / "tail" / "fork.json"
            yield src / "tailAudit.json"
        yield from observations(src / section)
        yield src / (prefix + "Post.json")
        yield src / (prefix + "Exposure.json")
    elif section == "diagnostics":
        for name in ("graphTrace", "novelty", "prunedNovelty", "erased"):
            yield src / (name + ".json")
    elif section == "withdrawals":
        yield from observations(src / "postLag")
        yield src / "postAudit.json"
        yield src / "backward.json"
    else:
        raise ValueError("unknown section")


def pack(src, out, section):
    folder = out / "archives"
    folder.mkdir(parents=True, exist_ok=True)
    files = list(collect(src, section))
    if (
        len(files) > 1999
        or len(set(files)) != len(files)
        or sum(p.stat().st_size for p in files) > 248 * 1024**2
        or any(not safe(p.relative_to(src).as_posix()) for p in files)
    ):
        raise ValueError("unpackable research section")
    dest = folder / (section + ".zip")
    if dest.is_file():
        verify(dest)
        with ZipFile(dest) as z:
            stored = json.loads(z.read("manifest.json"))
        if {(f.relative_to(src).as_posix(), checksum(f)) for f in files} != {
            (k, r["sha"]) for k, r in stored.items()
        }:
            raise ValueError("existing archive differs from research data")
        return
    pack_files(src, dest, files)
    verify(dest)


def verify(src):
    info = read(src.with_suffix(".json"))
    if checksum(src) != info["sha256"] or src.stat().st_size != info["compressed"]:
        raise ValueError("archive changed")
    with ZipFile(src) as archive:
        files = archive.infolist()
        names = [f.filename for f in files]
        if (
            len(names) > 2000
            or len(set(n.casefold() for n in names)) != len(names)
            or not all(map(safe, names))
            or sum(f.file_size for f in files) > 256 * 1024**2
        ):
            raise ValueError("unsupported paths or archive size")
        entries = json.loads(archive.read("manifest.json"))
        if (
            len(entries) != info["files"]
            or set(names) != set(entries) | {"manifest.json"}
            or sum(z["bytes"] for z in entries.values()) != info["expanded"]
        ):
            raise ValueError("manifest mismatch")
        for name, r in entries.items():
            check_time()
            b = archive.read(name)
            if len(b) != r["bytes"] or sha256(b).hexdigest() != r["sha"]:
                raise ValueError("changed bytes")
    return set(entries)


def restore(evidence, out, sections):
    """Verify all packages before restoring only non-executable research data."""
    folder = evidence / "archives"
    available = {f.stem: f for f in sorted(folder.glob("*.zip"))}
    sections = sections or sorted(available)
    existing = set()
    if not sections:
        raise ValueError("no research data")
    for name in sections:
        files = {f.casefold() for f in verify(available[name])}
        if existing & files:
            raise ValueError("duplicate artifacts")
        existing.update(files)
    weights = evidence / "value" / "weights.npz"
    if "training" in sections and checksum(weights) != PRIMARY:
        raise ValueError("wrong model")
    if out is None:
        print(len(sections), "sections", len(existing), "archived files verified")
        return
    out.mkdir(parents=True, exist_ok=False)
    for name in sections:
        with TemporaryDirectory(dir=out) as tmp:
            source = Path(tmp) / "data"
            unpack(available[name], source, tracks=())
            for p in source.rglob("*"):
                if not p.is_file():
                    continue
                target = out / p.relative_to(source)
                if not target.resolve().is_relative_to(out.resolve()):
                    raise ValueError("outside output root")
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as f:
                    f.write(p.read_bytes())
    if "training" in sections:
        target = out / "models" / "value"
        if read(target / "model.json")["sha"] != PRIMARY:
            raise ValueError("model manifest changed")
        with (target / "weights.npz").open("xb") as f:
            f.write(weights.read_bytes())
    print("restored", out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    g = sub.add_parser("pack")
    g.add_argument("source", type=Path)
    for cmd in (g, sub.add_parser("check"), sub.add_parser("unpack")):
        cmd.add_argument("evidence", type=Path)
        if cmd.prog.endswith("unpack"):
            cmd.add_argument("out", type=Path)
        cmd.add_argument("sections", nargs="+" if cmd is g else "*")
    a = p.parse_args()
    if a.command == "pack":
        for section in a.sections:
            pack(a.source, a.evidence, section)
    else:
        restore(a.evidence, getattr(a, "out", None), a.sections)
