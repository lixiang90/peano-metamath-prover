"""Build and verify the algebraic steps for normalizing finite differences."""

import argparse
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum, write
from v3.rewrites.audit import approved
from v3.rewrites.examples import T
from v3.rewrites.generate import public
from v3.rewrites.terms import Question
from .rows import equations


def problems():
    a, b, c, d = map(T, "abcd")
    previous = equations()
    out = {
        k: previous[k]
        for k in (
            "collect",
            "swap",
            "spread",
            "plus",
            "times",
            "assoc",
            "scale",
            "merge",
            "top",
            "edge",
        )
    }
    for name, left, right in [
        ("mul_assoc", (a * b) * c, a * (b * c)),
        ("mul_step", (a * b + c) * d, a * (b * d) + c * d),
    ]:
        out[name] = Question("equal", str(left), str(right))
    if len({q.key() for q in out.values()}) != len(out):
        raise ValueError("repeated local goal")
    return out


def publish(root):
    path = root / "data/difference.public.jsonl"
    if path.exists():
        raise ValueError("existing public data")
    rows = problems()
    write(path, map(public, rows.values()))
    save(
        root / "data/difference.json",
        dict(
            split="illustrations", n=len(rows), labels=list(rows), public=checksum(path)
        ),
    )


def record(root, run, dest):
    folder = root / "runs" / run
    plan = read(folder / "plan.json")
    if plan["split"] != "difference" or plan["public"] != checksum(
        root / "data/difference.public.jsonl"
    ):
        raise ValueError("different illustration")
    rows = approved(folder)
    lemmas = {}
    for (name, q), r in zip(problems().items(), rows, strict=True):
        move = r["results"]["parts"]
        if (
            not move.get("proof")
            or q.key() != r["id"]
            or len(move["path"]) > move["expanded"]
            or move["expanded"] > plan["budget"]
        ):
            raise ValueError("unproven local goal: " + name)
        q.replay(move["path"])
        lemmas[name] = dict(
            public=public(q),
            path=move["path"],
            proof=move["proof"],
            expanded=move["expanded"],
        )
    if (
        plan["weights"]
        != read(Path(__file__).parent.parent / "rewrites/selection.json")["main"][
            "selection"
        ]["sha256"]
    ):
        raise ValueError("must use the selected original checkpoint")
    save(dest, dict(plan=plan, checked=read(folder / "verified.json"), lemmas=lemmas))
    print({name: len(r["path"]) for name, r in lemmas.items()})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--run")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    if a.run:
        record(a.root, a.run, a.out)
    else:
        publish(a.root)
