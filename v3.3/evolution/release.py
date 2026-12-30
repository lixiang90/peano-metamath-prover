"""Bundle a reproducible, CPU-readable reference release without raw training runs."""

import csv
import shutil
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from io import StringIO
from pathlib import Path

from .casefiles import rebuild
from .experiment import network
from .ledger import atomic, checksum, key, read, stop, write
from .narrow import verify
from .open_head import load_head
from .outcomes import matrix
from .proof import Derivation, Packet
from .prove import as_text, parse
from .slates import holm
from .stats import paired
from .study import basis, grammar
from .terms import Clause

NAMES = "pa hol ql set trim-pa trim-hol nf iset".split()
EXAMPLES = "practice joint independent arithmetic long abstraction deletion contract recursive trim common newTriple".split()
PROMPTS = "cold warm mutFinal shelf later ret idea learnOpen testOpen fair reach stress".split()


def copy(src, target):
    target.parent.mkdir(exist_ok=True, parents=True)
    if not target.exists() or checksum(target) != checksum(src):
        shutil.copyfile(src, target)
    if checksum(target) != checksum(src):
        raise ValueError("copy did not preserve file")


def write_csv(file, records):
    buf = StringIO()
    fields = list(dict.fromkeys(k for item in records for k in item))
    writer = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    atomic(file, buf.getvalue().encode("utf-8-sig"))


def material(root, out):
    counts = {}
    for n in NAMES:
        stop()
        base = basis(root, n)
        for file in ("origin.json", "axioms.mm"):
            copy(base / file, basis(out, n) / file)
        for file in ("weights.npz", "model.json", "empirical.json", "rates.json.gz"):
            copy(root / "finalCore" / n / file, out / "core" / n / file)
        copy(root / "openHeads" / n / "feedback.json", out / "openHeads" / n / "feedback.json")
        sp, _, _, cfg = network(out, out / "core", n, False)
        for frozen in ("devPanel", "devSeen", "mutDevPanel", "shelfDevPanel", "ideaPilotPanel"):
            copy(
                root / frozen / n / "public.json.gz", out / "exclusions" / frozen / n / "public.json.gz"
            )
        shelves = read(root / "shelfGrowth" / n / "480000/libraries.json.gz")
        fixed = read(root / "fairGrowth" / n / "530000/libraries.json.gz")
        stress = root / "stressGrowth" / n / "580000" / "libraries.json.gz"
        if stress.is_file() and key(fixed["large"]) != key(read(stress)["large"]):
            raise ValueError("different library")
        extras = read(root / "laterGrowth" / n / "485000/libraries.json.gz")
        book = {
            "use": shelves["use"],
            "historic": fixed["historic"],
            "large": fixed["large"],
            "recursive": extras["recursive"],
        }
        write(out / "library" / (n + ".json.gz"), book)
        for file in ("proofs.mm", "theorems.json.gz"):
            copy(root / "resultOpen" / n / file, out / "discoveries" / n / file)
        counts[n] = dict(
            base=sp.g.info["sha"],
            logic=len(sp.g.blueprints),
            syntax=sp.g.n_syntax,
            skipped=sp.g.skipped,
            params=cfg["params"],
            libraries={k: len(v) for k, v in book.items()},
        )
    copy(root / "openHeads/complete.json", out / "openHeads/complete.json")
    copy(root / "resultOpen/catalog.json", out / "discoveries/catalog.json")
    write(out / "inputs.json", counts)
    for tag in EXAMPLES:
        stop()
        case = root / "samples" / tag
        folder = out / "examples" / tag
        for file in ("trace.json", "sample.mm", "sample.verified.json"):
            copy(case / file, folder / file)
        doc = read(folder / "trace.json")
        g = grammar(basis(out, doc["system"]))
        q = Clause.read(doc["target"]["raw"][0])
        query = as_text(g, q)
        if parse(g, query) != q:
            raise ValueError("ambiguous example " + tag)
        write(folder / "goal.json", query)
        if tag == "independent":
            meta = doc["origin"]
            study = read(root / "withdraw/pa/rows.json.gz")
            observation = next(
                m
                for m in study
                if m["seed"] == meta["seed"] and m["query"] == meta["item"] and m["arm"] == meta["arm"]
            )
            if not observation["strict"] or q.tag() != observation["tag"]:
                raise ValueError("wrong joint example")
            write(folder / "masks.json", observation)
    print("Prepared", len(counts), "conditions and", len(EXAMPLES), "examples")


def external(packet, folder, label, receipts):
    """Validate a rebuilt packet in a separate folder without changing evidence."""
    if folder is None:
        return
    target = folder / label
    target.mkdir(parents=True, exist_ok=True)
    stamp = packet.certify(target / "proofs.mm", True)
    if stamp["sha"] != sha256(b"".join(packet.parts)).hexdigest() or stamp["proofs"] != packet.n:
        raise ValueError("official replay mismatch " + label)
    receipts[label] = stamp


