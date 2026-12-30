"""Accept only the policy update, never the control arm, on synthetic development."""

import argparse
from pathlib import Path

from .audit import verify_ledger, comparison
from .core import Arena
from .records import guard, checksum, read, write


def select(a):
    sources = [a.parent, a.update] + ([a.control] if a.control else [])
    guard(*sources, a.base, a.library, a.panel, a.solve, a.out)
    lib = Arena(a.base, a.library)
    records, info = verify_ledger(lib, a.panel / "questions.jsonl.gz", a.solve)
    if (info["limit"], info["work"]) != (24, 16000):
        raise ValueError("unexpected development resource")
    ids = [d.name for d in sources]
    states = []
    for d in sources:
        state = read(d / "run.json")
        if not checksum(d / "best.pt") == state["best"]["sha256"] == info["checks"][d.name]:
            raise ValueError("different policy")
        states.append(state)
    if not all(x["parent"] == states[0]["best"] for x in states[1:]):
        raise ValueError("control and adaptation must begin at the same exact weights")
    scores = {n: sum(r["won"] for r in records[n].values()) for n in ids}
    accepted = scores[ids[1]] > scores[ids[0]]
    action = ids[1] if accepted else ids[0]
    audit = read(a.panel / "audit.json")
    report = dict(
        selected=action,
        accepted=accepted,
        solved=scores,
        development=info["queries"],
        checks=info["checks"],
        control=ids[2] if a.control else None,
        policy=ids[1],
        parent=ids[0],
        initial=states[0]["initial"],
        library=lib.base,
        certificate=info["certificate"],
    )
    report["paired"] = {
        n: comparison(records, audit, list(audit), [ids[1]], [n]) for n in ids if n != ids[1]
    }
    write(a.out, report)
    print(action, scores, report["paired"][ids[0]], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("base", "library", "parent", "update", "control", "panel", "solve", "out"):
        p.add_argument(field, type=Path, **({"nargs": "?"} if field == "control" else {}))
    select(p.parse_args())
