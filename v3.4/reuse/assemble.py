"""Freeze disjoint channel-local selections; only the evaluator sees the concatenation.

Two channels may discover the same claim. They retain their own proof, DV conditions,
probe observations and order. No one search can see both copies.
"""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
import numpy as np

from evolution.dataset import save_npz
from evolution.ledger import checksum, key, read, write, stop
from evolution.proof import Derivation
from .common import HERE, PREV, SYSTEMS, check, load_base, require
from .lock import load_lock, inheritance
from .policy import load
from .value import load_value
from .profiles import structural
from .choose import decide
from .tail import bitset


def check_channels(g, n, root, ref, items, library):
    model = load(root / "core")
    weights = load_value(root / "value", root / "core")
    cfg = ref["admission"]["config"]
    selection = read(root / "admit" / (n + ".json"))
    verified = {}
    cursor = 0
    for channel in ref["channels"]:
        k = ref["systems"][n]["channels"][channel]["selected"]
        part = items[cursor : cursor + k]
        ds = library[cursor : cursor + k]
        if (
            len(ds) != k
            or len({d.q.tag() for d in ds}) != k
            or any(r["cohort"] != [channel] for r in part)
        ):
            raise ValueError("mixed channel evidence")
        if [d.q.tag() for d in ds] != sorted(r["tag"] for r in part):
            raise ValueError("unexpected ordering")
        path = root / "signals" / channel
        with np.load(path / (n + ".npz"), allow_pickle=False) as f:
            data = {j: f[j] for j in f.files}
        values = structural(g, model, part)
        if not all(np.array_equal(data[j], values[j]) for j in ("info", "fold")):
            raise ValueError("different metadata")
        data["encoding"] = values["encoding"]
        covered = read(path / (n + ".json.gz"))["strict"]
        picks, _, _, _ = decide(
            g, n, part, ds, data, weights, ref["observation"], cfg, [bitset(x) for x in covered]
        )
        for method, indices in picks.items():
            label = channel + "_" + method
            if label in ref["experiment"]["arms"]:
                verified[label] = [j + cursor for j in indices[: ref["experiment"]["quota"]]]
        cursor += k
    if verified != selection or cursor != len(items) or set(verified) != set(ref["experiment"]["arms"]):
        raise ValueError("wrong selected shelves")


def verify_prefix(note, blocks, cap):
    if not blocks or len(blocks) != note["blocks"] or note["cpu"] != blocks[-1][6]:
        raise ValueError("incomplete metering")
    elapsed = 0.0
    for j, row in enumerate(blocks):
        if j != row[0] or not elapsed <= row[6] <= cap:
            raise ValueError("untrusted prefix")
        elapsed = row[6]
    if note["excess"] is None or note["excess"][0] != len(blocks) or elapsed + note["excess"][1] <= cap:
        raise ValueError("not the maximal measured prefix")


