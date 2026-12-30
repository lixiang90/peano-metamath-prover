"""Make a data-only audit archive. No Python objects or executable snapshots."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

from .official import confirmed
from .records import guard, read, checksum, check_time, write, text

TRACKS = ("generations", "repeatedA", "repeatedB", "corrected", "freshClosure")
ARCHIVES = ("applyA", "applyB", "applyPrior", "openF")
SHELVES = (
    "core/base",
    "base/base",
    "autoBasis/base",
    "autoBasis/relay",
    "autoBasis/v4-promote",
    "autoBasis/sA",
    "autoBasis/sB-snapshot",
    "relay1/relay",
    "sA/snapshot",
    "sB/snapshot",
    "sC/snapshot",
    "rShelve/snapshot",
    "path1/snapshot",
    "path2/snapshot",
    "echoShelf1/snapshot",
    "echoShelf2/snapshot",
)
CASCADE = {
    "gB": ("base", "relay1/relay", "sA/snapshot"),
    "gC": ("base", "sA/snapshot", "sB/snapshot"),
    "gD": ("base", "sB/snapshot", "sC/snapshot"),
    "gR": ("autoBasis", "autoBasis/sB-snapshot", "rShelve/snapshot"),
}
PANELS = {
    "applyA": ("blindF", "autoBasis/v4-promote"),
    "applyB": ("blindF", "autoBasis/sB-snapshot"),
    "applyPrior": ("blindF", "autoBasis/sB-snapshot"),
    "openF": ("speculative", "rShelve/snapshot"),
}
# These are the recorded publication groups of this particular study.
# They have no role in sampling, calculation of rewards or training.


def collect(root):
    picks = set()

    def take(name):
        p = root / name
        if not p.is_file():
            raise FileNotFoundError(p)
        picks.add(p)

    def blobs(name, patterns):
        for pattern in patterns.split():
            picks.update(f for f in (root / name).glob(pattern) if f.is_file())

    def cert(stem, body=True):
        confirmed(root / (stem + ".mm"))
        for ext in (".verified.json", ".log"):
            take(stem + ext)
        if body:
            take(stem + ".mm")

    for name in SHELVES:
        cert(name)
    for base in ("core", "base", "autoBasis"):
        take(base + "/base.json")
    take("autoBasis/layers.json")
    blobs(
        ".",
        "*Check.json *check.json approve*.json frozen*.json promise.json order.json ratings.json",
    )
    for name in ("speculative", "blindF", "prospect", "survey", "joint", "scale"):
        blobs(name, "summary.json audit.json *.jsonl.gz")
    for name in (
        "prospectRun2",
        "surveyRun",
        "jointRun",
        "scaleRun",
        "revisit1",
        "revisitEF",
        "withdrawB",
        "withdrawC",
    ):
        blobs(name, "summary.json *.jsonl.gz *.verified.json *.log")
    for name in ARCHIVES:
        cert(name + "/solutions", False)
        blobs(name, "summary.json *.jsonl.gz")
    for name in CASCADE:
        take(name + "/analysis.json")
        take(name + "/distinct.jsonl.gz")
        for side in ("before", "after"):
            prefix = name + "/" + side
            cert(prefix + "/found", False)
            blobs(prefix, "summary.json selected.jsonl.gz")
    for name in ("knotPilot", "gA", "newW", "oldW"):
        blobs(name, "summary.json selected.jsonl.gz")
    take("alti/distinct.jsonl.gz")
    for i in range(len(TRACKS)):
        cert(f"rollback{i}/rollback", False)
        blobs(f"rollback{i}", "summary.json rollback.jsonl.gz")
    for name in ("gate2", "gate3", "gate4"):
        take(name + "/gate.json")
    for name in ("div1", "div2", "cmpStudy", "train_index", "kIndex", "cIndex", "e2idx"):
        blobs(name, "summary.json")
    take("cmpStudy.json")
    for name in (
        "auto1",
        "auto2",
        "auto3",
        "tour1",
        "tour2",
        "tour3",
        "e2idx",
        "cTrain",
        "fTrain",
        "uTrain",
        "intTrain0",
        "intTrain1",
        "intTrain2",
        "raw_closed",
        "raw_reference",
    ):
        blobs(name, "summary.json")
    for name in ("compactSteps", "rawSteps", "mixedDev", "rbank"):
        blobs(name, "table.json")
    for name in ("corrected", "freshClosure", "generations", "repeatedA", "repeatedB"):
        blobs(name, "shelf*/snapshot.first.log")
    for i in range(1, 4):
        cert(f"continuation/shelf{i}/snapshot", i == 3)
        cert(f"continuation/batch{i}/found", False)
        blobs(f"continuation/batch{i}", "summary.json ledger.jsonl.gz selected.jsonl.gz")
        take(f"continuation/shelf{i}/summary.json")
    take("continuation/lineage.json")
    for i in ("stream", "scaleStream"):
        blobs(i, "summary.json")
    for name in ("rotClean", "walkB", "walkC", "walkD", "echo1", "echo2"):
        cert(name + "/found", False)
        blobs(name, "summary.json ledger.jsonl.gz selected.jsonl.gz")
    for n in TRACKS:
        take(n + "/lineage.json")
        info = read(root / n / "lineage.json")
        for i in range(1, len(info["rounds"]) + 1):
            cert(f"{n}/shelf{i}/snapshot", i == len(info["rounds"]))
            take(f"{n}/shelf{i}/summary.json")
            cert(f"{n}/batch{i}/found", False)
            blobs(f"{n}/batch{i}", "summary.json ledger.jsonl.gz selected.jsonl.gz")
    for name in ("rankingPublic", "rankings", "rankNewPublic", "rankNew"):
        blobs(name, "index.json *.jsonl.gz")
    for name in ("K1", "E1", "E2", "E3", "F", "R1", "K2", "K3", "L1", "L2", "L3", "C1", "C2", "C3"):
        take(name + "/run.json")
    for name in (
        "gA",
        "sA",
        "sB",
        "sC",
        "sD",
        "echoShelf1",
        "echoShelf2",
        "path1",
        "path2",
        "rShelve",
        "div1",
        "div2",
        "short2",
        "gate2",
        "gate3",
        "gate4",
        "common1",
        "commonProofs",
        "harvest2",
        "transfer1",
        "transfer2",
        "routes1",
        "routes2",
        "routes3",
        "intSub",
        "intIdx",
        "hOnline",
        "raw_closed",
        "raw_reference",
        "uTrain",
        "cTrain",
        "fTrain",
        "wide1",
        "wide2",
        "exchange1",
        "relay1",
        "logic1",
        "logic2",
        "logic3",
        "logic4",
        "logic5",
        "logic6",
    ):
        blobs(name, "summary.json")
    for name in ("intMix", "compactMix", "E1Data", "E2Data", "rawMix"):
        take(name + "/table.json")
    return sorted(picks)


def safe(name):
    parts = name.split("/")
    return (
        len(parts) < 9
        and all(
            re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]{0,110}", part)
            and not part.endswith(".")
            and not PureWindowsPath(part).is_reserved()
            for part in parts
        )
        and PurePosixPath(name).suffix in {".json", ".mm", ".gz", ".log"}
    )


def put(archive, name, data):
    if not safe(name):
        raise ValueError("not an audit artifact")
    z = ZipInfo(name, (2026, 12, 21, 0, 0, 0))
    z.compress_type = ZIP_DEFLATED
    z.external_attr = 0o100644 << 16
    archive.writestr(z, data, compresslevel=9)


def build(root, out):
    guard(root, out, out.with_suffix(".json"))
    pack_files(root, out, collect(root))


def pack_files(root, out, files):
    entries = {}
    with ZipFile(out, "x") as archive:
        for file in files:
            check_time()
            name = file.relative_to(root).as_posix()
            data = file.read_bytes()
            entries[name] = dict(sha=sha256(data).hexdigest(), bytes=len(data))
            put(archive, name, data)
        put(archive, "manifest.json", text(entries).encode("ascii"))
    info = dict(
        sha256=checksum(out),
        files=len(entries),
        compressed=out.stat().st_size,
        expanded=sum(s["bytes"] for s in entries.values()),
    )
    write(out.with_suffix(".json"), info)
    print(info)


def unpack(src, out, tracks=(*TRACKS, "continuation")):
    """Only restore known, bounded, non-executable files in a new directory."""
    manifest = read(src.with_suffix(".json"))
    if checksum(src) != manifest["sha256"]:
        raise ValueError("modified archive")
    with ZipFile(src) as archive:
        files = archive.infolist()
        names = [f.filename for f in files]
        if (
            len(files) > 2000
            or len(set(n.casefold() for n in names)) != len(files)
            or sum(f.file_size for f in files) > 256 * 1024**2
            or not all(map(safe, names))
        ):
            raise ValueError("unsafe archive members")
        details = json.loads(archive.read("manifest.json"))
        if (
            len(details) != manifest["files"]
            or set(names) != set(details) | {"manifest.json"}
            or sum(d["bytes"] for d in details.values()) != manifest["expanded"]
        ):
            raise ValueError("inconsistent manifest")
        out.mkdir(exist_ok=False, parents=True)
        for name, entry in details.items():
            dest = out / name
            if not dest.resolve().is_relative_to(out.resolve()):
                raise ValueError("outside destination")
            data = archive.read(name)
            if len(data) != entry["bytes"] or sha256(data).hexdigest() != entry["sha"]:
                raise ValueError(f"corrupt member {name}")
            dest.parent.mkdir(exist_ok=True, parents=True)
            with dest.open("xb") as f:
                f.write(data)
    for n in tracks:
        layers = read(out / n / "lineage.json")["rounds"]
        if len(layers) != (3 if n in ("continuation", "wider", "bridge") else 6):
            raise ValueError("unexpected trajectory length")
        body = (out / n / f"shelf{len(layers)}" / "snapshot.mm").read_bytes()
        for i, row in enumerate(layers, 1):
            base = out / n / f"shelf{i}"
            if i != len(layers):
                size = read(base / "summary.json")["bytes"]
                with (base / "snapshot.mm").open("xb") as f:
                    f.write(body[:size])
            if confirmed(base / "snapshot.mm")["sha256"] != row["output"]:
                raise ValueError("prefix mismatch")
    print("unpacked", len(details), out, flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["build", "unpack"])
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    (build if a.command == "build" else unpack)(a.source, a.out)
