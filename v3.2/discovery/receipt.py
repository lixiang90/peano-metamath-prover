"""Rebuild an actual delayed-use example and rerun its rule withdrawal."""

import argparse
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory

from .chronicle import agenda_for, checked_blocks, extend
from .core import Arena, Claim
from .delayed import load_events
from .horizon import label
from .records import EXE, guard, load, write, checksum
from .revisit import solve_task
from .sieve import visible


def select_example(path, rounds):
    candidates = []
    logged = {
        (r["g"], r["hidden"], r["target"]): r
        for r in load(path / "without.jsonl.gz")
        if r["cited"] and not r["steps"] and r["lag"] == 2
    }
    for g in rounds:
        for r in g["records"]:
            if not r["mature"] or r["returns"][0].get("cited"):
                continue
            score = r["returns"][1].get("needed", 0)
            if not score:
                continue
            j = g["generation"] + 2
            group = rounds[j - 1]
            for row in group["records"]:
                k = j, label(r), row["id"]
                if k in logged and label(row) in group["kept"]:
                    candidates.append(((score, len(row["steps"]), k), r, row, logged[k]))
    if not candidates:
        raise ValueError("no silent first generation with a later critical adoption")
    return max(candidates, key=lambda item: item[0])


def run(a):
    guard(a.base, a.initial, a.events, a.out, EXE)
    a.out.mkdir(parents=True, exist_ok=False)
    rounds = load_events(a.events)
    (count, _, (j, n, k)), origin, target, logged = select_example(a.events, rounds)
    lib = Arena(a.base, a.initial)
    with TemporaryDirectory(dir=a.out) as tmp:
        for g in rounds[: j - 1]:
            if lib.base != g["parent"]:
                raise ValueError("unexpected original snapshot")
            by_name = {label(r): r for r in g["records"] if r["admitted"]}
            blocks = checked_blocks(
                lib, ((t, Claim.read(by_name[t]["q"]), by_name[t]["steps"]) for t in g["kept"])
            )
            file = Path(tmp) / f"epoch{g['generation']}.mm"
            if extend(lib, file, blocks, g["kept"]):
                lib = Arena(a.base, file)
            if g["output"] != lib.base:
                raise ValueError("changed admission")
        agenda = agenda_for(lib)
        if n not in lib.rules:
            raise ValueError("candidate was not available")
        replay = solve_task(agenda, target)
        if list(replay["steps"]) != target["steps"] or n not in replay["steps"]:
            raise ValueError("could not reconstruct the original citation")
        masked = visible(lib, set(lib.labels) - {n})
        alt = solve_task(agenda_for(masked, agenda.tools.maps), target, allow_missing=True)
        if alt["steps"] or alt["trials"] != logged["trials"]:
            raise ValueError("withdrawal has changed")
        q = Claim.read(target["q"])
        blocks = checked_blocks(lib, [(label(target), q, replay["steps"])])
        file = Path(tmp) / "delayed.mm"
        status = extend(lib, file, blocks, [label(target)])
        dest = a.out / "delayed.mm.gz"
        dest.write_bytes(gzip.compress(file.read_bytes(), mtime=0))
        info = dict(
            world=a.events.name,
            origin=checksum(a.initial),
            certificate=status,
            compressed=checksum(dest),
            parent=lib.base,
            config=target["config"],
            introduced=j - 2,
            used=j,
            rule=n,
            theorem=origin["q"],
            introduced_steps=len(origin["steps"]),
            returns=origin["returns"],
            target_label=label(target),
            target=q.public(),
            steps=len(replay["steps"]),
            uses=replay["steps"].count(n),
            with_trials=replay["trials"],
            without_trials=alt["trials"],
            without_solved=False,
            exposure_source=checksum(a.events / "events.jsonl.gz"),
        )
        write(a.out / "delayed.json", info)
        print(
            Claim.read(origin["q"]).describe(),
            q.describe(),
            info["without_trials"],
            status["proofs"],
            dest.stat().st_size,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("base", "initial", "events", "out"):
        p.add_argument(k, type=Path)
    run(p.parse_args())
