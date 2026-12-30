"""Repeat a fixed proposal, proof, verification, and selection loop.

The default protocol reproduces the six-generation experiment. Each stage
has its own input allow-list. No goals, tactic labels or validation answers
appear in the configuration.
"""

import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys

from .core import Claim
from .official import confirmed
from .prune import parse
from .records import EXE, check_time, checksum, guard, load, read, write


def screening(a, index):
    if getattr(a, "quotas", None) is None:
        return ["--limit", 12]
    if len(a.quotas) != a.generations:
        raise ValueError("supply one nonnegative quota per generation")
    return ["--limit", a.quotas[index], "--lottery", 10_000_000 + a.seed + index + 1]


def plan(a):
    previous = a.initial
    for i in range(a.generations):
        sample = a.out / f"batch{i + 1}"
        shelf = a.out / f"shelf{i + 1}"
        options = [
            "--seed",
            a.seed + i * a.graphs,
            "--graphs",
            a.graphs,
            "--samples",
            a.samples,
            "--limit",
            a.limit,
            "--workers",
            a.workers,
            "--cap",
            a.cap,
            "--rounds",
            a.rounds,
            "--flat",
            "--width",
            a.width,
            "--bridges",
            a.bridges,
            "--extend",
            a.extend,
        ]
        steps = [
            ["behavior", a.base, previous, sample, *options],
            ["shards", previous, sample / "found.mm", "--max-bytes", 3900000, "--exe", a.exe],
            [
                "sieve",
                a.base,
                previous,
                sample,
                shelf,
                "--cap",
                26,
                "--rounds",
                3,
                *screening(a, i),
            ],
            ["official", shelf / "snapshot.mm", "--exe", a.exe],
        ]
        yield i + 1, sample, shelf, previous, steps
        previous = shelf / "snapshot.mm"


def command(fields):
    module, *args = fields
    return [sys.executable, "-u", "-m", "discovery." + module, *map(str, args)]


def run(a):
    a.out.mkdir(parents=True, exist_ok=False)
    write(a.out / "plan.json", [[command(step) for step in group] for *_, group in plan(a)])
    for i, sample, shelf, previous, steps in plan(a):
        for step in steps:
            check_time(a.out)
            subprocess.run(command(step), check=True)
    audit(a)


def audit(a):
    guard(a.base, a.initial, a.out)
    previous = confirmed(a.initial)
    parent = a.initial.read_bytes()
    all_info = {}
    reports = []
    counts = Counter()
    for i, sample, shelf, source, steps in plan(a):
        check_time(a.out)
        sample_meta = read(sample / "summary.json")
        state = read(shelf / "summary.json")
        if (
            sample_meta["library"] != previous["sha256"]
            or state["parent"] != previous["sha256"]
            or state["source"] != confirmed(sample / "found.mm")["sha256"]
            or sample_meta["certificate"]["sha256"] != state["source"]
            or sample_meta["ledger"] != checksum(sample / "ledger.jsonl.gz")
            or sample_meta["selected"] != checksum(sample / "selected.jsonl.gz")
        ):
            raise ValueError("unverified transitions")
        opts = dict(
            seed=a.seed + (i - 1) * a.graphs,
            samples=a.samples,
            graphs=a.graphs,
            flat=True,
            limit=a.limit,
            cap=a.cap,
            rounds=a.rounds,
            ground=9,
            variables=3,
            probes=26,
            width=a.width,
            alphabet=3,
            fanout=8,
            preference="walk",
        )
        if (
            sample_meta.get("bridges", 0) != a.bridges
            or sample_meta.get("extend", 0) != a.extend
            or any(sample_meta.get(k) != v for k, v in opts.items())
            or (state["cap"], state["rounds"], state["limit"]) != (26, 3, screening(a, i - 1)[1])
        ):
            raise ValueError("algorithm or budget changed")
        next_file = shelf / "snapshot.mm"
        saved = confirmed(next_file)
        current = next_file.read_bytes()
        if saved["sha256"] != state["sha"]:
            raise ValueError("updated shelf")
        blocks, _ = parse(parent, (sample / "found.mm").read_bytes())
        if current != parent + b"".join(blocks[n] for n in state["kept"]):
            raise ValueError("unexpected or rewritten proofs")
        rows = {r["label"]: r for r in load(sample / "selected.jsonl.gz")}
        if rows.keys() != state["reasons"].keys():
            raise ValueError("some candidates bypassed screening")
        if a.quotas is not None:
            from .sieve import lottery

            seed = screening(a, i - 1)[3]
            expected = lottery(rows, state["limit"], seed)
            if state.get("lottery") != seed or sorted(expected) != sorted(state["kept"]):
                raise ValueError("changed lottery")
        elif "lottery" in state:
            raise ValueError("unexpected random selection")
        fresh = {}
        used = Counter()
        for label in state["kept"]:
            r = rows[label]
            q = Claim.read(r["q"])
            if (
                label in all_info
                or q.identity() != r["id"]
                or q.facts
                or state["reasons"][label]["decision"] != "kept"
            ):
                raise ValueError("untracked discovery")
            actual = blocks[label].split(b" $= ", 1)[1].split(b" $.", 1)[0].decode("ascii").split()
            calls = Counter(k for k in r["steps"] if k in all_info)
            if calls != Counter(k for k in actual if k in all_info):
                raise ValueError("claims of reuse disagree with certificate")
            used.update(calls)
            chain = 1 + max((all_info[k]["depth"] for k in calls), default=0)
            fresh[label] = dict(
                generation=i,
                depth=chain,
                earlier=calls,
                q=r["q"],
                steps=len(r["steps"]),
                seed=r["seed"],
                index=r["index"],
            )
        all_info.update(fresh)
        stats = sample_meta["stats"]
        counts.update(stats)
        record = dict(
            generation=i,
            input=previous["sha256"],
            output=saved["sha256"],
            attempted=a.graphs * a.samples,
            exposed=sample_meta["n"],
            stats=stats,
            screened=state["stats"],
            kept=state["kept"],
            uses=used,
            proofs=saved["proofs"],
        )
        reports.append(record)
        previous = saved
        parent = current
        print(i, sample_meta["n"], stats, len(fresh), sum(used.values()), flush=True)
    report = dict(
        rounds=reports,
        retained=all_info,
        counts=counts,
        total=len(all_info),
        depth=max((v["depth"] for v in all_info.values()), default=0),
    )
    write(a.out / "lineage.json", report)
    print("retained", len(all_info), "depth", report["depth"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["run", "plan", "audit"])
    for k in ("base", "initial", "out"):
        p.add_argument(k, type=Path)
    for k, v in dict(
        generations=6,
        seed=3356000,
        graphs=3,
        workers=3,
        samples=25000,
        limit=96,
        cap=32,
        rounds=4,
        extend=0,
        width=9,
        bridges=0,
    ).items():
        p.add_argument("--" + k, type=int, default=v)
    p.add_argument("--exe", type=Path, default=EXE)
    p.add_argument("--quotas", type=int, nargs="+", help="random selection control")
    a = p.parse_args()
    if a.mode == "run":
        run(a)
    elif a.mode == "audit":
        audit(a)
    else:
        import json

        print(json.dumps([[[str(x) for x in fields] for fields in steps] for *_, steps in plan(a)]))


if __name__ == "__main__":
    main()
