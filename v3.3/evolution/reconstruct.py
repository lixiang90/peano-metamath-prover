"""Independent reconstruction of decision, generation, public targets and proof archives."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path

from .examine import certify_answers
from .experiment import cohort, validate_output
from .explore import materialize, point
from .ledger import checksum, key, read, stop, write
from .match import Table
from .narrow import verify
from .panel import validate
from .proof import Derivation, Packet
from .study import basis, grammar, parallel
from .synthesis import action_count, height
from .terms import Clause, alpha_shape


def double(packet, info):
    raw = b"".join(packet.parts)
    if sha256(raw).hexdigest() != info["sha"] or packet.n != info["proofs"]:
        raise ValueError("mismatched proof text")
    if "verifier" not in info:
        raise ValueError("no official digest")
    stats = verify(raw.decode("utf8").split())
    if any(stats[k] != info[k] for k in ("proofs", "axioms")):
        raise ValueError("independent kernel disagreed")
    return stats["proofs"]


def fixed(a, n, g, base, target, jobs):
    """Replay an amortized library only once. All seeds must use exactly the same entries."""
    from .fragments import Extraction, generalize, load

    if a.fragments is None:
        raise ValueError("missing source of proof cuts")
    directory = a.growth / n
    config = jobs[0]["plan"]
    info = read(directory / "selection.json")
    if key(config) != info["plan"] or checksum(a.fragments / n / "evidence.json") != config["pool"]:
        raise ValueError("different library")
    rows = load(a.fragments, n)
    rulebook = [row.statement for row in g.blueprints]
    spec = Extraction(**read(a.fragments / "plan.json")["systems"][n]["config"])
    # Reproduce every abstraction from scratch, without its support counts.
    induced = Packet(base, g)
    for record in rows:
        item = generalize(g, rulebook, record["pattern"], spec)
        if item != Derivation.read(record["proof"]):
            raise ValueError("unreproducible cut")
        induced.append(item)
    state = Counter(proposals_verified=double(induced, read(a.fragments / n / "evidence.json")["check"]))
    packet = Packet(base, g)
    expected = {}
    admitted = set()
    for mode in config["methods"]:
        indices = info["choices"][mode]
        if len(indices) != config["size"] or len(indices) != len(set(indices)):
            raise ValueError("size")
        expected[mode] = []
        for i in indices:
            if i < 0 or i >= len(rows):
                raise ValueError("unknown template")
            item = Derivation.read(rows[i]["proof"])
            packet.append(item)
            admitted.add(item.q)
            expected[mode].append(item.public())
            state["admissions"] += 1
    state["selected_verified"] = double(packet, info["check"])
    state["public_pool"] = len(rows)
    if target & {Clause.read(t["proof"][0]).tag() for t in rows}:
        raise ValueError("public template")
    legal = {}
    for job in jobs:
        s = str(job["seed"])
        folder = directory / s
        report = validate_output(folder, job)
        if (
            config != job["plan"]
            or report["selection"] != checksum(directory / "selection.json")
            or key(expected) != key(read(folder / "libraries.json.gz"))
            or report["check"] != info["check"]
        ):
            raise ValueError("library changed between trials")
        legal[s] = admitted
        state["worlds"] += 1
    return state, legal


def commitment(a, n, g, base, target, fit_tags, fit_shapes):
    summaries = Counter()
    seen = set()
    legal = {}
    plan = read(a.growth / "plan.json")
    jobs = [t for t in plan["jobs"] if t["name"] == n]
    if jobs[0]["plan"].get("admission") == "reach":
        from .reach_audit import audit

        return audit(a, n, g, base, jobs, target)
    if jobs[0]["plan"].get("admission") == "crossed":
        from .crossed import audit

        return audit(a, n, g, base, jobs, target)
    if jobs[0]["plan"].get("admission") == "retained":
        from .retain import audit

        return audit(a, n, g, base, jobs, target)
    if jobs[0]["plan"].get("admission") == "recursive":
        from .reaudit import audit

        return audit(a, n, g, base, jobs, target)
    if jobs[0]["plan"].get("admission") == "fixed":
        return fixed(a, n, g, base, target, jobs)
    for task in jobs:
        stop(a.out)
        config = task["plan"]
        seed = str(task["seed"])
        folder = a.growth / n / seed
        info = validate_output(folder, task)
        spec = config["growth"]
        catalog = read(folder / "libraries.json.gz")
        pool = set(read(folder / "public.json.gz")["statements"])
        pack = Packet(base, g)
        signatures = set()
        for label in config["methods"]:
            steps = read(folder / (label + ".json.gz"))
            if len(steps) != spec["generations"]:
                raise ValueError("missing round")
            signatures.add(key(steps[0]["pool"]))
            history = materialize(steps, pack)
            if key([x.public() for x in history]) != key(catalog[label]):
                raise ValueError("library not reproducible")
            available = Table(g)
            for i, step in enumerate(steps):
                if len(step["pool"]) > spec["pool"] or step["events"]["draws"] != spec["draws"]:
                    raise ValueError("generation budget changed")
                for raw in step["pool"]:
                    q = Clause.read(raw[0])
                    if q.tag() not in pool:
                        raise ValueError("missing exposure")
                    if spec["cold"] and q.tag() in fit_tags:
                        raise ValueError("warm candidate")
                    if config.get("new_shapes") and alpha_shape(q, g.outputs) in fit_shapes:
                        raise ValueError("familiar shape offered")
                for index in step["chosen"]:
                    candidate = Clause.read(step["pool"][index][0])
                    if available.direct(candidate) is not None:
                        raise ValueError("redundant admission")
                    available.add(candidate)
                    summaries["admissions"] += 1
            for cutoff in config.get("snapshots", []):
                v = materialize(steps[:cutoff])
                if key([x.public() for x in v]) != key(catalog[point(label, cutoff)]):
                    raise ValueError("future information at an early snapshot")
        if len(signatures) != 1 or info["first"] != next(iter(signatures)):
            raise ValueError("different starts")
        summaries["proposals_verified"] += double(pack, info["check"])
        summaries["repeated"] += int((folder / "commit.rejected.json").exists())
        if target & pool:
            raise ValueError("target leaked into a generated pool")
        seen.update(pool)
        legal[seed] = set(Clause.read(item[0]) for items in catalog.values() for item in items)
        summaries["worlds"] += 1
    summaries["public_pool"] = len(seen)
    return summaries, legal


def problem_data(a, n, base, g, plan, legal):
    packet = Packet(base, g)
    panel = validate(a.panel, n, plan)
    root = a.panel
    table = Table(g)
    tags = set()
    counts = Counter()
    excluded = set()
    for entry, digest in zip(a.exclude, plan["exclude"], strict=True):
        src = entry / n / "public.json.gz"
        if checksum(src) != digest:
            raise ValueError("wrong exclusion cohort")
        excluded.update(read(src)["statements"])
    analogue = "training" in plan
    if analogue:
        from .analogy import in_partition, replay_question
        from .hypotheses import additional
        from .known import Inventory
        from .match import subsumes

        archive = a.panel / n / "parents.json.gz"
        if checksum(archive) != panel["source"]:
            raise ValueError("changed sources")
        bank = a.bank / n
        note = read(bank / "claims.json")
        if (
            note["sha"] != checksum(bank / "claims.json.gz")
            or checksum(bank / "claims.json") != plan["training"]
        ):
            raise ValueError("modified training evidence")
        references = [Clause.read(t[0]) for t in read(bank / "claims.json.gz")]
        index = Inventory(g, references)
        offered = additional(g, a.fragments, a.recursive, n)
        docs = read(archive)
        for idx, r in sorted(docs.items(), key=lambda pair: int(pair[1]["label"].split(".")[1])):
            source = Derivation.read(r["proof"])
            if source.q != references[int(idx)] or packet.append(source) != r["label"]:
                raise ValueError("unregistered anchor")
    for seed in plan["seeds"]:
        stop(a.out)
        qs = read(root / "public" / n / (str(seed) + ".json.gz"))
        hidden = read(root / "hidden" / n / (str(seed) + ".json.gz"))
        additional = Table(g, list(legal[str(seed)]))
        for raw, m in zip(qs, hidden["samples"], strict=True):
            q = Clause.read(raw)
            g.validate(q)
            meta = m["meta"]
            if (
                q.tag() in tags
                or meta["tag"] != q.tag()
                or meta["shape"] != alpha_shape(q, g.outputs)
                or q.tag() in excluded
                or table.direct(q) is not None
                or meta["direct"] != (additional.direct(q) is not None)
            ):
                raise ValueError("bad public split")
            tags.add(q.tag())
            if analogue:
                if "witness" in m or meta["direct"] or meta["height"]:
                    raise ValueError("unexpected witness")
                edit = meta["edit"]
                part = plan["config"].get("partition")
                if any(
                    not in_partition(references[edit[k]], part) for k in ("left", "right") if k in edit
                ):
                    raise ValueError("source outside split")
                left = docs[str(edit["left"])]
                if left["proof"] != m["parent"] or left["label"] != m["parent_label"]:
                    raise ValueError("wrong source")
                if replay_question(g, references, meta) != q:
                    raise ValueError("bad proposal")
                if meta["mode"] == "common":
                    right = docs[str(edit["right"])]
                    if m["second_label"] != right["label"]:
                        raise ValueError("wrong second source")
                    if any(
                        subsumes(q, references[k], g.outputs) is None
                        for k in (edit["left"], edit["right"])
                    ):
                        raise ValueError("not a generalization")
                if index.prior(q) is not None or offered.direct(q) is not None:
                    raise ValueError("specialization")
                counts["conjectures"] += 1
            elif "parent" in m:
                if "witness" in m:
                    raise ValueError("source and target confused")
                source = Derivation.read(m["parent"])
                if source.q.tag() == q.tag():
                    raise ValueError("copied parent")
                from .mutation import propose

                class Select:
                    def randrange(self, n):
                        return next(iter(meta["edit"].values()))

                regenerated = propose(g, source, meta["mode"], Select())
                if regenerated is None or regenerated[0] != q:
                    raise ValueError("unreproducible conjecture")
                if packet.append(source) != m["parent_label"]:
                    raise ValueError("bad source")
                counts["conjectures"] += 1
            else:
                item = Derivation(q, tuple(m["witness"]))
                if packet.append(item) != m["label"]:
                    raise ValueError("incorrect witness")
                if (
                    height(item.path, table.clauses) != meta["height"]
                    or action_count(item.path) != meta["steps"]
                ):
                    raise ValueError("incorrect construction length")
                counts["witnesses"] += 1
            counts["targets"] += 1
    if tags != set(read(root / n / "public.json.gz")["statements"]):
        raise ValueError("omitted targets")
    counts["source_verified"] = double(packet, panel["check"])
    return counts


def one(args):
    a, n = args
    base = basis(a.root, n)
    g = grammar(base)
    exp = read(a.fit / n / "public.json.gz")
    target = set(read(a.panel / n / "public.json.gz")["statements"])
    summary, legal = commitment(a, n, g, base, target, set(exp["statements"]), set(exp["shapes"]))
    plan = read(a.panel / "plan.json")["systems"][n]
    summary.update(problem_data(a, n, base, g, plan, legal))
    for task in read(a.search / "plan.json")["jobs"]:
        if task["name"] != n:
            continue
        stop(a.out)
        s = str(task["seed"])
        source = a.growth / n / s / "libraries.json.gz"
        file = a.panel / "public" / n / (s + ".json.gz")
        if task["job"] != dict(public=checksum(file), knowledge=checksum(source)):
            raise ValueError("solver received a different problem")
        folder = a.search / n / s
        info = validate_output(folder, task)
        libs = {k: [Derivation.read(x) for x in h] for k, h in read(source).items()}
        libs["base"] = []
        qs = [Clause.read(x) for x in read(file)]
        data = read(folder / "answers.json.gz")
        pack, labels = certify_answers(g, base, task["plan"], libs, qs, data["results"])
        if labels != data["labels"]:
            raise ValueError("corrupt proof references")
        summary["solutions_verified"] += double(pack, info["check"])
        summary["repeated"] += int((folder / "answers.rejected.json").exists())
        summary["runs"] += len(labels) * len(qs)
    write(a.out / (n + ".json"), summary)
    return n, summary["targets"], summary["runs"]


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    for k in ("root", "fit", "growth", "panel", "search", "out"):
        p.add_argument(k, type=Path)
    p.add_argument("--workers", type=int, default=3)
    for field in ("fragments", "recursive", "tape", "extra", "models", "bank"):
        p.add_argument("--" + field, type=Path)
    p.add_argument("--exclude", nargs="+", type=Path, required=True)
    a = p.parse_args()
    names = list(read(a.panel / "complete.json")["systems"])
    plans = {
        n: checksum(f / "complete.json")
        for n, f in (("growth", a.growth), ("panel", a.panel), ("search", a.search))
    }
    for stage, src in (("growth", a.growth), ("search", a.search)):
        size = sum(1 for j, _ in cohort(src, stage))
        if size != sum(len(z["seeds"]) for z in read(a.panel / "plan.json")["systems"].values()):
            raise ValueError("missing observations")
    paths = [a.fit, a.growth, a.panel, a.search, a.out, *a.exclude, *(basis(a.root, n) for n in names)]
    paths.extend(
        t for t in (a.fragments, a.recursive, a.tape, a.extra, a.models, a.bank) if t is not None
    )
    parallel(one, [(a, n) for n in names], a.workers, paths)
    records = {n: read(a.out / (n + ".json")) for n in names}
    totals = sum((Counter(v) for v in records.values()), Counter())
    write(a.out / "audit.json", dict(totals=totals, systems=records, programs=plans))
    print(dict(totals))
