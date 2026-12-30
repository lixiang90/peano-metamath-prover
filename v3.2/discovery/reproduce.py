"""Recompute an archived experiment using the actual question and action ledgers.

The archive intentionally does not duplicate gigantic, uncompressed proof
files. Re-emit them in memory and compare with the exact bytes checked by the
official verifier. --keep writes a copy for a second verifier run.
"""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from metamath_generator.token_mm import TokenDatabase
from .audit import comparison
from .bundle import CASCADE, PANELS, TRACKS
from .cascade import summarize
from .core import Arena, Claim, emit, label_for, check_target
from .evaluate import panel
from .official import confirmed
from .records import check_time, checksum, guard, read, load
from .bootstrap import inherited


def model(root, weights):
    import torch
    from .fit import fingerprint
    from .network import Config, Policy, restore

    info = read(weights.with_suffix(".json"))
    if info["sha256"] != checksum(weights):
        raise ValueError("modified model")
    origin = read(root / "K1/run.json")
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(origin["args"]["seed"])
        start = Policy(Config(**info["config"]))
        seed_hash = fingerprint(start)
    if seed_hash != origin["initial"] or "parent" in origin:
        raise ValueError("different initialization")
    previous = None
    total = 0
    for stage in ("K1", "E1", "E2", "F"):
        path = root / stage / "run.json"
        record = read(path)
        if record["initial"] != seed_hash:
            raise ValueError("unrelated model")
        if previous and (
            record["parent_run"] != checksum(previous) or record["parent"] != read(previous)["best"]
        ):
            raise ValueError("checkpoint lineage has a gap")
        total += record["best"]["step"]
        previous = path
    net = restore(weights, "cpu", info["codec"])
    final = read(root / "F/run.json")["best"]
    if (
        fingerprint(net) != final["hash"]
        or info["source"] != final
        or info["run"] != checksum(previous)
        or read(root / "approveF.json")["checks"]["F"] != final["sha256"]
    ):
        raise ValueError("checkpoint does not correspond to the selected run")
    print(
        "initial",
        seed_hash,
        "optimizer steps on released path",
        total,
        "model",
        final["hash"],
        flush=True,
    )


def sealed(root, relative, lib, rows, keep):
    path = root / relative
    info = read(path.with_suffix(".verified.json"))
    if info["log"] != checksum(path.with_suffix(".log")):
        raise ValueError("changed official log")
    data = bytearray(lib.text.encode("utf8"))
    targets = {}
    for n, q, steps in rows:
        check_time()
        if n in targets or n in lib.raw.assertions:
            raise ValueError("duplicate label")
        data.extend(emit(lib, q, steps, n).encode("utf8"))
        targets[n] = q
    if sha256(data).hexdigest() != info["sha256"] or info[
        "proofs"
    ] != lib.raw.verified_proofs + len(targets):
        raise ValueError(f"cannot exactly reconstruct {relative}")
    db = TokenDatabase.from_text(data.decode("utf8"))
    if db.verified_proofs != info["proofs"]:
        raise ValueError("independent proof replay failed")
    for n, q in targets.items():
        check_target(db.assertions[n], q)
    if keep:
        dest = keep / relative
        dest.parent.mkdir(exist_ok=True, parents=True)
        if dest.resolve().is_relative_to(keep.resolve()):
            with dest.open("xb") as out:
                out.write(data)
        else:
            raise ValueError("invalid output path")
    print(relative, len(targets), "exact", info["sha256"][:16], flush=True)


