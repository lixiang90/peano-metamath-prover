"""Check the paired random-retention experiment independently of main evaluation.

The supplemental archive contains the additional paths, a frozen stream,
the saturation tests and a separate transfer test on random proof graphs.
"""

from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

from .audit import comparison
from .bundle import TRACKS, pack_files, unpack
from .official import confirmed
from .records import checksum, guard, load, read, write, check_time
from .reproduce import check_panel, check_survey, check_track, sealed
from .core import Arena, Claim, head
from .sieve import lottery
from .substitution import verify_records

RANDOM = ("lotteryA", "lotteryB")
PROBES = ("wider", "bridge")
FOLDERS = (
    "renewStream",
    "renew",
    "renewRun",
    "pairedStream",
    "paired",
    "pairedRun",
    *RANDOM,
    *PROBES,
    "outsidePanel",
    "substitution",
    "outside0",
    "outside1",
    "outside2",
    "otherA",
    "otherB",
)
PAIRS = (("corrected", "lotteryA"), ("freshClosure", "lotteryB"))


def publish(root, out):
    guard(root, out, out.with_suffix(".json"))
    files = [root / "pairedCheck.json", root / "outsideCheck.json", root / "renewCheck.json"]
    for name in FOLDERS:
        last = 3 if name in PROBES else 6
        files.extend(
            p
            for p in (root / name).rglob("*")
            if p.is_file()
            and (
                p.suffix in (".json", ".log", ".gz")
                or p.relative_to(root / name).as_posix() == f"shelf{last}/snapshot.mm"
            )
        )
    for name in (*RANDOM, *PROBES):
        for i in range(1, 4 if name in PROBES else 7):
            confirmed(root / name / f"batch{i}/found.mm")
            confirmed(root / name / f"shelf{i}/snapshot.mm")
    pack_files(root, out, sorted(files))


def verify_selection(folder, parent):
    expected = read(parent / "lineage.json")
    history = read(folder / "lineage.json")
    limit = [len(t["kept"]) for t in expected["rounds"]]
    if len(limit) != 6 or len(history["rounds"]) != 6:
        raise ValueError("unexpected number of generations")
    # Only generation one starts with the same rules in both arms.
    if checksum(folder / "batch1/ledger.jsonl.gz") != checksum(parent / "batch1/ledger.jsonl.gz"):
        raise ValueError("unmatched generation one")
    seed = read(parent / "batch1/summary.json")["seed"]
    previous = confirmed(parent.parent / "autoBasis/relay.mm")["sha256"]
    for i, row in enumerate(history["rounds"], 1):
        check_time()
        batch = folder / f"batch{i}"
        metadata = read(batch / "summary.json")
        original = read(parent / f"batch{i}/summary.json")
        opts = "seed graphs samples limit variables alphabet probes cap rounds flat extend width ground fanout preference"
        if any(metadata[k] != original[k] for k in opts.split()):
            raise ValueError("changed generator or search limits")
        if metadata["library"] != previous or row["input"] != previous:
            raise ValueError("history mismatch")
        state = read(folder / f"shelf{i}/summary.json")
        candidates = batch / "selected.jsonl.gz"
        if metadata["selected"] != checksum(candidates):
            raise ValueError("changed candidates")
        available = {r["label"]: r["steps"] for r in load(candidates)}
        structural = {
            "closed." + t["id"]: t["trials"][-1]["steps"]
            for t in load(batch / "ledger.jsonl.gz")
            if t["trials"][-1]["mode"] == "structural"
        }
        draw = seed + 10_000_000 + i
        if available != structural or draw != state["lottery"] or state["limit"] != limit[i - 1]:
            raise ValueError("unexpected pool, seed, or quota")
        if sorted(lottery(available, limit[i - 1], draw)) != sorted(row["kept"]):
            raise ValueError("random selection not reproduced")
        if state["kept"] != row["kept"]:
            raise ValueError("wrong lottery winners")
        previous = row["output"]
    return dict(
        quotas=limit,
        kept=[len(t["kept"]) for t in history["rounds"]],
        depth=history["depth"],
        counts=history["counts"],
    )


