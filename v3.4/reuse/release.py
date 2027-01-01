"""Export a compact experiment and check the published proof and effect ledger."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

import numpy as np

from evolution.known import Inventory
from evolution.ledger import checksum, key, read, stop, write
from evolution.match import Table
from evolution.proof import Derivation, replay

from .choose import decide
from .common import HERE, PREV, check, load_base, parallel, questions, require
from .evaluate import labels, provenance, score, summarize
from .evidence import layout
from .lock import inheritance, load_lock
from .panel import load_shelves
from .policy import load
from .profiles import structural
from .tail import bitset
from .value import load_value


def export(a):
    if a.out.exists() and any(a.out.iterdir()):
        raise FileExistsError(a.out)
    lock = load_lock(a.lock)
    src = a.work
    paths = {}
    unanswered = read(src / a.source / "plan.json")["config"].get("unwitnessed", False)
    record = "parents.json.gz" if unanswered else "witnesses.json.gz"

    def add(file, rel):
        target = a.out / rel
        if target.exists():
            raise FileExistsError(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(file, target)
        paths[rel] = checksum(target)

    for name in (a.observed, a.score):
        for file in ("plan.json", "complete.json"):
            add(src / name / file, name + "/" + file)
        for n in lock["systems"]:
            note = require(src / name, n)
            for file in ["receipt.json", *(k for k in note if k.endswith(".gz"))]:
                add(src / name / n / file, f"{name}/{n}/{file}")
    for n in lock["systems"]:
        for side, files in [
            ("public", ["questions.json.gz"]),
            ("hidden", [record, "sampling.json.gz"]),
        ]:
            for file in files:
                add(src / a.source / side / n / file, f"{side}/{n}/{file}")
    add(src / a.score / "totals.json", a.score + "/totals.json")
    for name in [a.observed] if unanswered else [a.source, a.observed]:
        folder = src / (name + "-check")
        if read(folder / "plan.json")["checker"] is None:
            raise ValueError("official verifier missing")
        for n in lock["systems"]:
            require(folder, n)
            for file in ("receipt.json", "proofs.json"):
                add(folder / n / file, f"{name}-check/{n}/{file}")
        for file in ("plan.json", "complete.json"):
            add(folder / file, f"{name}-check/{file}")
    add(src / a.source / "complete.json", "generation/complete.json")
    add(src / a.source / "plan.json", "generation/plan.json")
    add(src / a.physical / "comparison.json", "restart/comparison.json")
    for n in lock["systems"]:
        require(src / a.physical, n)
        add(src / a.physical / n / "receipt.json", f"restart/{n}.json")
    write(
        a.out / "manifest.json",
        dict(
            files=paths,
            training=read(src / "pool" / "plan.json")["training"],
            observed=a.observed,
            score=a.score,
            source=a.source,
            lock=checksum(a.lock / "lock.json"),
        ),
    )
    print("Exported", len(paths), sum((a.out / k).stat().st_size for k in paths))


def choose_again(g, n, root, ref, items, library):
    model = load(root / "core")
    weights = load_value(root / "value", root / "core")
    with np.load(root / "signals" / (n + ".npz"), allow_pickle=False) as f:
        data = {k: f[k] for k in f.files}
    values = structural(g, model, items)
    if not all(np.array_equal(values[k], data[k]) for k in ("info", "fold")):
        raise ValueError("mismatched structural features")
    data["encoding"] = values["encoding"]
    cover = read(root / "signals" / (n + ".json.gz"))
    cfg = ref["admission"]["config"]
    selected, _, _, _ = decide(
        g,
        n,
        items,
        library,
        data,
        weights,
        ref["observation"],
        cfg,
        [bitset(x) for x in cover["strict"]],
    )
    expected = read(root / "admit" / (n + ".json"))
    for label, values in expected.items():
        if selected[label][: len(values)] != values:
            raise ValueError(f"different selected rules: {n} {label}")


def verify_one(job):
    a, n, ref, manifest = job
    stop()
    base = a.out
    g = load_base(a.root, n)
    if g.info["sha"] != ref["systems"][n]["base"]:
        raise ValueError("different axioms")
    observed = base / manifest["observed"]
    scored = base / manifest["score"]
    src = base / "public"
    qs = questions(src, n)
    require(observed, n)
    require(scored, n)
    plan = read(observed / "plan.json")
    if checksum(src / n / "questions.json.gz") != plan["questions"][n]:
        raise ValueError("altered test questions")
    cfg = plan["experiment"]
    old, entries, choices, indices = load_shelves(a.lock, n, cfg["arms"])
    if key([indices, choices]) != plan["indices"][n]:
        raise ValueError("answers correspond to different choices")
    rows = read(a.lock / "banks" / (n + ".json.gz"))["bank"]
    library = [Derivation.read(d["derivation"]) for d in rows]
    if ref.get("ancestor"):
        check(a.ancestor / "lock.json", ref["ancestor"])
        inheritance(g, a.ancestor, n, old, rows, cfg["committed"])
    old_table = Table(g, [d.q for d in old])
    for d in old + library:
        replay(g, g.blueprints, d)
    if any(old_table.direct(d.q) is not None for d in library):
        raise ValueError("one step from the background")
    if ref.get("channels"):
        from .assemble import check_channels

        check_channels(g, n, a.lock, ref, rows, library)
    else:
        if len(library) != len({d.q.tag() for d in library}):
            raise ValueError("duplicate claim")
        choose_again(g, n, a.lock, ref, rows, library)
    sample = provenance(g, qs, base / "hidden" / n, plan["generation"])
    layout_ = layout(read(base / "hidden" / n / "sampling.json.gz"))
    unanswered = plan["generation"].get("unwitnessed", False)
    if unanswered:
        primitive = Table(g)
        if any(q.goal in q.premises or primitive.direct(q) is not None for q in qs):
            raise ValueError("trivial question")
    else:
        for q, path in zip(qs, sample, strict=True):
            replay(g, g.blueprints, Derivation(q, tuple(path)))
    archives = read(observed / n / "table.json.gz")
    detail = read(scored / n / "evidence.json.gz")
    flags = detail["flags"]
    if a.training:
        check(a.training / "public" / n / "questions.json.gz", manifest["training"][n])
        if flags != labels(g, questions(a.training / "public", n), qs, old, rows):
            raise ValueError("changed exposure")
    else:
        prior = Inventory(g, [d.q for d in old + library])
        if [prior.prior(q) for q in qs] != [v[0] for v in flags]:
            raise ValueError("different eligibility")
    result, claims = score(
        g, qs, sample, layout_, archives, cfg, old, entries, choices, indices, rows, flags
    )
    if key(claims) != key(detail):
        raise ValueError("different credit assignment")
    # JSON object keys are strings even for numeric generation batches.
    result["batches"] = {str(k): v for k, v in result["batches"].items()}
    if result != read(scored / n / "summary.json.gz"):
        raise ValueError("different counts")
    if not unanswered and require(base / (manifest["source"] + "-check"), n)["proofs"] != len(qs):
        raise ValueError("construction count mismatch")
    cert = require(base / (manifest["observed"] + "-check"), n)
    actual = sum(bool(r[0][0]) + len({tuple(t[4]) for t in r[3] if t[4]}) for r in archives)
    if actual != cert["proofs"]:
        raise ValueError("certificate count mismatch")
    return n, len(library) + len(old), len(qs), actual


def verify(a):
    manifest = read(a.out / "manifest.json")
    for rel, digest in manifest["files"].items():
        check(a.out / rel, digest)
    check(a.lock / "lock.json", manifest["lock"])
    ref = load_lock(a.lock)
    if ref.get("ancestor"):
        load_lock(a.ancestor)
    systems = list(ref["systems"])
    jobs = [(a, n, ref, manifest) for n in systems]
    results = parallel(
        verify_one,
        jobs,
        [
            a.root / "bases",
            a.root / "trim",
            a.lock,
            a.out,
            *([a.training] if a.training else []),
            *([a.ancestor] if ref.get("ancestor") else []),
        ],
        a.workers,
    )
    report = a.out / manifest["score"]
    cfg = read(report / "plan.json")["experiment"]
    summary = summarize(cfg, {n: read(report / n / "summary.json.gz") for n in systems})
    if summary != read(report / "totals.json"):
        raise ValueError("independent summary mismatch")
    print(
        "Verified rules, original or parent proofs, answer paths",
        *[sum(t[j] for t in results) for j in (1, 2, 3)],
    )


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["export", "verify"])
    p.add_argument("out", type=Path)
    p.add_argument("--work", type=Path)
    p.add_argument("--lock", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--root", type=Path, default=PREV)
    p.add_argument("--source", default="heldout")
    p.add_argument("--ancestor", type=Path, default=HERE / "evidence/frozen")
    p.add_argument("--observed", default="panel")
    p.add_argument("--score", default="score")
    p.add_argument("--physical", default="revisit")
    p.add_argument("--training", type=Path)
    p.add_argument("--workers", default=6, type=int)
    a = p.parse_args()
    if a.action == "export":
        if not a.work:
            raise ValueError("source workspace needed")
        export(a)
    else:
        verify(a)
