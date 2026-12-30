"""Offline allocation study. A separate process exposes only public questions."""

from collections import Counter
from pathlib import Path
import argparse

from .core import Arena, Game
from .evaluate import panel, Model
from .official import confirmed
from .produce import one
from .promise import score
from .records import check_time, guard, checksum, read, write, dump, load


def publish(a):
    guard(a.initial, *a.dirs, a.out)
    a.out.mkdir(parents=True, exist_ok=False)
    batches = {}
    for folder in a.dirs:
        report = read(folder / "lineage.json")
        old = confirmed(a.initial)["sha256"]
        for i, row in enumerate(report["rounds"], 1):
            if row["input"] != old:
                raise ValueError("unrecognized ancestor")
            old = row["output"]
            source = folder / f"batch{i}" / "ledger.jsonl.gz"
            if checksum(source) != read(source.parent / "summary.json")["ledger"]:
                raise ValueError("modified batch")
            name = f"{folder.name}-{i}"
            target = a.out / (name + ".jsonl.gz")
            dump(target, ({"id": r["id"], "q": r["q"]} for r in load(source)))
            batches[name] = dict(
                group=folder.name, round=i, library=row["input"], public=checksum(target)
            )
    write(a.out / "index.json", batches)


def annotate(a):
    info = read(a.public / "index.json")

    def src(row):
        i = row["round"]
        return a.initial if i == 1 else a.root / row["group"] / f"shelf{i - 1}" / "snapshot.mm"

    for name, row in info.items():
        if (
            name != f"{row['group']}-{row['round']}"
            or not row["group"].isidentifier()
            or type(row["round"]) is not int
            or row["round"] < 1
        ):
            raise ValueError("unexpected name")
    guard(a.base, a.initial, a.model, a.public, a.out, *(src(row) for row in info.values()))
    a.out.mkdir(parents=True, exist_ok=False)
    last = None
    for name, row in sorted(info.items(), key=lambda x: x[1]["round"]):
        check_time()
        current = src(row)
        path = a.public / (name + ".jsonl.gz")
        if last != row["library"]:
            lib = Arena(a.base, current)
            if lib.base != row["library"]:
                raise ValueError("unknown snapshot")
            model = Model(lib, a.model, a.device)
            last = lib.base
        if checksum(path) != row["public"]:
            raise ValueError("modified input")
        entries = [(k, q) for k, q in panel(path) if not one(Game(lib, q))]
        numbers = score(model, lib, entries)
        dump(a.out / (name + ".jsonl.gz"), numbers)
        print(name, len(numbers), flush=True)
    write(
        a.out / "index.json",
        dict(
            public=checksum(a.public / "index.json"),
            model=checksum(a.model),
            batches={n: checksum(a.out / (n + ".jsonl.gz")) for n in info},
        ),
    )


def analyze(a):
    guard(a.public, a.ratings, a.out, *a.dirs)
    meta = read(a.ratings / "index.json")
    index = read(a.public / "index.json")
    if meta["public"] != checksum(a.public / "index.json"):
        raise ValueError("misaligned inputs")
    result = {}
    for folder in a.dirs:
        line = read(folder / "lineage.json")
        reuse = {n for row in line["retained"].values() for n in row["earlier"]}
        totals = {}
        seen = set()
        batches = []
        for i, row in enumerate(line["rounds"], 1):
            key = f"{folder.name}-{i}"
            ratings = a.ratings / (key + ".jsonl.gz")
            if checksum(ratings) != meta["batches"][key] or row["input"] != index[key]["library"]:
                raise ValueError("misaligned ratings")
            batch = folder / f"batch{i}"
            archive = batch / "ledger.jsonl.gz"
            if (
                confirmed(batch / "found.mm")["sha256"]
                != read(batch / "summary.json")["certificate"]["sha256"]
            ):
                raise ValueError("missing evidence")
            scores = {r["id"]: r for r in load(ratings)}
            records = {r["id"]: r for r in load(archive)}
            keys = {k for k, r in records.items() if r["trials"][-1]["mode"] != "direct"}
            if scores.keys() != keys:
                raise ValueError("unknown proposal")
            # Count each question only on first exposure in each trajectory.
            ids = sorted(keys - seen)
            seen.update(records)
            size = len(ids) // 5

            def stat(choices):
                s = Counter(n=len(choices))
                for k in choices:
                    name = "closed." + k
                    t = records[k]["trials"][-1]
                    s["proved"] += bool(t["steps"])
                    s["structural"] += t["mode"] == "structural"
                    s["kept"] += name in row["kept"]
                    s["later_used"] += name in row["kept"] and name in reuse
                return s

            table = {"all": stat(ids)}
            table["uniform"] = (
                {k: v * size / len(ids) for k, v in table["all"].items()} if ids else {}
            )
            for field in ("benefit", "confidence", "length", "actions"):
                sign = 1 if field == "actions" else -1
                choices = sorted(ids, key=lambda k: (sign * scores[k][field], k))[:size]
                table[field] = stat(choices)
            for n, t in table.items():
                totals.setdefault(n, Counter()).update(t)
            batches.append(table)
        result[folder.name] = dict(totals=totals, batches=batches)
        print(
            folder.name,
            {
                n: tuple(round(t.get(k, 0), 1) for k in ("proved", "kept", "later_used"))
                for n, t in totals.items()
            },
            flush=True,
        )
    write(a.out, dict(meta=meta, results=result))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(required=True)
    for name, fn, fields in (
        ("publish", publish, "initial out"),
        ("annotate", annotate, "base initial root public model out"),
        ("analyze", analyze, "public ratings out"),
    ):
        s = subs.add_parser(name)
        s.set_defaults(run=fn)
        for field in fields.split():
            s.add_argument(field, type=Path)
        if name != "annotate":
            s.add_argument("--dirs", nargs="+", type=Path, required=True)
        else:
            s.add_argument("--device", default="cuda")
    args = p.parse_args()
    args.run(args)
