"""Compare action counts on the same solved statements, before and after library growth."""

from argparse import ArgumentParser
from pathlib import Path
from statistics import median
from zipfile import ZipFile
import gzip
import json

from .records import checksum, read, write


def summarize(archive, panel, primary):
    def meta(name):
        return json.loads(archive.read(name))

    def records(name):
        with archive.open(name) as file, gzip.GzipFile(fileobj=file) as body:
            for line in body:
                yield json.loads(line)

    groups = meta(panel + "Check.json")["panels"]["libraries"]
    baseline = None
    tables = {}
    for name in groups:
        cases = {row["id"]: row["steps"] for row in records(panel + "Run/" + name + ".jsonl.gz")}
        if name == "initial":
            baseline = cases
            continue
        if not baseline or cases.keys() != baseline.keys():
            raise ValueError("unaligned rows")
        library = archive if name + "/lineage.json" in archive.namelist() else primary
        history = json.loads(library.read(name + "/lineage.json"))
        size = {}
        gross = 0
        structural = 0
        # Unfold only the new closed statements between the two arms.
        for j, stage in enumerate(history["rounds"], 1):
            with (
                library.open(f"{name}/batch{j}/selected.jsonl.gz") as f,
                gzip.GzipFile(fileobj=f) as src,
            ):
                docs = [json.loads(line) for line in src]
            structural += sum(len(v["steps"]) for v in docs)
            for row in docs:
                if row["label"] not in stage["kept"]:
                    continue
                if row["q"][1]:
                    raise ValueError("unexpected open judgment")
                gross += len(row["steps"])
                size[row["label"]] = sum(size.get(n, 1) for n in row["steps"])
        if size.keys() != history["retained"].keys():
            raise ValueError("missed rules")
        old = []
        new = []
        unfolded = 0
        for k, steps in cases.items():
            if steps and baseline[k]:
                old.append(len(baseline[k]))
                new.append(len(steps))
                unfolded += sum(size.get(n, 1) for n in steps)
        tables[name] = dict(
            common=len(old),
            before=sum(old),
            after=sum(new),
            unfolded=unfolded,
            median_before=median(old),
            median_after=median(new),
            shorter=sum(i > j for i, j in zip(old, new, strict=True)),
            longer=sum(i < j for i, j in zip(old, new, strict=True)),
            one_copy_of_retained=gross,
            all_structural_candidates=structural,
        )
    return tables


def run(study, supplement, out):
    for f in (study, supplement):
        if checksum(f) != read(f.with_suffix(".json"))["sha256"]:
            raise ValueError("altered source")
    with ZipFile(study) as original, ZipFile(supplement) as other:
        results = {n: summarize(original, n, original) for n in ("joint", "scale")}
        results.update({n: summarize(other, n, original) for n in ("paired", "renew")})
    write(out, dict(study=checksum(study), control=checksum(supplement), tables=results))
    print(results["paired"]["corrected"])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for n in ("study", "supplement", "out"):
        p.add_argument(n, type=Path)
    a = p.parse_args()
    run(a.study, a.supplement, a.out)
