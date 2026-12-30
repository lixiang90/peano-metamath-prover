"""Recover base-action skeletons of all training witnesses and successful searches.

A skeleton preserves primitive rule identities and ordered proof edges. Every
open assumption is written as -1. This deliberately identifies versions with
different variable names, arguments or even repeated uses of an assumption.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from .decks import restore
from .experiment import cohort
from .ledger import checksum, key, read, stop, write
from .lineage import LibraryCost
from .proof import Derivation
from .study import basis, grammar, manifest, parallel, validate_receipt
from .terms import Clause


def skeleton(path):
    return tuple(max(i, -1) for i in path)


def flat_paths(g, data):
    for r, batches in zip(restore(data["trace"]), data["outcomes"], strict=True):
        before = LibraryCost(g, r["history"])
        for item in r["pool"]:
            yield before, item
        chosen = [r["pool"][i] for i in r["chosen"]]
        for w, results in zip(r["windows"], batches, strict=True):
            macro = LibraryCost(g, r["history"] + w["common"] + chosen)
            for item in w["common"]:
                yield macro, item
            for (_, item), obs in zip(w["batch"], results, strict=True):
                yield macro, item
                for path in obs["paths"]:
                    yield macro, Derivation(item.q, tuple(path))


def extract(args):
    a, n, design = args
    g = grammar(basis(a.root, n))
    counts = Counter()
    patterns = Counter()
    exposed = set()
    for archive in a.earlier:
        registry = read(archive / "complete.json")
        if registry["plan"] != checksum(archive / "plan.json"):
            raise ValueError("changed sources")
        before = counts["all"]
        for t in read(archive / "plan.json")["jobs"]:
            if t["name"] != n:
                continue
            stop(a.out)
            s = str(t["seed"])
            file = archive / n / s
            if registry["systems"][n]["receipts"][s] != checksum(file / "receipt.json"):
                raise ValueError("training receipt mismatch")
            validate_receipt(archive, t, True)
            data = read(file / "episode.json.gz")
            if g.info["sha"] != data["base"]:
                raise ValueError("wrong system")
            for db, item in flat_paths(g, data):
                counts["all"] += 1
                if not any(i >= db.start for i in item.path):
                    p = item.path
                elif db.compute(item).calls > a.max_calls:
                    counts["exceeded"] += 1
                    continue
                else:
                    p = db.unfold(item, a.max_calls).path
                patterns[skeleton(p)] += 1
        if counts["all"] - before != registry["systems"][n]["proofs"]:
            raise ValueError("incomplete proof history")
    counts["distinct"] = len(patterns)
    panel = a.open_panel
    plan = read(panel / "plan.json")["systems"][n]
    if plan["config"]["partition"] != "train":
        raise ValueError("wrong cohort")
    opened = Counter()
    for t, receipt in cohort(a.open_run, "search"):
        if t["name"] != n:
            continue
        if "verifier" not in receipt["check"]:
            raise ValueError("unverified")
        s = str(t["seed"])
        source = panel / "public" / n / (s + ".json.gz")
        if checksum(source) != t["job"]["public"]:
            raise ValueError("different questions")
        public = read(source)
        archive = read(a.open_run / n / s / "answers.json.gz")
        for arm, spec in t["plan"]["arms"].items():
            if spec["using"] != "base":
                raise ValueError("expected primitive proofs")
            for q, ((path, *_), _) in zip(public, archive["results"][arm], strict=True):
                if not path:
                    continue
                opened[skeleton(path)] += 1
                exposed.add(Clause.read(q))
    counts["open"] = sum(opened.values())
    counts["additional"] = len(opened.keys() - patterns.keys())
    merged = patterns.keys() | opened.keys()
    items = [[t, patterns[t], opened[t]] for t in sorted(merged)]
    folder = a.out / n
    write(folder / "patterns.json.gz", items)
    write(folder / "open.json.gz", [q.public() for q in sorted(exposed, key=lambda x: x.exact())])
    write(
        folder / "inventory.json",
        dict(
            design=key(design),
            counts=counts,
            proofs=checksum(folder / "patterns.json.gz"),
            fresh=checksum(folder / "open.json.gz"),
        ),
    )
    return n, len(items), counts["all"], counts["exceeded"]


def run(a):
    names = list(read(a.open_panel / "plan.json")["systems"])
    design = dict(
        sources=[checksum(e / "complete.json") for e in a.earlier],
        panel=checksum(a.open_panel / "complete.json"),
        output=checksum(a.open_run / "complete.json"),
        max_calls=a.max_calls,
    )
    manifest(a.out, design)
    jobs = [(a, n, design) for n in names if not (a.out / n / "inventory.json").exists()]
    if len(jobs) != len(names) and not a.resume:
        raise ValueError("already exists")
    paths = [
        *a.earlier,
        a.open_panel / "public",
        a.open_panel / "plan.json",
        a.open_run,
        a.out,
        *(basis(a.root, n) for n in names),
    ]
    parallel(extract, jobs, a.workers, paths)
    total = Counter()
    complete = {}
    for n in names:
        folder = a.out / n
        note = read(folder / "inventory.json")
        if (
            note["design"] != key(design)
            or note["proofs"] != checksum(folder / "patterns.json.gz")
            or note["fresh"] != checksum(folder / "open.json.gz")
        ):
            raise ValueError("different inventory")
        total.update(note["counts"])
        complete[n] = checksum(folder / "inventory.json")
    write(
        a.out / "complete.json", dict(systems=complete, totals=total, plan=checksum(a.out / "plan.json"))
    )
    print(dict(total))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "open_panel", "open_run", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--earlier", nargs="+", type=Path, required=True)
    p.add_argument("--max-calls", type=int, default=256)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--resume", action="store_true")
    run(p.parse_args())