def verify_material(out, official_dir=None):
    receipts = {}
    if official_dir:
        if official_dir.resolve().is_relative_to(out.resolve()):
            raise ValueError("external receipts must stay outside the bundle")
        if official_dir.exists() and any(official_dir.iterdir()):
            raise ValueError("choose an empty directory for verification")
    registry = read(out / "discoveries/catalog.json")
    count = 0
    for n in NAMES:
        sp, model, _, cfg = network(out, out / "core", n, False)
        load_head(out / "openHeads", n, checksum(out / "core" / n / "model.json"))
        base = basis(out, n)
        book = read(out / "library" / (n + ".json.gz"))
        packet = Packet(base, sp.g)
        for prior in book.values():
            packet.reset()
            for raw in prior:
                packet.append(Derivation.read(raw), True)
        if verify(b"".join(packet.parts).decode("utf8").split())["proofs"] != packet.n:
            raise ValueError("different rule count")
        external(packet, official_dir, "libraries/" + n, receipts)
        folder = out / "discoveries" / n
        receipt = registry["system"][n]
        if checksum(folder / "theorems.json.gz") != receipt["claims"]:
            raise ValueError("damaged theorem list")
        generated = Packet(base, sp.g)
        for v in read(folder / "theorems.json.gz"):
            item = Derivation.read(v["derivation"])
            if as_text(sp.g, item.q) != v["statement"] or generated.append(item) != v["label"]:
                raise ValueError("different theorem")
            if not all(-j - 1 in item.path for j in range(len(item.q.premises))):
                raise ValueError("declared condition not used")
        proof = (folder / "proofs.mm").read_bytes()
        if (
            b"".join(generated.parts) != proof
            or sha256(proof).hexdigest() != receipt["check"]["sha"]
            or verify(proof.decode("utf8").split())["proofs"] != generated.n
        ):
            raise ValueError("proof replay failed")
        external(generated, official_dir, "discoveries/" + n, receipts)
        count += generated.n
    if count != registry["totals"]["solved"]:
        raise ValueError("different test count")
    for name in EXAMPLES:
        folder = out / "examples" / name
        doc = read(folder / "trace.json")
        p = rebuild(out, doc)
        data = (folder / "sample.mm").read_bytes()
        if (
            b"".join(p.parts) != data
            or sha256(data).hexdigest() != doc["certificate"]
            or verify(data.decode("utf8").split())["proofs"] != p.n
            or parse(p.g, read(folder / "goal.json")) != Clause.read(doc["target"]["raw"][0])
        ):
            raise ValueError("invalid case " + name)
        stamp = read(folder / "sample.verified.json")
        if stamp["proofs"] != p.n or stamp["sha"] != doc["certificate"]:
            raise ValueError("wrong receipt " + name)
        external(p, official_dir, "examples/" + name, receipts)
    if official_dir:
        write(official_dir / "checks.json", receipts)
        print(len(receipts), "files verified by the official Metamath executable.")
    print("Rebuilt", count, "strict proofs and", len(EXAMPLES), "samples. Checked all libraries.")


def contrasts(summary):
    """Reproduce all predeclared search contrasts from the recorded seed arrays."""
    for group, expected in summary["contrasts"].items():
        pop, values = matrix(summary, group)
        actual = {}
        for comp in expected:
            trial, baseline = comp.split("/")
            actual[comp] = paired(pop, values[trial], values[baseline])
        if group == "all":
            holm(actual)
        if key(expected) != key(actual):
            raise ValueError("cannot reproduce comparison for " + group)


