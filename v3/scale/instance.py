"""Test whether a proof generalizes to new expressions in place of atomic variables.

Start with an already checked rule tree. Replace a term or formula variable
everywhere, preserving the disjoint-variable restrictions on *all* new
leaves. Sample from the public syntax, never from the reference's actions.
"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import islice
import json
from pathlib import Path
from random import Random

from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records, write
from v3.reuse.certify import Certificates
from v3.rounds.data import public_state

from .calculus import Problem, with_dummies
from .compose import raw_statement
from .data import identity, load, public, summarize
from .long import prepare, checked
from .overlap import TRAIN, familiar
from .permutation import permute
from .verify import verify

SPLITS = {
    "instanceDev": ["composedDev"],
    "instanceTest": ["composedTest"],
    "instanceMixed": ["bulk", "composeTrain", "composeHard", "composeCompact"],
}


def grammar(index):
    table = defaultdict(list)
    for op, (kind, args) in sorted(index.syntax.items()):
        kind, args = index.operators.get(kind, (kind, args))
        if args:
            table[kind].append((op, args))
    return dict(table)


def substitute(obs, target, expression, fresh):
    """One simultaneous substitution. Every new variable must be fresh."""
    types = dict(obs["variable_types"])
    del types[target]
    if set(fresh) & types.keys():
        raise ValueError("not fresh")
    types.update(fresh)
    pairs = set()
    for x, y in obs["disjoints"]:
        for i in fresh if x == target else [x]:
            for j in fresh if y == target else [y]:
                pairs.add(tuple(sorted((i, j))))

    def transform(s):
        return " ".join(expression if x == target else x for x in s.split())

    rewritten = dict(
        goal=transform(obs["goal"]),
        premises=list(map(transform, obs["premises"])),
        disjoints=sorted(pairs),
        variable_types=types,
        proved_intermediates=[],
    )
    return permute(rewritten, list(range(len(obs["premises"]))))


def draw(obs, table, rng, evaluation):
    """Expand a variable of the goal by a small random syntax tree."""
    types = obs["variable_types"]
    atoms = list(
        dict.fromkeys(t for t in obs["goal"].split() if types.get(t) in ("wff", "term"))
    )
    if not atoms:
        return None
    target = rng.choice(atoms)
    leaves = {}
    budget = rng.randint(3, 6) if evaluation else rng.randint(1, 6)

    def expand(kind):
        nonlocal budget
        if kind in table and budget and (not leaves or rng.random() < 0.7):
            options = table[kind]
            # Include uncommon syntax without letting the many high arities dominate.
            if rng.random() < 0.55:
                options = [s for s in options if len(s[1]) <= 2] or options
            op, args = rng.choice(options)
            budget -= 1
            return " ".join([op, *map(expand, args)])
        if kind == "term" and rng.random() < 0.15 and leaves:
            return "0"
        choices = [t for t in leaves if leaves[t] == kind]
        if choices and rng.random() < 0.35:
            return rng.choice(choices)
        name = f"z{len(leaves)}"
        leaves[name] = kind
        return name

    expr = expand(types[target])
    if len(types) + len(leaves) > 32:
        return None
    if evaluation and len(expr.split()) < 4:
        return None
    candidate = substitute(obs, target, expr, leaves)
    length = (
        len(candidate["goal"].split())
        + 2
        + sum(1 + len(x.split()) for x in candidate["premises"])
    )
    if length > 256:
        return None
    return candidate


@lru_cache(maxsize=2)
def setup(folder):
    data, parser, lib, one = prepare(folder)
    return data, parser, lib, one, grammar(one.index)


def expand_batch(job):
    root, folder, family, rows, evaluation = job
    db, parser, lib, one, table = setup(root / "warm" / family)
    cert = Certificates(db)
    stats = Counter()
    results = []
    for row in rows:
        obs = row["observation"]
        rng = Random(f"instances/28719/{row['id']}")
        for _ in range(20 if evaluation else 5):
            new = draw(obs, table, rng, evaluation)
            if new is None:
                stats["no_room"] += 1
                continue
            raw = raw_statement(new)
            if evaluation and one.check(raw):
                stats["one"] += 1
                continue
            key = public_key(raw)
            p = Problem(lib, public_state(new, parser, key))
            solved = p.replay(row["steps"])
            if not solved:
                stats["unfilled"] += 1
                continue
            actions, h, _ = solved
            if evaluation and h != row["depth"]:
                stats["shorter"] += 1
                continue
            proof = cert.submit(with_dummies(p.target, actions), actions, db.rules)
            item = {
                k: row[k]
                for k in (
                    "steps",
                    "depth",
                    "proof_shape",
                    "shape",
                    "family",
                    "arm",
                    "seed",
                    "branches",
                    "panel",
                )
                if k in row
            }
            results.append(
                dict(
                    item,
                    id=key,
                    parent=row["id"],
                    observation=new,
                    key=identity(new),
                    goal_shape=familiar(new["goal"].split(), new["variable_types"]),
                    label="reuse_" + proof,
                    steps_used=len(actions),
                )
            )
            break
        else:
            stats["skipped"] += 1
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "programs.mm"
    path.write_text(
        "\n".join([db.source.isolated_source(), *cert.fragments.values(), ""]),
        encoding="utf-8",
        newline="\n",
    )
    replay = TokenDatabase.from_file(path)
    if any(public_key(replay.assertions[q["label"]]) != q["id"] for q in results):
        raise ValueError("changed theorem after export")
    write(folder / "rows.jsonl", results)
    save(
        folder / "generated.json",
        dict(
            sha256=checksum(path),
            rows=checksum(folder / "rows.jsonl"),
            n=len(results),
            stats=stats,
        ),
    )
    return folder


def stream(folder, name):
    src = folder / f"{name}.jsonl"
    if read(src.with_suffix(".json"))["sha256"] != checksum(src):
        raise ValueError("changed data")
    with src.open("rb") as f:
        for line in f:
            yield json.loads(line)


def equal_sources(src, take):
    """File order can put an entire library first. Set a separate quota for each."""
    if take < 2 or take % 2:
        raise ValueError("expected a positive even sample size")
    for family in ("pa", "k2"):
        count = 0
        for row in src():
            if row["family"] == family:
                yield row
                count += 1
                if count == take // 2:
                    break
        if count < take // 2:
            raise ValueError("insufficient training rows for " + family)


def jobs(a, evaluation):
    for name in SPLITS[a.name]:
        src = stream(a.root / "data", name)
        if not evaluation:
            src = equal_sources(lambda name=name: stream(a.root / "data", name), a.take)
        for i in range(99999):
            rows = list(islice(src, 768))
            if not rows:
                break
            for fam in ("pa", "k2"):
                samples = [q for q in rows if q["family"] == fam]
                if samples:
                    yield (
                        a.root,
                        a.root / "instances" / a.name / name / fam / str(i),
                        fam,
                        samples,
                        evaluation,
                    )


def run(a):
    base = a.root / "data"
    dest = base / (a.name + ".jsonl")
    evaluation = a.name != "instanceMixed"
    exe = checksum(a.metamath)
    if dest.exists() or read(a.root / "warm/plan.json")["verifier"] != exe:
        raise ValueError("already frozen or wrong verifier")
    home = a.root / "instances" / a.name
    home.mkdir(parents=True, exist_ok=True)
    plan = dict(
        name=a.name,
        take=None if evaluation else a.take,
        verifier=exe,
        sources={k: checksum(base / (k + ".jsonl")) for k in SPLITS[a.name]},
    )
    if (home / "plan.json").exists() and read(home / "plan.json") != plan:
        raise ValueError("changed plan")
    save(home / "plan.json", plan)
    checked_parts = {}
    with ProcessPoolExecutor(a.workers) as pool:
        it = jobs(a, evaluation)
        while todo := list(islice(it, 3 * a.workers)):
            fresh = [x for x in todo if not (x[1] / "verified.json").exists()]
            for folder in pool.map(expand_batch, fresh):
                status = verify(folder / "programs.mm", a.metamath)
                save(
                    folder / "verified.json",
                    dict(
                        generated=checksum(folder / "generated.json"), official=status
                    ),
                )
            for _, folder, _, _, _ in todo:
                checked(folder, None, exe)
                checked_parts[folder.relative_to(home).as_posix()] = checksum(
                    folder / "verified.json"
                )
            print(a.name, len(checked_parts), flush=True)
    manifest = home / "manifest.json"
    save(manifest, dict(plan=checksum(home / "plan.json"), parts=checked_parts))
    blocked = set()
    goals = set()
    for name in TRAIN:
        for r in stream(base, name):
            blocked.add(r["key"])
            if evaluation and "goal_shape" in r:
                goals.add(r["goal_shape"])
    for file in sorted(base.glob("*.public.jsonl")):
        for r in load(base, file.name.removesuffix(".public.jsonl"), visible=True):
            blocked.add(identity(r["observation"]))
    if not evaluation:
        for validation in ("instanceDev", "instanceTest"):
            goals.update(r["goal_shape"] for r in load(base, validation))
    rows = []
    counts = Counter()
    for tag, signature in checked_parts.items():
        folder = home / tag
        info = checked(folder, signature, exe)
        counts["skipped"] += info["stats"].get("skipped", 0)
        for r in records(folder / "rows.jsonl"):
            if r["key"] in blocked:
                counts["duplicate"] += 1
            elif r["goal_shape"] in goals:
                counts["shape_block"] += 1
            else:
                blocked.add(r["key"])
                rows.append(r)
    if not rows:
        raise ValueError("no examples")
    write(dest, rows)
    meta = dict(
        **plan,
        **summarize(rows),
        sha256=checksum(dest),
        manifest=checksum(manifest),
        filters=counts,
    )
    if evaluation:
        path = base / (a.name + ".public.jsonl")
        write(path, map(public, rows))
        meta.update(
            public=checksum(path),
            cells=Counter(r["panel"] + "/" + r["family"] for r in rows),
        )
    save(dest.with_suffix(".json"), meta)
    print(meta)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("name", choices=list(SPLITS))
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--take", type=int, default=32768)
    p.add_argument("--workers", type=int, default=7)
    run(p.parse_args())
