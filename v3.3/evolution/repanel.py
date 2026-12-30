"""Re-run blind search from the published questions and weights.

Workers may read questions and inference inputs only. The parent compares
the answer vector with the reference archive after the workers exit.
"""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from .examine import certify_answers, measure
from .experiment import network
from .harness import Decisions
from .ledger import EXE, checksum, read, stop, write
from .lineage import LibraryCost
from .match import Table
from .narrow import verify
from .open_head import load_head
from .proof import Derivation
from .search import Budget
from .strict_eval import complete
from .study import basis, parallel
from .terms import Clause
from .triage import order
from .validation import checked

PLANS = Path(__file__).resolve().parents[1] / "plans"
DEFAULT = {
    "fair": ("fair-search", ["s_frequency", "s_policy"]),
    "testOpen": ("open-search", ["freqwide", "policywide"]),
    "stress": ("stress-search", ["f14", "f32", "p14", "p32"]),
}


def rank_queries(root, n, space, model, qs, layout):
    table = Table(space.g)
    head = load_head(root / "openHeads", n, checksum(root / "core" / n / "model.json"))
    rows = {}
    offset = 0
    for seed, count in layout:
        batch = qs[offset : offset + count]
        row = order(space, model, table, batch, seed, 2, head)
        for name, indices in row["ranking"].items():
            rows.setdefault(name, []).extend(offset + i for i in indices[: row["quota"]])
        offset += count
    if offset != len(qs):
        raise ValueError("unexpected questions")
    return rows


def worker(job):
    a, n, plan = job
    dest = a.out / n
    base = basis(a.root, n)
    sp, net, _, _ = network(a.root, a.root / "core", n, False)
    public = a.root / "benchmarks" / a.panel
    batches = read(public / "batches.json")[n]
    qs = [Clause.read(row) for row in read(public / (n + ".json.gz"))]
    if len(qs) != sum(c for s, c in batches):
        raise ValueError("batch size mismatch")
    for q in qs:
        sp.g.validate(q)
    tags = {x.tag() for x in qs}
    if len(tags) != len(qs):
        raise ValueError("duplicate public question")
    book = read(a.root / "library" / (n + ".json.gz"))
    libs = {"base": []}
    budget = Budget(**plan["budget"])
    settings = Decisions(**plan["decisions"])
    choices = {}
    if a.panel == "testOpen":
        choices = rank_queries(a.root, n, sp, net, qs, batches)
        write(dest / "ranking.json.gz", choices)
        committed = checksum(dest / "ranking.json.gz")
    answers = {}
    summary = {}
    for arm, spec in plan["arms"].items():
        stop(a.out)
        label = spec["using"]
        if label not in libs:
            libs[label] = [Derivation.read(v) for v in book[label]]
        active = libs[label]
        if tags & {x.q.tag() for x in active}:
            raise ValueError("library contains goal")
        rows, _ = measure(sp, net, active, qs, spec, budget, settings)
        answers[arm] = rows
        summary[arm] = dict(
            n=len(qs),
            solved=sum(bool(r[0]) for r, _ in rows),
            expanded=sum(r[1] for r, _ in rows),
            tested=sum(r[2] for r, _ in rows),
        )
        if choices:
            cost = LibraryCost(sp.g, active)
            if checksum(dest / "ranking.json.gz") != committed:
                raise ValueError("changed selection")
            strict = [int(complete(sp.g, cost, q, r[0])) for q, (r, _) in zip(qs, rows, strict=True)]
            summary[arm]["complete"] = sum(strict)
            for mode, indices in choices.items():
                summary[arm + "_" + mode] = dict(
                    n=len(indices), complete=sum(strict[j] for j in indices)
                )
    packet, labels = certify_answers(sp.g, base, plan, libs, qs, answers)
    check = checked(packet, dest, "answers", a.official, keep=a.keep)
    independent = verify(b"".join(packet.parts).decode("utf8").split())
    if independent["proofs"] != packet.n:
        raise ValueError("incorrect certificate")
    write(dest / "answers.json.gz", dict(answers=answers, labels=labels))
    write(
        dest / "receipt.json",
        dict(
            check=check,
            counts=summary,
            digest=checksum(dest / "answers.json.gz"),
            public=checksum(public / (n + ".json.gz")),
        ),
    )
    return n, len(qs), packet.n


def compare(a, plan):
    ref = a.root / "results"
    archive = read(ref / (a.panel + "Summary.json.gz"))
    collections = read(ref / "openStrict.json.gz")["systems"] if a.panel == "testOpen" else {}
    totals = {}
    metadata = {}
    for n in a.systems:
        receipt = read(a.out / n / "receipt.json")
        source = a.out / n / "answers.json.gz"
        if checksum(source) != receipt["digest"]:
            raise ValueError("changed answers")
        answers = read(source)["answers"]
        original = sorted((x for x in archive["samples"] if x["name"] == n), key=lambda x: x["seed"])
        for method in plan["arms"]:
            if plan["arms"][method] != archive["arms"][method]:
                raise ValueError("changed configuration")
            j = archive["field_order"].index(method)
            codes = [int(bool(r[0])) for r, m in answers[method]]
            matches = [s["results"][j] for row in original for s in row["samples"]]
            if codes != matches:
                raise ValueError("changed per-goal result " + n + " " + method)
        for label, record in receipt["counts"].items():
            table = collections[n] if collections else archive["systems"]["all"][n]
            if any(table[label][k] != v for k, v in record.items()):
                raise ValueError(f"different costs or strict count {n} {label}")
            totals.setdefault(label, Counter()).update(record)
        metadata[n] = receipt
    write(a.out / "comparison.json", dict(checked=metadata, totals=totals, panel=a.panel))
    for label, values in totals.items():
        print(label, dict(values))


def run(a):
    name, default = DEFAULT[a.panel]
    plan = read(PLANS / (name + ".json"))
    plan["arms"] = {arm: plan["arms"][arm] for arm in a.arms or default}
    if {v["using"] for v in plan["arms"].values()} - {"base", "use", "large", "historic"}:
        raise ValueError("code for a library outside the bundle")
    public = a.root / "benchmarks" / a.panel
    groups = read(public / "batches.json")
    if not a.systems:
        a.systems = list(groups)
    if set(a.systems) - set(groups) or len(set(a.systems)) != len(a.systems):
        raise ValueError("invalid system list")
    if a.out.exists() and any(a.out.iterdir()):
        raise ValueError("select an empty output folder")
    parallel(
        worker,
        [(a, n, plan) for n in a.systems],
        a.workers,
        [
            public,
            a.root / "core",
            a.root / "openHeads",
            a.root / "library",
            a.out,
            EXE,
            *(basis(a.root, n) for n in a.systems),
        ],
    )
    compare(a, plan)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("panel", choices=DEFAULT)
    p.add_argument("out", type=Path)
    p.add_argument("--systems", nargs="+")
    p.add_argument("--arms", nargs="+")
    p.add_argument("--official", action="store_true")
    p.add_argument("--keep", action="store_true", help="retain newly verified Metamath files")
    p.add_argument("--workers", type=int, default=4)
    run(p.parse_args())
