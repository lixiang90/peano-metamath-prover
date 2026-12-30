"""Rollback the library on historical retained discoveries, with fixed proposals.

Interventions use exactly the earlier snapshot to emit each proof. Append
the unmodified blocks to the final (monotone) library for a single official
verification run per trajectory. No later moves are available at emission.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from .core import Arena, Claim, emit
from .finite import Agenda
from .interfaces import Tools
from .official import confirmed
from .records import check_time, guard, checksum, dump, read, write
from .revisit import collect, solve_task


def run(a):
    guard(a.base, a.initial, a.track, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    history = read(a.track / "lineage.json")
    counts = Counter()
    ledger = []

    def system(file):
        return Agenda(Tools(Arena(a.base, file)))

    first = system(a.initial)
    earlier = first
    current = first
    blocks = []
    for i, task in enumerate(history["rounds"], 1):
        check_time()
        lib = current.tools.lib
        if lib.base != task["input"]:
            raise ValueError("inconsistent lineage")
        events = {r["id"]: r for r in collect(a.track / f"batch{i}")}
        for lab in task["kept"]:
            check_time()
            key = lab.split(".", 1)[1]
            row = events[key]
            current_proof = solve_task(current, row)
            if list(current_proof["steps"]) != row["path"] or row["library"] != lib.base:
                raise ValueError("could not reproduce the retained derivation")
            original = solve_task(first, row, allow_missing=True) if i > 1 else current_proof
            rollback = solve_task(earlier, row, allow_missing=True) if i > 2 else original
            called = history["retained"][lab]["earlier"]
            newest = set(history["rounds"][i - 2]["kept"]) if i > 1 else set()
            direct = sorted(set(called) & newest)
            result = dict(
                label=lab,
                q=row["q"],
                generation=i,
                earlier=called,
                direct=direct,
                first=original,
                rollback=rollback,
                steps=row["path"],
            )
            ledger.append(result)
            if i == 1:
                counts["initial_discoveries"] += 1
                continue
            counts["later"] += 1
            counts["with_calls"] += bool(called)
            counts["with_latest"] += bool(direct)
            counts["failed_initial"] += not original["steps"]
            counts["failed_rollback"] += not rollback["steps"]
            counts["failed_rollback_called"] += bool(direct) and not rollback["steps"]
            for name, trial, ag in (("first", original, first), ("previous", rollback, earlier)):
                if trial["steps"]:
                    q = Claim.read(row["q"])
                    proof = emit(ag.tools.lib, q, trial["steps"], f"{name}{i}." + key)
                    blocks.append(proof.encode("utf8"))
        earlier = current
        next_file = a.track / f"shelf{i}" / "snapshot.mm"
        if i < len(history["rounds"]):
            current = system(next_file)
    final = confirmed(next_file)
    if final["sha256"] != task["output"]:
        raise ValueError("wrong final library")
    data = next_file.read_bytes() + b"".join(blocks)
    file = a.out / "rollback.mm"
    file.write_bytes(data)
    from metamath_generator.token_mm import TokenDatabase

    if TokenDatabase.from_file(file).verified_proofs != final["proofs"] + len(blocks):
        raise ValueError("invalid supplement")
    archive = a.out / "rollback.jsonl.gz"
    dump(archive, ledger)
    write(
        a.out / "summary.json",
        dict(
            source=checksum(a.track / "lineage.json"),
            counts=counts,
            archive=checksum(archive),
            proofs=len(blocks),
            prefix=final["sha256"],
            sha=checksum(file),
        ),
    )
    print(a.track.name, counts, len(blocks), flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for field in ("base", "initial", "track", "out"):
        p.add_argument(field, type=Path)
    run(p.parse_args())