def tables(root, out):
    dest = out / "results"
    inputs = {}
    records = []
    comparisons = []
    status = Counter()
    for stage in PROMPTS:
        note = read(root / (stage + "Audit") / "audit.json")
        inputs[stage] = note
        status.update(note["totals"])
        if stage == "learnOpen":
            continue
        filename = stage + "Summary.json.gz"
        obj = read(root / filename)
        if note["programs"]["search"] != obj["run"] or note["programs"]["panel"] != obj["panel"]:
            raise ValueError("different trial " + stage)
        copy(root / filename, dest / filename)
        lineage = stage + "Lineage.json.gz"
        if (root / lineage).is_file():
            copy(root / lineage, dest / lineage)
        for group, population in obj["systems"].items():

            def emit(n, k, r):
                records.append(
                    dict(
                        study=stage,
                        group=group,
                        system=n,
                        method=k,
                        solved=r["solved"],
                        questions=r["n"],
                        percent=round(100 * r["solved"] / r["n"], 5),
                        uses=r["uses"],
                        two=r["two"],
                        expanded=r["expanded"],
                        tested=r["tested"],
                    )
                )

            for system, table in population.items():
                for method, r in table.items():
                    emit(system, method, r)
            for method, r in obj["overall"][group].items():
                emit("all", method, r)
        for comparison, s in obj["contrasts"]["all"].items():
            comparisons.append(
                dict(
                    study=stage,
                    contrast=comparison,
                    success=s["won"],
                    baseline=s["reference"],
                    n=s["n"],
                    net=s["net"],
                    pp=100 * s["delta"],
                    low=100 * s["ci"][0],
                    high=100 * s["ci"][1],
                    seeds=s["seeds"],
                    better=s["better"],
                    worse=s["worse"],
                    p_adjusted=s["holm"],
                )
            )
    write_csv(dest / "search.csv", records)
    write_csv(dest / "effects.csv", comparisons)
    write(dest / "audits.json", dict(systems=inputs, totals=status))
    for name in (
        "openStrict",
        "strict",
        "ideaGraph",
        "testOpenGraph",
        "ideaDiversity",
        "testOpenDiversity",
        "testGame",
        "cycleEval",
        "serialShelf",
        "serialFair",
        "time",
        "refill",
    ):
        copy(root / (name + ".json.gz"), dest / (name + ".json.gz"))
    for local, name in [
        ("closedCheck/census.json", "closed"),
        ("withdraw/result.json", "withdraw"),
        ("repeats/summary.json", "replication"),
        ("motifs/summary.json", "locality"),
        ("review/report.json", "exceptions"),
        ("whole/audit.json", "archive"),
        ("pairCensus/complete.json", "pairs"),
        ("tripletCensus/complete.json", "triples"),
        ("completePatterns/complete.json", "programs"),
    ]:
        copy(root / local, dest / (name + ".json"))
    copy(root / "triage/summary.json.gz", dest / "triage.json.gz")
    copy(root / "crosscheck" / "crosscheck.json.gz", dest / "crosscheck.json.gz")
    for name in ("demand", "contact", "context"):
        copy(root / name / "summary.json.gz", dest / (name + ".json.gz"))
    for stage in ("fair", "testOpen", "stress"):
        receipt = root / "rebuilt" / stage / "comparison.json"
        if receipt.exists():
            copy(receipt, dest / (stage + "Replay.json"))
    premise_study = root / "premises" / "diagnostic.json.gz"
    if premise_study.is_file():
        copy(premise_study, dest / "premises.json.gz")
    for stage in ("later", "mutFinal", "shelf", "fair", "stress"):
        copy(root / (stage + "Novel") / "complete.json", dest / (stage + "Novel.json"))
    summaries = {}
    for n in NAMES:
        summaries[n] = dict(
            fit=read(root / "fitData" / n / "summary.json"),
            feedback=read(root / "feedbackData" / n / "summary.json"),
            forks=read(root / "fitForks" / n / "forks.json"),
            known=read(root / "known" / n / "claims.json"),
            fragments=read(root / "fragments" / n / "evidence.json"),
            recurring=read(root / "recurring" / n / "summary.json")["stats"],
            kept=read(root / "retGrowth" / n / "selection.json")["details"],
            fair=read(root / "fairGrowth" / n / "selection.json")["details"],
            generated=read(root / "outlandV" / n / "log.json")["stats"],
            reach=read(root / "reachVGrowth" / n / "selection.json")["details"],
            feedback_head=read(root / "openHeads" / n / "feedback.json")["fit"],
        )
    write(dest / "training.json.gz", summaries)
    seen = {}
    for stage in ("Fit", "Dev", "Test", "Feedback", "FeedbackTest"):
        study = read(root / ("audit" + stage) / "audit.json")
        seen[stage] = dict(
            stride=study["stride"],
            also=study["also"],
            selected=len(study["records"]),
            certificates=sum(r["check"]["proofs"] for r in study["records"]),
        )
    write(dest / "reruns.json", seen)
    for folder in ("fair", "testOpen", "reach", "stress"):
        summary = read(root / (folder + "Summary.json.gz"))
        samples = Counter()
        batches = {}
        for row in summary["samples"]:
            n, s = row["name"], str(row["seed"])
            questions = read(root / (folder + "Panel") / "public" / n / (s + ".json.gz"))
            if len(questions) != len(row["samples"]):
                raise ValueError("question count changed")
            samples[n] += len(questions)
            batches.setdefault(n, []).append([int(s), len(questions)])
            # Concatenate per condition below to keep a portable, tiny blind test suite.
        write(out / "benchmarks" / folder / "batches.json", {n: sorted(v) for n, v in batches.items()})
        for n in samples:
            fs = sorted((root / (folder + "Panel") / "public" / n).glob("*.json.gz"))
            questions = [q for f in fs for q in read(f)]
            if len(questions) != samples[n]:
                raise ValueError("incomplete test archive")
            write(out / "benchmarks" / folder / (n + ".json.gz"), questions)
    print("Verified run identities for", status["targets"], "targets and", status["runs"], "searches")