def check_panel(root, name, keep, spec=None):
    study, base = PANELS[name] if spec is None else spec
    queries = root / study / "questions.jsonl.gz"
    expected = dict(panel(queries))
    folder = root / name
    meta = read(folder / "summary.json")
    lib = Arena(root / "autoBasis", root / (base + ".mm"))
    if (
        meta["library"] != lib.base
        or meta["queries"] != checksum(queries)
        or meta["certificate"]["sha256"] != read(folder / "solutions.verified.json")["sha256"]
    ):
        raise ValueError("treatment inputs changed")
    seen = {}
    wins = {}
    for key, info in meta["results"].items():
        if not key.isidentifier():
            raise ValueError("invalid method")
        path = folder / (key + ".jsonl.gz")
        if checksum(path) != info["sha"]:
            raise ValueError("altered ledger")
        marks = {}
        for row in load(path):
            k = row["id"]
            if (
                k in marks
                or k not in expected
                or bool(row["path"]) != row["won"]
                or not 0 <= row["expanded"] <= meta["limit"]
                or not 0 <= row["work"] <= meta["work"]
            ):
                raise ValueError("invalid or repeated observation")
            marks[k] = row["won"]
            if row["won"]:
                q = expected[k]
                label = label_for(q, row["path"])
                if row["label"] != label:
                    raise ValueError("foreign proof")
                seen.setdefault(label, (label, q, row["path"]))
        if marks.keys() != expected.keys() or sum(marks.values()) != info["solved"]:
            raise ValueError("incorrect score")
        wins[key] = sum(marks.values())
    sealed(root, name + "/solutions.mm", lib, seen.values(), keep)
    print(name, len(expected), wins, flush=True)
    return wins


def check_growth(root, name, keep):
    base, old, new = CASCADE[name]
    meta = read(root / name / "analysis.json")
    results = read(root / (name + "Check.json"))
    file = root / name / "distinct.jsonl.gz"
    if results["data"] != checksum(file) or results["data"] != meta["distinct"]:
        raise ValueError("different conjecture stream")
    rows = list(load(file))
    if len({r["id"] for r in rows}) != len(rows) or len(rows) != meta["unique"]:
        raise ValueError("repeated claim")
    history = ["gA/selected", "knotPilot/selected"]
    if name in ("gC", "gD", "gR"):
        history.append("gB/distinct")
    if name in ("gD", "gR"):
        history.append("gC/distinct")
    if name == "gR":
        history.extend(
            ["gD/distinct", "rotClean/ledger", "newW/selected", "oldW/selected", "alti/distinct"]
        )
    avoid = {r["id"] for s in history for r in load(root / (s + ".jsonl.gz"))}
    if len(avoid) != meta["history"]:
        raise ValueError("different prior proposals")
    previous = None
    for side, source in (("before", old), ("after", new)):
        lib = Arena(root / base, root / (source + ".mm"))
        if previous is None:
            previous = set(lib.labels)
        triples = []
        for r in rows:
            q = Claim.read(r["q"])
            if q.identity() != r["id"] or q.facts:
                raise ValueError("changed claim")
            steps = r[side]["steps"]
            if steps:
                label = "closed." + r["id"]
                if label in lib.raw.assertions:
                    label = "replicate." + r["id"]
                triples.append((label, q, steps))
        sealed(root, name + "/" + side + "/found.mm", lib, triples, keep)
    actual = summarize(rows, avoid, set(lib.labels) - previous)
    if actual != meta["groups"] or actual != results["groups"]:
        raise ValueError("published statistics do not match")
    print(name, actual["fresh"]["contrast"], flush=True)


def check_track(root, name, keep):
    report = read(root / name / "lineage.json")
    libpath = root / (
        "corrected/shelf6/snapshot.mm"
        if name in ("continuation", "wider", "bridge")
        else "autoBasis/relay.mm"
    )
    for i, row in enumerate(report["rounds"], 1):
        prefix = f"{name}/batch{i}"
        folder = root / prefix
        lib = Arena(root / "autoBasis", libpath)
        s = read(folder / "summary.json")
        if (
            s["ledger"] != checksum(folder / "ledger.jsonl.gz")
            or lib.base != row["input"]
            or s["certificate"]["sha256"] != read(folder / "found.verified.json")["sha256"]
        ):
            raise ValueError("inconsistent history")
        stats = Counter()
        triples = []
        kept = []
        prior = libpath.read_bytes()
        for case in load(folder / "ledger.jsonl.gz"):
            q = Claim.read(case["q"])
            result = case["trials"][-1]
            if q.identity() != case["id"] or q.facts:
                raise ValueError("not a closed discovery")
            stats[result["mode"]] += 1
            if result["steps"]:
                label = (
                    "repeat." if "closed." + case["id"] in lib.raw.assertions else "closed."
                ) + case["id"]
                triples.append((label, q, result["steps"]))
                if label in row["kept"]:
                    if result["mode"] != "structural":
                        raise ValueError("invalid selection")
                    kept.append((label, q, result["steps"]))
        if dict(stats) != row["stats"]:
            raise ValueError("counts disagree")
        sealed(root, prefix + "/found.mm", lib, triples, keep)
        blocks = {n: emit(lib, q, s, n).encode("utf8") for n, q, s in kept}
        libpath = root / name / f"shelf{i}/snapshot.mm"
        if (
            prior + b"".join(blocks[n] for n in row["kept"]) != libpath.read_bytes()
            or confirmed(libpath)["sha256"] != row["output"]
        ):
            raise ValueError("inter-generation link broken")