def cross_summary(root):
    """How often is knowledge actually called by a different search engine?"""
    meta = read(root / "outsideCheck.json")
    prompt = root / "outsidePanel/questions.jsonl.gz"
    audit = read(root / "outsidePanel/audit.json")
    q = {v["id"]: Claim.read(v["q"]) for v in load(prompt)}
    proven = read(root / "corrected/lineage.json")["retained"]
    table = read(root / "corrected/batch1/summary.json")["hist"]
    relations = {t["relation"] for v in table.values() for t in v["tables"]}
    field = {k: head(c.goal) in relations for k, c in q.items()}
    fresh = set(proven)
    if q.keys() != audit.keys() or not all(v["clean"] for v in audit.values()):
        raise ValueError("wrong transfer set")
    ledgers = {}
    for treatment in ("A", "B"):
        for name, rec in meta["verified"][treatment]["results"].items():
            path = root / ("other" + treatment) / (name + ".jsonl.gz")
            if checksum(path) != rec["sha"]:
                raise ValueError("changed outcome file")
            ledgers[treatment + "_" + name] = {v["id"]: v for v in load(path)}
    report = {}
    for group, choice in (("all", None), ("relation", True), ("other", False)):
        keys = [k for k in q if choice is None or field[k] == choice]
        scores = {}
        for name in meta["verified"]["A"]["results"]:
            old, new = "A_" + name, "B_" + name
            changed = comparison(ledgers, audit, keys, [new], [old])
            uses = [k for k in keys if fresh.intersection(ledgers[new][k]["path"])]
            scores[name] = dict(
                paired=changed,
                initial=sum(ledgers[old][k]["won"] for k in keys),
                final=sum(ledgers[new][k]["won"] for k in keys),
                called=len(uses),
                gain_called=sum(not ledgers[old][k]["won"] for k in uses),
            )
            if choice is None and changed != meta["groups"]["all"]["comparisons"][f"{new}/{old}"]:
                raise ValueError("inconsistent public score")
        report[group] = dict(n=len(keys), scores=scores)
        print(
            "cross",
            group,
            len(keys),
            {
                k: (v["initial"], v["final"], v["called"], v["gain_called"])
                for k, v in scores.items()
            },
            flush=True,
        )
    return report


def verify_cross(root):
    base = Arena(root / "autoBasis", root / "autoBasis/relay.mm")
    expected = read(root / "outsidePanel/audit.json")
    present = set()
    for name in ("outside0", "outside1", "outside2"):
        meta = read(root / name / "summary.json")
        path = root / name / "private.jsonl.gz"
        if (
            checksum(path) != meta["files"]["private"]
            or meta["certificate"]["library"] != base.base
        ):
            raise ValueError("reference proof inputs changed")

        def replay():
            for t in load(path):
                q = Claim.read(t["q"])
                if q.identity() != t["id"]:
                    raise ValueError("foreign target")
                if t["id"] in expected and expected[t["id"]]["seed"] == t["seed"] and t["eligible"]:
                    present.add(t["id"])
                yield t["name"], q, t["steps"]

        sealed(root, name + "/generated.mm", base, replay(), None)
    if present != expected.keys():
        raise ValueError("missing reference proofs")
    for name, source in (("otherA", "autoBasis/relay"), ("otherB", "corrected/shelf6/snapshot")):
        check_panel(root, name, None, spec=("outsidePanel", source))
    return cross_summary(root)


