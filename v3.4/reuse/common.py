"""Boundaries between experiments. Digests bind data, seeds and theory interfaces."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path
from time import perf_counter

from evolution.ingest import select_checker_lock
from evolution.ledger import ROOT, checksum, key, read, stop, write
from evolution.lineage import LibraryCost
from evolution.proof import Derivation, replay
from evolution.study import basis, grammar, manifest
from evolution.terms import Clause, normalize

PREV = ROOT / "v3.3" / "evidence"
SYSTEMS = ("pa", "trim-pa", "hol", "trim-hol", "ql", "nf", "set", "iset")
HERE = ROOT / "v3.4"


def load_base(root, name):
    return grammar(basis(root, name))


def raw(g):
    return [r.statement for r in g.blueprints]


def old_book(root, name):
    return root / "library" / (name + ".json.gz")


def historical(g, root, name, which="large"):
    path = old_book(root, name)
    if not path.is_file():
        return []
    records = [Derivation.read(x) for x in read(path)[which]]
    cost = LibraryCost(g, records)
    result = []
    for entry in records:
        flat = cost.unfold(entry)
        replay(g, g.blueprints, flat)
        result.append(flat)
    return result


def check(path, expected):
    digest = checksum(path)
    if digest != expected:
        raise ValueError(f"checksum mismatch: {path}")
    return path


def checked(folder, file, note):
    return read(check(folder / file, note[file]))


def seal(folder, info, files):
    hashes = {k: checksum(folder / k) for k in files}
    if hashes.keys() & info.keys():
        raise ValueError("reserved filename")
    write(folder / "receipt.json", {**info, **hashes})


def declare(out, plan):
    stop(out)
    manifest(out, plan)
    return key(plan)


def receipt(folder, name):
    packet = folder / name
    plan = read(folder / "plan.json")
    info = read(packet / "receipt.json")
    if info["plan"] != key(plan) or info["system"] != name:
        raise ValueError(f"mixed experiments: {packet}")
    for file, digest in info.items():
        if file.endswith((".gz", ".json", ".npz", ".mm", ".csv")):
            check(packet / file, digest)
    return info


def finish(out, names):
    stop(out)
    summaries = {}
    for name in names:
        receipt(out, name)
        summaries[name] = checksum(out / name / "receipt.json")
    write(out / "complete.json", dict(plan=checksum(out / "plan.json"), systems=summaries))


def require(folder, name):
    meta = read(folder / "complete.json")
    check(folder / "plan.json", meta["plan"])
    check(folder / name / "receipt.json", meta["systems"][name])
    return receipt(folder, name)


def pending(out, name, resume):
    if not (out / name / "receipt.json").exists():
        return True
    if not resume:
        raise FileExistsError(out / name)
    receipt(out, name)
    return False


def isolated(paths, lock):
    """Catch accidental in-repo data reads. This hook is not an OS security boundary."""
    select_checker_lock(lock)
    exact = {Path(p).resolve() for p in paths}
    dirs = tuple(p for p in exact if not p.is_file())
    seen = set()

    def audit(event, args):
        if event != "open" or not isinstance(args[0], (str, bytes)):
            return
        name, mode, flags = args
        if flags & os.O_WRONLY or name in seen:
            return
        text = os.fsdecode(name)
        if text.lower().endswith((".py", ".pyc", ".pyd", ".dll", ".so", ".lib")):
            return
        dest = Path(text).resolve()
        if dest.is_relative_to(ROOT) and dest not in exact:
            if not any(dest.is_relative_to(d) for d in dirs):
                raise PermissionError("undeclared read: " + str(dest))
        seen.add(name)

    sys.addaudithook(audit)


def parallel(fn, jobs, paths, workers):
    if not jobs:
        return []
    ctx = get_context("spawn")
    tic = perf_counter()
    out = []
    with ProcessPoolExecutor(
        max_workers=min(workers, len(jobs)),
        mp_context=ctx,
        initializer=isolated,
        initargs=(tuple(paths), ctx.Lock()),
    ) as pool:
        running = {pool.submit(fn, x): i for i, x in enumerate(jobs)}
        try:
            for j, f in enumerate(as_completed(running), 1):
                r = f.result()
                out.append((running[f], r))
                if j % max(1, min(25, len(jobs) // 12)) == 0 or j == len(jobs):
                    print(f"[{j}/{len(jobs)} {perf_counter() - tic:.1f}s]", str(r)[:240], flush=True)
        except BaseException:
            for other in running:
                other.cancel()
            raise
    return [r for _, r in sorted(out)]


def cli(p, config=True):
    p.add_argument("out", type=Path)
    if config:
        p.add_argument("config", type=Path)
    p.add_argument("--root", type=Path, default=PREV)
    p.add_argument("--systems", nargs="+", default=list(SYSTEMS))
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--resume", action="store_true")
    return p


def bases(a):
    if not a.systems or len(set(a.systems)) != len(a.systems):
        raise ValueError("empty or repeated theories")
    return [basis(a.root, n) for n in a.systems]


def origins(a):
    return {n: checksum(f / "axioms.mm") for n, f in zip(a.systems, bases(a), strict=True)}


@lru_cache(maxsize=16)
def labels(g):
    sorts = tuple(int(key(("sort", s)), 16) for s in g.sorts)
    operators = tuple(
        int(key((sorts[f.sort], [sorts[x] if isinstance(x, int) else x for x in f.rhs])), 16)
        for f in g.forms
    )
    return sorts, operators


def surface(g, q):
    """Cross-theory deduplication only. Include printed constructors, not theory IDs.

    Canonicalize *again* after mapping local constructor and type numbers so reordering
    a library, its hypotheses, or its variables cannot split a public target.
    """
    sorts, ops = labels(g)

    def rec(x):
        return x if isinstance(x, int) else (ops[x[0]], *map(rec, x[1:]))

    form, _ = normalize(rec(q.goal), tuple(map(rec, q.premises)), tuple(sorts[s] for s in q.sorts))
    return key((g.judgment, form.goal, form.premises, form.sorts))


def questions(folder, name):
    return [Clause.read(r) for r in read(folder / name / "questions.json.gz")]


def witnesses(folder, name):
    qs = questions(folder / "public", name)
    paths = read(folder / "hidden" / name / "witnesses.json.gz")
    return [Derivation(q, tuple(path)) for q, path in zip(qs, paths, strict=True)]
