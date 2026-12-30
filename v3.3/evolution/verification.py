"""Consolidate the original retry logs and independently recheck their exact bytes.

Run this phase serially after finishing generation. An earlier checker error is
never erased or counted as a successful check. The one historical event whose
temporary file expired can only be tied to its regenerated file.
"""

from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from pathlib import Path

from .examine import certify_answers
from .explore import materialize
from .ingest import verify
from .intervention import proof_set
from .ledger import atomic, checksum, read, stop, write
from .narrow import verify as tokens
from .proof import Derivation, Packet
from .study import basis, grammar
from .terms import Clause


@lru_cache(maxsize=8)
def select(root):
    return {(row["name"], str(row["seed"])): row["plan"] for row in read(root / "plan.json")["jobs"]}


def recover(root, folder, note, orig):
    local = folder / ("review-" + orig[:-3]) / orig
    if local.exists():
        return local.read_bytes()
    if (folder / orig).exists():
        return (folder / orig).read_bytes()
    family, n, s = folder.relative_to(root).parts
    base = basis(root, n)
    g = grammar(base)
    if orig == "observed.mm":
        packet = proof_set(read(folder / "episode.json.gz"), g, base)
    elif orig == "commit.mm":
        plan = select(root / family)[n, s]
        packet = Packet(base, g)
        for method in plan["methods"]:
            materialize(read(folder / (method + ".json.gz")), packet)
    elif orig == "answers.mm":
        tag = family.removesuffix("Search")
        plan = select(root / family)[n, s]
        objects = read(root / (tag + "Growth") / n / s / "libraries.json.gz")
        libs = {k: [Derivation.read(x) for x in v] for k, v in objects.items()}
        libs["base"] = []
        goals = [Clause.read(x) for x in read(root / (tag + "Panel") / "public" / n / (s + ".json.gz"))]
        record = read(folder / "answers.json.gz")
        packet, labels = certify_answers(g, base, plan, libs, goals, record["results"])
        if labels != record["labels"]:
            raise ValueError("wrong answer order")
    else:
        raise ValueError(f"missing original proof for {note}")
    return b"".join(packet.parts)


def compare(checks, sha):
    if not checks or any(q["sha"] != sha for q in checks):
        raise ValueError("changed proof text")
    if len({(v["proofs"], v["axioms"], v["verifier"]) for v in checks}) != 1:
        raise ValueError("inconsistent checks")


def inspect(root, file):
    folder = file.parent
    label = folder.relative_to(root).as_posix()
    note = read(file)
    repeats = read(file.with_name(file.name.replace("rejected", "repeated")))
    if isinstance(repeats, dict):
        repeats = repeats["repeats"]
    if len(repeats) < 2:
        raise ValueError("missing retry evidence")
    record = next(
        (folder / k for k in ("receipt.json", "audit.json", "panel.json") if (folder / k).exists()), None
    )
    if record is not None:
        final = read(record)["check"]
    elif file.name.startswith("learn."):
        final = read(folder / "commit.json")["early"]["check"]
    elif file.name.startswith("training."):
        final = read(folder / "commit.json")["training"]
    elif file.name.startswith("future."):
        info = read(folder / "result.json")
        final = info.get("late", info)["check"]
    else:
        raise ValueError("unknown record for " + str(file))
    compare([*repeats, final], note["sha"])
    log = file.with_suffix(".log")
    raw = log.read_bytes()
    where = raw.find(b"?")
    headline = (
        raw[where : where + 140].decode("utf8", "replace").splitlines()[0]
        if where >= 0
        else "checker exit"
    )
    info = dict(
        path=label,
        initial=checksum(log),
        message=headline,
        sha=note["sha"],
        proofs=final["proofs"],
        successes=len(repeats),
        original_available=True,
    )
    return info, final, recover(root, folder, file.name, final["file"])


def recovered(root):
    # First historical event. The rejected file is no longer available.
    folder = root / "inspect" / "fit"
    rows = read(folder / "checks.json")
    result = read(root / "fit/hol/420074/receipt.json")["check"]
    compare([*rows, result], result["sha"])
    return (
        dict(
            path="fit/hol/420074",
            initial=None,
            sha=result["sha"],
            original_available=False,
            message="temporary file expired, re-generated from same seed",
            successes=len(rows),
            proofs=result["proofs"],
        ),
        result,
        (folder / "hol420074.mm").read_bytes(),
    )


def evidence(a):
    files = [f for f in sorted(a.root.rglob("*rejected.json")) if not f.is_relative_to(a.out)]
    for f in files:
        yield inspect(a.root, f)
    if (a.root / "inspect/fit/checks.json").is_file():
        yield recovered(a.root)


def run(a):
    results = []
    counts = Counter()
    for row, original, proof in evidence(a):
        stop(a.out)
        dest = a.out / row["path"] / original["file"]
        if dest.exists() and checksum(dest) != row["sha"]:
            raise ValueError("different packet")
        atomic(dest, proof)
        if checksum(dest) != row["sha"]:
            raise ValueError("nonidentical replay " + row["path"])
        replay = tokens(proof.decode("utf8").split())
        if any(replay[k] != original[k] for k in ("proofs", "axioms")):
            raise ValueError("token checker disagrees")
        if a.official:
            checked = dest.with_suffix(".verified.json")
            if a.resume and checked.exists():
                receipt = read(checked)
                if checksum(dest.with_suffix(".log")) != receipt["log"]:
                    raise ValueError("edited verification log")
            else:
                try:
                    receipt = verify(dest)
                except ValueError:
                    atomic(dest.with_suffix(".failed.log"), dest.with_suffix(".log").read_bytes())
                    raise
            compare([receipt, original], row["sha"])
            row["serial"] = receipt["log"]
            row["serial_errors"] = len(list(dest.parent.glob("*.failed.log")))
        counts[row["path"].split("/")[0]] += 1
        results.append(row)
        if not len(results) % 10:
            print(len(results), row["path"])
    write(a.out / "report.json", dict(official=a.official, counts=counts, records=results))
    print(len(results), "checked", dict(counts))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--official", action="store_true")
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