def analyze(root):
    report = {}
    for t in PROBES:
        check_track(root, t, None)
        line = read(root / t / "lineage.json")
        report[t] = dict(
            kept=[len(row["kept"]) for row in line["rounds"]],
            counts=line["counts"],
            within_calls=sum(sum(row["uses"].values()) for row in line["rounds"]),
        )
    report["outside"] = verify_cross(root)
    report["substitution"] = verify_records(root)
    renewal, stats = check_survey(root, "renew", None, labels=["initial", "continuation", *PROBES])
    report["renew"] = read(root / "renewCheck.json")["stats"]
    holdout = read(root / "renew/summary.json")
    if holdout["source"] != checksum(root / "renewStream/proposals.jsonl.gz") or holdout[
        "queries"
    ] != checksum(root / "renew/panel.jsonl.gz"):
        raise ValueError("renewal input drift")
    for old, new in PAIRS:
        report[new] = verify_selection(root / new, root / old)
        check_track(root, new, None)
    names = ["initial", "corrected", "freshClosure", *RANDOM]
    cases, rows = check_survey(root, "paired", None, labels=names)
    stream = root / "pairedStream"
    stream_hash = checksum(stream / "proposals.jsonl.gz")
    panel = read(root / "paired/summary.json")
    if (
        stream_hash != read(stream / "summary.json")["proposals"]
        or stream_hash != panel["source"]
        or panel["queries"] != checksum(root / "paired/panel.jsonl.gz")
    ):
        raise ValueError("changed survey")
    seen = set()
    for name in (*TRACKS, *RANDOM, "continuation"):
        for f in (root / name).glob("batch*/ledger.jsonl.gz"):
            seen.update(t["id"] for t in load(f))
    for name in ("joint", "survey", "scale"):
        seen.update(t["id"] for t in load(root / name / "panel.jsonl.gz"))
    if seen.intersection(cases) or len(seen) != panel["history"]:
        raise ValueError("exclusions changed")
    source = {
        t["id"]: t
        for t in load(stream / "proposals.jsonl.gz")
        if t["id"] in cases
        and t["seed"] == cases[t["id"]]["seed"]
        and t["group"] == cases[t["id"]]["group"]
    }
    if source.keys() != cases.keys() or any(v["q"] != cases[k]["q"] for k, v in source.items()):
        raise ValueError("different stream")
    for group in ("all", "mixed", "behavior"):
        keys = [k for k, t in cases.items() if group == "all" or t["group"] == group]
        report[group] = dict(
            n=len(keys),
            solved={name: sum(rows[name][k]["won"] for k in keys) for name in names},
            paired=[comparison(rows, cases, keys, [old], [new]) for old, new in PAIRS],
        )
        print(group, report[group], flush=True)
    seen.update(cases)
    seen.update(t["id"] for t in load(root / "outsidePanel/questions.jsonl.gz"))
    for name in PROBES:
        for f in (root / name).glob("batch*/ledger.jsonl.gz"):
            seen.update(t["id"] for t in load(f))
    if seen.intersection(renewal) or len(seen) != holdout["history"]:
        raise ValueError("saturation panel not fresh")
    for group, result in report["renew"].items():
        keys = [k for k, r in renewal.items() if group == "all" or r["group"] == group]
        for name, row in result["results"].items():
            if sum(stats[name][k]["won"] for k in keys) != row["solved"]:
                raise ValueError("renewal transfer mismatch")
    return report


def verify(study, supplement, output):
    output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(prefix="paired-", dir=output.parent) as folder:
        root = Path(folder) / "data"
        extra = Path(folder) / "control"
        unpack(study, root)
        unpack(supplement, extra, tracks=(*RANDOM, *PROBES))
        for e in extra.iterdir():
            if e.name not in (*FOLDERS, "pairedCheck.json", "outsideCheck.json", "renewCheck.json"):
                raise ValueError("unknown supplemental component")
            target = root / e.name
            if target.exists():
                raise ValueError("cannot overwrite a study component")
            if e.is_dir():
                shutil.copytree(e, target)
            else:
                shutil.copyfile(e, target)
        stats = analyze(root)
        write(output, dict(study=checksum(study), supplement=checksum(supplement), stats=stats))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    sub = p.add_subparsers(required=True)
    for name, fields, func in (
        ("build", "root out", publish),
        ("check", "study supplement output", verify),
    ):
        c = sub.add_parser(name)
        c.set_defaults(func=func)
        for field in fields.split():
            c.add_argument(field, type=Path)
    args = vars(p.parse_args())
    action = args.pop("func")
    action(**args)
