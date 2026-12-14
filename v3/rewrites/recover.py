"""Isolate specific over-limit abstraction proposals in a sealed control.

Run the same hand.job on the same public data. If and only if an abstract
distributive rewrite is checked to grow past the term limit, record no proof
and conservatively charge the full budget. Keep every other result. Publish
the failed IDs too, for an upper bound giving this control every such question.
No exceptions from a different method or an invalid algebraic step are ignored.
"""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter
import argparse
import re

from v3.scale.trial import jobs, load_lock, validate_plan, fingerprint
from v3.generic.study import save
from v3.reuse.assets import checksum, write
from .generate import load
from .hand import job
from .terms import advance


def overflow(message, limit):
    match = re.fullmatch(r"illegal rewrite (\d+) in ([a-p+*]+)", message)
    if not match:
        return None
    code, term = int(match[1]), match[2]
    if code % 10 not in (6, 8) or len(term) > limit:
        return None
    new_size = len(advance(term, code, 2 * limit + 1))
    if new_size <= limit:
        return None
    return dict(code=code, before=len(term), after=new_size, term=term)


def controlled(args):
    row, methods, cap, limit = args
    out = {}
    for name in methods:
        start = perf_counter()
        try:
            result = job((row, [name], cap, limit))["results"][name]
        except ValueError as exc:
            if name != "abstract" or not (detail := overflow(str(exc), limit)):
                raise
            result = dict(
                path=None,
                overflow=detail,
                expanded=cap,
                edges=cap,
                us=round(1e6 * (perf_counter() - start)),
            )
        out[name] = result
    return dict(id=row["id"], results=out)


def recover(root, lockfile, name, workers):
    lock = load_lock(root, lockfile)
    spec = lock["spec"]
    (desc,) = [x for x in jobs(spec) if x["name"] == name]
    if (
        spec["track"] != "rewrites"
        or desc["kind"] != "hand"
        or "abstract" not in desc["methods"]
    ):
        raise ValueError("expected a sealed abstraction control")
    folder = root / "runs" / name
    folder.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise FileExistsError("requires an empty output directory")
    split, methods, cap = desc["split"], desc["methods"], desc["cap"]
    rows = load(root / "data", split, visible=True)
    start = perf_counter()
    with ProcessPoolExecutor(workers) as pool:
        args = ((r, methods, cap, 95) for r in rows)
        answers = list(pool.map(controlled, args, chunksize=8))
    issues = {
        r["id"]: a["overflow"]
        for r in answers
        if "overflow" in (a := r["results"]["abstract"])
    }
    write(folder / "predictions.jsonl", answers)
    save(
        folder / "plan.json",
        dict(
            split=split,
            methods=methods,
            budget=cap,
            limit=95,
            workers=workers,
            seconds=perf_counter() - start,
            public=checksum(root / "data" / (split + ".public.jsonl")),
            predictions=checksum(folder / "predictions.jsonl"),
            recovery=fingerprint(Path(__file__)),
            overflow=issues,
        ),
    )
    validate_plan(root, lock, desc)
    print(name, len(answers), "verified overflow cases", len(issues))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("lock", type=Path)
    p.add_argument("name")
    p.add_argument("--workers", type=int, default=5)
    a = p.parse_args()
    recover(a.root, a.lock, a.name, a.workers)