def verify_tables(out):
    folder = out / "results"
    for stage in PROMPTS:
        if stage == "learnOpen":
            continue
        value = read(folder / (stage + "Summary.json.gz"))
        contrasts(value)
        for n, row in value["systems"]["all"].items():
            for k, info in row.items():
                if info["solved"] > info["n"]:
                    raise ValueError("invalid result")
    from .strict_eval import families, transfer

    for label, design in (("strict", "idea-lock"), ("openStrict", "open-lock")):
        obj = read(folder / (label + ".json.gz"))
        recipe = read(Path(__file__).resolve().parents[1] / "plans" / (design + ".json"))
        stats = {**families(recipe, obj["by_seed"]), **transfer(recipe, obj["by_seed"])}
        if key(stats) != key(obj["contrasts"]):
            raise ValueError("wrong discovery results")
    from .contact import compute
    from .counteraudit import summarize
    from .demand import MASKS

    coverage = read(folder / "crosscheck.json.gz")
    if coverage["masks"] != MASKS:
        raise ValueError("different mask order")

    for study in ("contact", "demand", "context"):
        design = read(Path(__file__).resolve().parents[1] / "plans" / (study + ".json"))
        data = read(folder / (study + ".json.gz"))
        sample = data["endpoints"]["0"] if study == "demand" else data
        if key(compute(sample["rows"], design)) != key(sample["contrasts"]):
            raise ValueError("cannot reproduce " + study)
        if sum(t["n"] for t in sample["rows"]) != sample["totals"]["n"]:
            raise ValueError("wrong group count")
        for block in ("first", "second"):
            stage_record = coverage["studies"][study][block]
            audited = summarize(stage_record["records"])
            if key(audited) != key(stage_record["totals"]):
                raise ValueError("incorrect counterfactual accounting")
        for label, count in audited.items():
            if (label.startswith("policy_") or label in ("n", "oracle")) and count != sample["totals"][
                label.removeprefix("policy_")
            ]:
                raise ValueError("individual policy trial does not match reported result")
    for tag in ("fair", "testOpen", "stress"):
        evidence = folder / (tag + "Replay.json")
        if not evidence.exists():
            continue
        receipt = read(evidence)
        source = (
            read(folder / "openStrict.json.gz")["systems"]
            if tag == "testOpen"
            else read(folder / (tag + "Summary.json.gz"))["systems"]["all"]
        )
        if set(receipt["checked"]) != set(NAMES):
            raise ValueError("missing blind re-runs")
        for n, r in receipt["checked"].items():
            if checksum(out / "benchmarks" / tag / (n + ".json.gz")) != r["public"]:
                raise ValueError("changed questions")
            for label, row in r["counts"].items():
                if any(value != source[n][label][f] for f, value in row.items()):
                    raise ValueError("different re-run figures")
    if (folder / "premises.json.gz").exists():
        from .premises import audit

        report = read(folder / "premises.json.gz")
        if not report["official"] or set(report["systems"]) != set(NAMES):
            raise ValueError("incomplete premise study")
        audit(out, report)
    print("Verified matched search, conjecture, allocation and joint comparisons.")


def hashes(folder):
    return {
        p.relative_to(folder).as_posix(): checksum(p)
        for p in sorted(folder.rglob("*"))
        if p.is_file() and p.relative_to(folder).as_posix() not in {"integrity.json", "README.md"}
    }


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["pack", "verify", "inputs", "data"])
    p.add_argument("out", type=Path)
    p.add_argument("--root", type=Path)
    p.add_argument(
        "--official-dir",
        type=Path,
        help="also check all rebuilt proofs externally and save fresh logs here",
    )
    a = p.parse_args()
    if a.official_dir and a.action != "verify":
        p.error("--official-dir is for verification only")
    if a.action != "verify" and not a.root:
        p.error("--root is required for packaging")
    if a.action in ("pack", "inputs"):
        material(a.root, a.out)
    if a.action in ("pack", "data"):
        tables(a.root, a.out)
    if a.action in ("pack", "data"):
        write(a.out / "integrity.json", hashes(a.out))
    if a.action in ("pack", "verify", "data"):
        if read(a.out / "integrity.json") != hashes(a.out):
            raise ValueError("bundle has changed")
    if a.action in ("verify", "pack", "inputs"):
        verify_material(a.out, a.official_dir)
    if a.action in ("verify", "pack", "data"):
        verify_tables(a.out)
