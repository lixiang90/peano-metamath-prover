"""Replay whole sampled trajectories, including every reported verifier retry.

Independent of a run's completion flag: recompute random choices, all subset
searches, proofs and digest from the committed seed and extracted axioms.
"""

from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory

from .decks import Design
from .ingest import verify
from .intervention import collect, proof_set
from .ledger import EXE, atomic, checksum, key, read, stop, write
from .study import basis, grammar, parallel, validate_receipt


def checked(packet, folder, name, official=True, keep=False):
    """Persist rejected certificates. Never accept a changed byte or an unresolved error.

    The regular path takes a single clean official check plus the token
    checker. On disagreement, independently replay using the small verifier
    and require a streak of three clean official processes. Abort if the
    disagreement persists. Rejected attempts are retained for audit.
    """
    folder.mkdir(exist_ok=True, parents=True)
    prefix = "" if name == "observed" else name + "."
    note = folder / (prefix + "rejected.json")
    with TemporaryDirectory(dir=folder) as temp:
        path = (folder if keep else Path(temp)) / (name + ".mm")
        if not note.exists():
            try:
                return packet.certify(path, official)
            except ValueError as error:
                if not official or not path.with_suffix(".log").is_file():
                    raise
                sha = checksum(path)
                atomic(note.with_suffix(".log"), path.with_suffix(".log").read_bytes())
                write(note, dict(error=str(error), sha=sha))
        if not official:
            raise ValueError("cannot downgrade a failed verification")
        from .narrow import verify as stack_check

        expected = read(note)["sha"]
        receipt = packet.certify(path, False)
        if receipt["sha"] != expected:
            raise ValueError("changed replay bytes")
        raw = path.read_bytes()
        evidence = folder / ("review-" + name)
        evidence.mkdir(exist_ok=True)
        file = evidence / (name + ".mm")
        if file.exists() and checksum(file) != expected:
            raise ValueError("rejected artifact changed")
        atomic(file, raw)
        extra = stack_check(raw.decode("utf8").split())
        if extra["proofs"] != packet.n:
            raise ValueError("stack disagreement")
        consecutive = []
        seq = len(list(evidence.glob("trial-*.log")))
        for pos in range(seq, seq + 6):
            stop()
            if checksum(file) != expected:
                raise ValueError("input changed")
            log = evidence / f"trial-{pos}.log"
            try:
                result = verify(file)
            except ValueError:
                atomic(log, file.with_suffix(".log").read_bytes())
                if checksum(file) != expected:
                    raise ValueError("failed on different bytes")
                consecutive.clear()
                continue
            atomic(log, file.with_suffix(".log").read_bytes())
            if (
                result["sha"] != expected
                or result["proofs"] != packet.n
                or result["axioms"] != extra["axioms"]
            ):
                raise ValueError("recheck inconsistency")
            consecutive.append(result)
            if len(consecutive) == 3:
                write(
                    folder / (prefix + "repeated.json"),
                    dict(repeats=consecutive, independent=extra) if name == "observed" else consecutive,
                )
                return result
        raise ValueError("unresolved verifier disagreement")


def audit_one(args):
    root, run, out, task = args
    stop(out)
    n, s = task["name"], task["seed"]
    work = out / n / str(s)
    meta = validate_receipt(run, task, True)
    theory = basis(root, n)
    g = grammar(theory)
    if task["base"] != g.info["sha"]:
        raise ValueError("different base")
    from .feedback import reference

    data, _ = collect(g, s, Design(**task["config"]), reference(root, task))
    source = run / n / str(s)
    stored = read(source / "episode.json.gz")
    if key(stored) != key(data):
        raise ValueError("random generation or search drifted")
    packet = proof_set(data, g, theory)
    proof = checked(packet, work, "replay", keep=True)
    for k in ("sha", "proofs", "axioms", "verifier"):
        if proof[k] != meta["check"][k]:
            raise ValueError("certificate changed: " + k)
    if (source / "rejected.json").exists():
        old = read(source / "rejected.json")
        repeats = read(source / "repeated.json")["repeats"]
        if (
            len(repeats) < 2
            or old["sha"] != proof["sha"]
            or any(t["sha"] != proof["sha"] or t["proofs"] != packet.n for t in repeats)
        ):
            raise ValueError("recheck trail incomplete")
    write(
        work / "audit.json",
        dict(
            seed=s,
            system=n,
            sha=key(data),
            check=proof,
            receipt=checksum(source / "receipt.json"),
            retry=(source / "rejected.json").exists(),
        ),
    )
    return n, s, packet.n


def audit(a):
    if a.stride < 1:
        raise ValueError("stride")
    program = read(a.run / "plan.json")
    if not program["official"]:
        raise ValueError("only official runs")
    cases = set()
    for entry in a.also:
        name, seed = entry.split("/")
        cases.add((name, int(seed)))
    seeds = sorted({task["seed"] for task in program["jobs"]})
    picked = set(seeds[:: a.stride])
    cases.update((f.parent.parent.name, int(f.parent.name)) for f in a.run.glob("*/*/rejected.json"))
    jobs = [
        task
        for task in program["jobs"]
        if task["seed"] in picked or (task["name"], task["seed"]) in cases
    ]
    if not cases <= {(j["name"], j["seed"]) for j in jobs}:
        raise ValueError("missing anomaly")
    from .feedback import dependencies

    roots = {basis(a.root, j["name"]) for j in jobs} | dependencies(a.root, jobs)
    todo = [(a.root, a.run, a.out, j) for j in jobs]
    parallel(audit_one, todo, a.workers, [a.run, a.out, EXE, *roots])
    info = [read(a.out / j["name"] / str(j["seed"]) / "audit.json") for j in jobs]
    write(
        a.out / "audit.json",
        dict(plan=checksum(a.run / "plan.json"), stride=a.stride, also=a.also, records=info),
    )
    print(
        "rechecked",
        len(info),
        "trajectories,",
        sum(row["check"]["proofs"] for row in info),
        "proofs, including",
        len(cases),
        "requested or rejected packets",
    )


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for n in ("root", "run", "out"):
        p.add_argument(n, type=Path)
    p.add_argument("--also", nargs="*", default=[])
    p.add_argument("--stride", type=int, default=128)
    p.add_argument("--workers", type=int, default=2)
    audit(p.parse_args())
