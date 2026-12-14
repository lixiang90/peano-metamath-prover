"""Independent, randomly ordered proof-composition stress test and training shards."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from random import Random

from metamath_generator.token_mm import TokenDatabase
from v3.bridges.search import setup
from v3.extraction.diversity import goal_key
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.reuse.assets import checksum, records, write
from v3.reuse.certify import Certificates

from .calculus import Library, with_dummies
from .compose import Composer, Target, raw_statement
from .data import historical, public, summarize
from .generate import source
from .verify import verify


@lru_cache(maxsize=2)
def prepare(folder):
    db, parser, index = setup(folder, "expanded")
    return db, parser, Library(index), source(folder)[2]


def range_for(panel):
    return {
        "medium": (5, 8),
        "long": (9, 12),
        "mixed": (3, 11),
        "stretch": (13, 16),
        "extreme": (17, 20),
        "curriculum": (8, 16),
        "far": (21, 24),
        "further": (25, 28),
        "compact": (13, 20),
    }[panel]


def make(job):
    root, out, seed, family, n, mode = job
    folder = root / "warm" / family
    db, parser, lib, one = prepare(folder)
    rng = Random(f"compose/{seed}/{family}")
    composer = Composer(lib, rng)
    seen = set()
    cert = Certificates(db)
    rows = []
    hidden = set()
    while len(rows) < n:
        if composer.stats["trials"] > n * 80:
            raise ValueError("low sampling yield")
        panel = {
            "eval": "medium" if len(rows) < n // 2 else "long",
            "train": "mixed",
            "stress": "stretch" if len(rows) < n // 2 else "extreme",
            "hard": "curriculum",
            "frontier": "far" if len(rows) < n // 2 else "further",
            "compact": "compact",
        }[mode]
        lo, hi = range_for(panel)
        depth = rng.randint(lo, hi)
        compact = mode in ("frontier", "compact")
        limit = 56 if compact else 40 if mode in ("stress", "hard") else 24
        plan = (
            Target(
                depth,
                limit,
                8,
                max_tokens=244 if compact else 224,
                max_variables=31,
                close_sides=True,
                compact=compact,
            )
            if limit > 24
            else Target(depth, limit, rng.choice([5, 6, 7, 8, 8, 8]))
        )
        found = composer.draw(plan, parser, one, seen)
        if not found:
            continue
        q, p, (actions, height, middle) = found
        if height > hi or height < lo:
            continue
        if len(actions) < 4 or q["depth"] != height:
            continue
        if mode in ("eval", "stress", "frontier") and not q["branches"]:
            continue
        raw = raw_statement(q["observation"])
        if public_key(raw) != q["id"]:
            raise ValueError("changed public variables")
        key = cert.submit(with_dummies(p.target, actions), actions, db.rules)
        q.update(
            family=family,
            panel=panel,
            arm="compose",
            seed=seed,
            label="reuse_" + key,
            goal_shape=goal_key(raw),
            steps_used=len(actions),
            eligible=True,
        )
        rows.append(q)
        hidden.update(middle)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "programs.mm"
    path.write_text(
        "\n".join([db.source.isolated_source(), *cert.fragments.values(), ""]),
        encoding="utf-8",
        newline="\n",
    )
    replay = TokenDatabase.from_file(path)
    if any(public_key(replay.assertions[q["label"]]) != q["id"] for q in rows):
        raise ValueError("changed theorem after export")
    write(out / "rows.jsonl", rows)
    stats = {
        "seed": seed,
        "family": family,
        "stats": composer.stats,
        "formulas": len(hidden),
        "sha256": checksum(path),
        "rows": checksum(out / "rows.jsonl"),
        **summarize(rows),
    }
    save(out / "generated.json", stats)
    return out


def checked(out, status, exe):
    stats = read(out / "generated.json")
    result = read(out / "verified.json")
    if (status and status != checksum(out / "verified.json")) or (
        result["generated"] != checksum(out / "generated.json")
        or result["official"]["verifier"] != exe
        or not result["official"]["logs"][-1][2]
        or any(
            checksum(out / file) != digest
            for file, digest, _ in result["official"]["logs"]
        )
        or stats["rows"] != checksum(out / "rows.jsonl")
        or stats["sha256"] != checksum(out / "programs.mm")
        or stats["sha256"] != result["official"]["sha256"]
    ):
        raise ValueError("changed long-tree source")
    return stats


def generate(a):
    folder = a.root / a.out
    folder.mkdir(exist_ok=True, parents=True)
    plan = {
        "start": a.start,
        "count": a.count,
        "n": a.size,
        "mode": a.mode,
        "verifier": checksum(a.metamath),
        "source": checksum(a.root / "warm/plan.json"),
    }
    if a.mode in ("frontier", "compact"):
        plan["compact"] = True
    if (folder / "plan.json").exists() and read(folder / "plan.json") != plan:
        raise ValueError("use a new folder")
    save(folder / "plan.json", plan)
    if plan["verifier"] != read(a.root / "warm/plan.json")["verifier"]:
        raise ValueError("different Metamath version")
    jobs = []
    header = {}
    for seed in range(a.start, a.start + a.count):
        for family in ("pa", "k2"):
            out = folder / family / str(seed)
            if (out / "verified.json").exists():
                checked(out, None, plan["verifier"])
                header[out.relative_to(folder).as_posix()] = checksum(
                    out / "verified.json"
                )
            else:
                jobs.append((a.root, out, seed, family, a.size, a.mode))
    with ProcessPoolExecutor(a.workers) as pool:
        for i, out in enumerate(pool.map(make, jobs), 1):
            check = verify(out / "programs.mm", a.metamath)
            save(
                out / "verified.json",
                {"generated": checksum(out / "generated.json"), "official": check},
            )
            stats = checked(out, None, plan["verifier"])
            header[out.relative_to(folder).as_posix()] = checksum(out / "verified.json")
            if i % 4 == 0 or i == len(jobs):
                print(
                    folder,
                    i,
                    len(jobs),
                    len(header) * a.size,
                    stats["stats"],
                    flush=True,
                )
    save(
        folder / "manifest.json",
        {"plan": checksum(folder / "plan.json"), "parts": dict(sorted(header.items()))},
    )


def assemble(root, out, role, previous, take=None):
    src = root / out
    plan = read(src / "plan.json")
    restricted = plan["mode"] in ("train", "hard", "compact")
    if restricted and not {"composedDev", "composedTest"} <= set(previous):
        raise ValueError("long training must also exclude long evaluation panels")
    if plan["mode"] == "hard" and not {"stressDev", "stressTest"} <= set(previous):
        raise ValueError("must block the extrapolation panels")
    manifest_path = src / "manifest.json"
    if take is not None:
        if not restricted or not 0 < take <= plan["count"]:
            raise ValueError("only training shards may be sampled by a fixed prefix")
        plan["count"] = take
        manifest_path = src / f"first-{take}.json"
    expected = {
        f"{f}/{s}"
        for f in ("pa", "k2")
        for s in range(plan["start"], plan["start"] + plan["count"])
    }
    if take is not None and not manifest_path.exists():
        save(
            manifest_path,
            {
                "plan": checksum(src / "plan.json"),
                "parts": {
                    name: checksum(src / name / "verified.json")
                    for name in sorted(expected)
                },
            },
        )
    manifest = read(manifest_path)
    if (
        manifest["plan"] != checksum(src / "plan.json")
        or set(manifest["parts"]) != expected
        or plan["source"] != checksum(root / "warm/plan.json")
    ):
        raise ValueError("wrong proof collection")
    data = root / "data"
    block = historical()
    if plan["mode"] in ("compact", "frontier"):
        from .context import excluded

        if not plan.get("compact"):
            raise ValueError("expected compact generation")
        if restricted and not {
            "stressDev",
            "stressTest",
            "frontierDev",
            "frontierTest",
        } <= set(previous):
            raise ValueError("exclude all stress and frontier panels")

        if not {
            "bulk",
            "composeTrain",
            "composeMore",
            "composeHard",
            "contextual",
        } <= set(previous):
            raise ValueError("must exclude all earlier training sources")
        block.update(excluded(data))
    if not {"warm", "pilot", "validation", "test"} <= set(previous):
        raise ValueError("must exclude previous panels")
    for k in previous:
        with (data / (k + ".jsonl")).open(encoding="utf-8") as stream:
            import json

            block.update(json.loads(line)["key"] for line in stream)
    before = len(block)
    rows = []
    seen = 0
    for path, cert in manifest["parts"].items():
        stats = checked(src / path, cert, plan["verifier"])
        if stats["n"] != plan["n"]:
            raise ValueError("missing questions")
        for q in records(src / path / "rows.jsonl"):
            seen += 1
            if q["key"] in block:
                continue
            block.add(q["key"])
            rows.append(q)
    dst = data / (role + ".jsonl")
    if dst.exists():
        raise ValueError("do not overwrite a split")
    write(dst, rows)
    public_file = data / (role + ".public.jsonl")
    meta = {
        "sha256": checksum(dst),
        "generated": seen,
        "generation": checksum(manifest_path),
        "previous": previous,
        "blocked": before,
        **summarize(rows),
    }
    if not restricted:
        write(public_file, map(public, rows))
        meta["public"] = checksum(public_file)
    save(data / (role + ".json"), meta)
    print(role, meta, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out")
    p.add_argument("--start", type=int)
    p.add_argument("--count", type=int)
    p.add_argument("--size", type=int, default=32)
    p.add_argument(
        "--mode",
        choices=["eval", "train", "stress", "hard", "frontier", "compact"],
        default="eval",
    )
    p.add_argument("--workers", type=int, default=5)
    p.add_argument("--metamath", type=Path)
    p.add_argument("--assemble")
    p.add_argument("--take", type=int)
    p.add_argument(
        "--previous", nargs="+", default=["warm", "pilot", "validation", "test"]
    )
    a = p.parse_args()
    if a.assemble:
        assemble(a.root, a.out, a.assemble, a.previous, a.take)
    else:
        if (
            not a.start
            or not a.count
            or not a.metamath
            or min(a.count, a.size, a.workers) < 1
        ):
            p.error("need seed, positive sizes and official verifier")
        generate(a)