def assemble(a):
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    task, targets = read(a.config), read(a.generate)
    w, out = a.work, a.out
    if targets["stage"] != task["source"] or targets["batches"] != task["split"] * 2:
        raise ValueError("different target configuration")
    load_lock(a.ancestor)
    load_lock(a.teacher)
    check(w / "core/model.json", checksum(a.ancestor / "core/model.json"))
    check(w / "renew/value.json", checksum(a.teacher / "value/value.json"))
    mapping = {"core": w / "core", "value": w / "renew"}
    for file in ("core/weights.npz", "core/model.json", "value/head.npz", "value/value.json"):
        (out / file).parent.mkdir(parents=True, exist_ok=True)
        src = mapping[Path(file).parent.name] / Path(file).name
        check(src, checksum(a.teacher / file))
        copyfile(src, out / file)
    discovery = read(w / "funding/graph/plan.json")
    stages = discovery["config"]["stages"]
    if discovery["lock"] != checksum(a.ancestor / "lock.json") or discovery["replay"]:
        raise ValueError("unexpected discovery background or replay input")
    quota = task["quota"]
    systems = {}
    algorithm = None
    probe = None
    for n in SYSTEMS:
        stop()
        g = load_base(a.root, n)
        prior = None
        bank = []
        selected = {}
        results = {}
        for label in stages:
            source = w / "funding" / label
            scan = w / "meter-scan" / label
            signals = w / "meter-signals" / label
            picks = w / "meter-picks" / label
            cert = w / "meter-check" / label
            evidence, answers, features, choice, proof = [
                require(path, n) for path in (source, scan, signals, picks, cert)
            ]
            if read(source / "plan.json") != {**discovery, "channel": label}:
                raise ValueError("unmatched discovery")
            scanplan = read(scan / "plan.json")
            props = read(signals / "plan.json")
            decision = read(picks / "plan.json")
            algorithm = algorithm or decision["config"]
            probe = probe or scanplan
            if (
                algorithm != decision["config"]
                or scanplan["config"] != probe["config"]
                or scanplan["input"][n]["questions"] != probe["input"][n]["questions"]
                or scanplan["input"][n]["old"] != evidence["baseline.json.gz"]
                or scanplan["input"][n]["library"] != evidence["library.json.gz"]
            ):
                raise ValueError("mixed probe")
            if (
                props["probe"] != checksum(scan / "complete.json")
                or props["catalog"] != checksum(source / "complete.json")
                or decision["profiles"] != checksum(signals / "complete.json")
                or decision["catalog"] != props["catalog"]
                or decision["value"] != checksum(out / "value/value.json")
                or any(
                    x["model"] != checksum(out / "core/model.json") for x in (decision, props, scanplan)
                )
            ):
                raise ValueError("unbound signals")
            checkplan = read(cert / "plan.json")
            before = read(source / n / "baseline.json.gz")
            if prior is None:
                prior = before
            elif prior != before:
                raise ValueError("mixed prior")
            rows = read(source / n / "catalog.json.gz")
            if len(rows) != discovery["config"]["retain"] or evidence["selected"] != len(rows):
                raise ValueError("proposal quota mismatch")
            if (
                not checkplan["checker"]
                or checkplan["source"] != checksum(source / "complete.json")
                or proof["proofs"] != len(rows) + len(before)
                or [x["derivation"] for x in rows] != read(source / n / "library.json.gz")
            ):
                raise ValueError("not certified")
            verify_prefix(evidence, read(source / n / "blocks.json.gz"), discovery["config"]["seconds"])
            for f in ("blocks.json.gz", "receipt.json"):
                dest = out / "prefixes" / label / n / f
                dest.parent.mkdir(parents=True, exist_ok=True)
                copyfile(source / n / f, dest)
            folder = out / "signals" / label
            with np.load(signals / n / "features.npz", allow_pickle=False) as f:
                save_npz(folder / (n + ".npz"), {j: f[j] for j in f.files if j != "encoding"})
            copyfile(signals / n / "sets.json.gz", folder / (n + ".json.gz"))
            for method, ids in read(picks / n / "chosen.json.gz").items():
                name = label + "_" + method
                if name in task["arms"]:
                    applied = ids[:quota]
                    if len(set(applied)) != quota or min(applied) < 0 or max(applied) >= len(rows):
                        raise ValueError("invalid quota")
                    selected[name] = [j + len(bank) for j in applied]
            bank.extend(rows)
            results[label] = dict(
                selected=len(rows),
                available=evidence["available"],
                discovery_cpu=evidence["cpu"],
                scan_cpu=answers["cpu"],
                scanned=answers["counts"],
                certificate_cpu=proof["cpu"],
                proofs=proof["proofs"],
                checker=checkplan["checker"],
                first_rejections=proof["rejected"],
                features_cpu=features["cpu"],
                selection_cpu=choice["cpu"],
                admission=checksum(picks / n / "receipt.json"),
                scan=checksum(scan / n / "receipt.json"),
            )
        if set(selected) != set(task["arms"]):
            raise ValueError("different arms")
        inheritance(g, a.ancestor, n, [Derivation.read(d) for d in prior], bank, task["committed"])
        write(out / "banks" / (n + ".json.gz"), dict(prior=prior, bank=bank))
        write(out / "admit" / (n + ".json"), selected)
        systems[n] = dict(
            base=g.info["sha"],
            counts=len(bank),
            channels=results,
            prior=len(prior),
            distinct=len({v["tag"] for v in bank}),
            choices=key(selected),
        )
    files = {p.relative_to(out).as_posix(): checksum(p) for p in sorted(out.rglob("*")) if p.is_file()}
    ref = dict(
        systems=systems,
        experiment=task,
        generation=targets,
        admission=dict(config=algorithm),
        observation=dict(prior=probe["config"]["prior"]),
        version=3,
        discovery=discovery,
        channels=stages,
        ancestor=discovery["lock"],
        teacher=checksum(a.teacher / "lock.json"),
        files=files,
    )
    for n in SYSTEMS:
        rows = read(out / "banks" / (n + ".json.gz"))["bank"]
        ds = [Derivation.read(x["derivation"]) for x in rows]
        check_channels(load_base(a.root, n), n, out, ref, rows, ds)
    write(out / "lock.json", ref)
    if load_lock(out) != ref:
        raise ValueError("damaged lock")
    print(checksum(out / "lock.json"), len(files), "files")


def main():
    p = ArgumentParser(description=__doc__)
    for name in ("out", "work", "config", "generate"):
        p.add_argument(name, type=Path)
    p.add_argument("--ancestor", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--teacher", type=Path, default=HERE / "evidence/successor")
    p.add_argument("--root", type=Path, default=PREV)
    assemble(p.parse_args())
