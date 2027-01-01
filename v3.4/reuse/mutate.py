"""Typed edits of public parent statements, before any witness or solver is observed."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from random import Random

from evolution.ledger import checksum, key, read, seed_of, stop, write
from evolution.terms import kind, normalize

from .common import (
    bases,
    cli,
    declare,
    finish,
    load_base,
    origins,
    parallel,
    pending,
    questions,
    require,
    seal,
    surface,
)
from .generate import manifest_paths, validate


def nodes(t, prefix):
    yield prefix, t
    if isinstance(t, tuple):
        for i in range(1, len(t)):
            yield from nodes(t[i], (*prefix, i))


def revise(t, prefix, replacements):
    if prefix in replacements:
        return replacements[prefix]
    if isinstance(t, int):
        return t
    return (t[0], *(revise(t[i], (*prefix, i), replacements) for i in range(1, len(t))))


def sites(g, q):
    return [
        (path, t, kind(t, q.sorts, g.outputs))
        for i, expr in enumerate(q.expressions)
        for path, t in nodes(expr, (i,))
        if isinstance(t, int) or g.forms[t[0]].label is not None
    ]


def edit(q, points, action, rng):
    sorts = q.sorts
    if action == "drop":
        if not q.premises:
            return None
        j = rng.randrange(len(q.premises))
        return normalize(q.goal, q.premises[:j] + q.premises[j + 1 :], sorts, q.dv)[0]
    replacements = {}
    if action == "abstract":
        options = [(t, s) for _, t, s in points if isinstance(t, tuple)]
        if not options:
            return None
        t, s = rng.choice(options)
        replacements = {addr: len(sorts) for addr, u, _ in points if t == u}
        sorts = (*sorts, s)
    elif action == "unlink":
        counts = Counter(t for _, t, _ in points if isinstance(t, int))
        options = [(p, s) for p, t, s in points if isinstance(t, int) and counts[t] > 1]
        if not options:
            return None
        p, s = rng.choice(options)
        replacements[p] = len(sorts)
        sorts = (*sorts, s)
    elif action in ("swap", "graft"):
        if len(points) < 2:
            return None
        p, t, s = rng.choice(points)
        others = [
            (r, u)
            for r, u, k in points
            if s == k and u != t and (action == "graft" or (r[: len(p)] != p and p[: len(r)] != r))
        ]
        if not others:
            return None
        r, u = rng.choice(others)
        replacements[p] = u
        if action == "swap":
            replacements[r] = t
    else:
        raise ValueError("unsupported edit")
    goal, *premises = [revise(t, (i,), replacements) for i, t in enumerate(q.expressions)]
    return normalize(goal, tuple(premises), sorts, q.dv)[0]


def propose(g, q, cfg, rng):
    points = sites(g, q)
    types = cfg["modes"].copy()
    for j in range(cfg["edit_trials"]):
        if not j % len(types):
            rng.shuffle(types)
        action = types[j % len(types)]
        item = edit(q, points, action, rng)
        if item is not None and item.words() <= cfg["max_words"] and item.tag() != q.tag():
            g.validate(item)
            yield action, item


def modify(job):
    a, n, plan, files, tags = job
    folder = a.out / n
    cfg = plan["config"]
    g = load_base(a.root, n)
    if plan["origins"][n] != g.info["sha"]:
        raise ValueError("changed grammar")
    if checksum(a.parents / "public" / n / "questions.json.gz") != plan["parents"][n]:
        raise ValueError("changed parents")
    excluded = set()
    for path in files:
        if checksum(path) not in plan["excluded"]:
            raise ValueError("missing exclusion")
        excluded.update(read(path))
    banned = set()
    for path in tags:
        if checksum(path) not in plan["prior"][n]:
            raise ValueError("missing prior")
        banned.update(read(path)["statements"])
    qs = questions(a.parents / "public", n)
    edits = []
    stats = Counter()
    for i, q in enumerate(qs):
        if not i % 128:
            stop(a.out)
        rng = Random(seed_of("typed_changes", cfg["stage"], n, cfg["seed"], i))
        for mode, claim in propose(g, q, cfg, rng):
            sign = surface(g, claim)
            if sign in excluded or claim.tag() in banned:
                stats["duplicate"] += 1
                continue
            excluded.add(sign)
            edits.append((i, mode, claim.public(), sign))
            stats[mode] += 1
            break
        else:
            stats["skipped"] += 1
    write(folder / "edits.json.gz", edits)
    write(folder / "surface.json.gz", [v[3] for v in edits])
    seal(
        folder,
        dict(
            system=n,
            plan=key(plan),
            base=g.info["sha"],
            parents=len(qs),
            proposed=len(edits),
            counts=stats,
        ),
        ["edits.json.gz", "surface.json.gz"],
    )
    return n, len(qs), len(edits)


def main():
    p = cli(ArgumentParser(description=__doc__))
    p.add_argument("parents", type=Path)
    for opt in ("exclude", "catalog", "tags"):
        p.add_argument("--" + opt, type=Path, nargs="*", default=[])
    a = p.parse_args()
    cfg = read(a.config)
    spec = read(a.parents / "plan.json")["config"]
    if spec["stage"] != cfg["parents"] or spec["batches"] != cfg["batches"]:
        raise ValueError("unexpected parents")
    files = []
    for d in [a.parents, *a.exclude]:
        files.extend(manifest_paths(d, read(d / "plan.json")["origins"]))
    for src in a.catalog:
        for n in read(src / "complete.json")["systems"]:
            require(src, n)
            files.append(src / n / "surface.json.gz")
    local = {n: [src / n / "public.json.gz" for src in a.tags] for n in a.systems}
    plan = dict(
        config=cfg,
        origins=origins(a),
        parents={n: validate(a.parents, n, False)["questions.json.gz"] for n in a.systems},
        excluded=[checksum(f) for f in files],
        prior={n: [checksum(p) for p in batch] for n, batch in local.items()},
    )
    declare(a.out, plan)
    jobs = [(a, n, plan, files, local[n]) for n in a.systems if pending(a.out, n, a.resume)]
    paths = [
        *bases(a),
        a.out,
        a.parents / "public",
        *files,
        *(x for batch in local.values() for x in batch),
    ]
    parallel(modify, jobs, paths, a.workers)
    finish(a.out, a.systems)