def check_survey(root, folder, keep, labels=None):
    if labels is None:
        labels = ["initial", *TRACKS[:3]] if folder == "survey" else ["initial", *TRACKS]
    meta = read(root / (folder + "Check.json"))
    cases = list(load(root / folder / "panel.jsonl.gz"))
    audit = {r["id"]: r for r in cases}
    if len(audit) != len(cases) or len(audit) != meta["stats"]["all"]["n"]:
        raise ValueError("invalid panel")
    rows = {}
    for name in labels:
        if folder == "renew":
            extra = (
                "corrected/shelf6/snapshot.mm"
                if name == "initial"
                else f"{name}/shelf3/snapshot.mm"
            )
        else:
            extra = "autoBasis/relay.mm" if name == "initial" else f"{name}/shelf6/snapshot.mm"
        lib = Arena(root / "autoBasis", root / extra)
        ledger = root / (folder + "Run") / (name + ".jsonl.gz")
        if checksum(ledger) != meta["certs"]["results"][name]["ledger"]:
            raise ValueError("survey ledger changed")
        triples = []
        seen = {}
        for case, answer in zip(cases, load(ledger), strict=True):
            k = case["id"]
            q = Claim.read(case["q"])
            if k != answer["id"] or k != q.identity():
                raise ValueError("panel alignment")
            seen[k] = dict(won=bool(answer["steps"]))
            if answer["steps"]:
                triples.append(("survey." + k, q, answer["steps"]))
        rows[name] = seen
        expected = meta["stats"]["all"]["results"][name]
        if len(triples) != expected["solved"]:
            raise ValueError("wrong total")
        if (
            name != "initial"
            and comparison(rows, audit, list(audit), [name], ["initial"]) != expected["paired"]
        ):
            raise ValueError("wrong comparison")
        sealed(root, folder + "Run/" + name + ".mm", lib, triples, keep)
    return audit, rows


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument(
        "tasks",
        nargs="+",
        choices=["model", *PANELS, *CASCADE, *TRACKS, "continuation", "survey", "joint", "scale"],
    )
    p.add_argument(
        "--weights", type=Path, default=Path(__file__).resolve().parents[1] / "evidence/F.npz"
    )
    p.add_argument("--keep", type=Path)
    a = p.parse_args()
    from .records import SOURCE

    allowed = [a.root, a.weights, a.weights.with_suffix(".json"), SOURCE.parent]
    if a.keep:
        a.keep.mkdir(exist_ok=False, parents=True)
        allowed.append(a.keep)
    guard(*allowed)
    raw, _ = inherited()
    prefix = raw.isolated_source().encode("utf8")
    if prefix != (a.root / "core/base.mm").read_bytes():
        raise ValueError("unexpected system")
    for path in ("autoBasis/relay.mm", "base/base.mm", "autoBasis/sB-snapshot.mm"):
        buf = (a.root / path).read_bytes()
        if not buf.startswith(prefix) or b" $a " in buf[len(prefix) :]:
            raise ValueError("library changes the axioms")
    for name in a.tasks:
        check_time()
        if name == "model":
            model(a.root, a.weights)
        elif name in PANELS:
            check_panel(a.root, name, a.keep)
        elif name in CASCADE:
            check_growth(a.root, name, a.keep)
        elif name in TRACKS or name == "continuation":
            check_track(a.root, name, a.keep)
        else:
            check_survey(a.root, name, a.keep)


if __name__ == "__main__":
    main()
