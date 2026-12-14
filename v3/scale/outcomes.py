"""Load immutable panel inputs and match every scored result to a checked proof."""

from pathlib import Path

from v3.generic.transfer import read
from v3.reuse.assets import checksum, records

from .data import identity
from .trial import expected_caps, jobs, validate_plan


def source(root, name, arithmetic, overlap=None):
    if arithmetic:
        from v3.rewrites.generate import load, partition, public, question

        items = load(root / "data", name)
        visible = load(root / "data", name, True)
        if len({q["group"] for q in items}) != len(items):
            raise ValueError("shared polynomial group")
        part = read(root / "data" / f"{name}.json")["split"]
        for a, b in zip(items, visible, strict=True):
            if public(question(a)) != b or partition(a["group"]) != part:
                raise ValueError("unexpected rewrite split")
        return items
    from .certify import questions
    from .data import load, public
    from .robust import verify

    visible = questions(root, name)
    if name == "history":
        path = Path(__file__).parent.parent / "creation/results/questions.jsonl"
        history = records(path)
        if (
            checksum(path) != read(root / "data/history.json")["source"]
            or list(map(public, history)) != visible
        ):
            raise ValueError("changed historical evaluation")
        return [dict(r, panel=r["split"]) for r in history]
    base = name
    if name in ("noiseTest", "sideTest"):
        base = verify(root, name)["base"]
    elif name == "shuffledTest":
        base = "test"
    items = load(root / "data", base)
    if base == name and list(map(public, items)) != visible:
        raise ValueError("wrong public panel")
    if name == "shuffledTest" and [r["id"] for r in visible] != [
        r["id"] for r in items
    ]:
        raise ValueError("permutation broke pairing")
    labels = {}
    if overlap:
        meta = read(overlap)
        if (
            meta["take"]
            or meta["hits"]
            or meta["evaluation"][base]["sha256"]
            != checksum(root / "data" / (base + ".jsonl"))
        ):
            raise ValueError("wrong overlap report")
        if any(
            v["counts"]["roots"] != v["counts"]["programs_reconstructed"]
            or v["sha256"] != read(root / "data" / (tag + ".json"))["sha256"]
            for tag, v in meta["training"].items()
        ):
            raise ValueError("incomplete training audit")
        path = overlap.with_suffix(".jsonl")
        if checksum(path) != meta["labels"]:
            raise ValueError("changed diagnostic labels")
        labels = {r["id"]: r for r in records(path) if r["split"] == base}
        if len(items) != len(labels):
            raise ValueError("missing labels")
    joined = []
    for q, public_q in zip(items, visible, strict=True):
        if q["key"] != identity(q["observation"]) or q["family"] != public_q["family"]:
            raise ValueError("wrong reference")
        row = dict(q, **public_q)
        if base != name:
            row.pop("steps")
            row["original_id"] = q["id"]
        if labels:
            row["overlap"] = labels[q["id"]]
        joined.append(row)
    return joined


def approved_job(root, lock, job, items):
    folder = root / "runs" / job["name"]
    plan = validate_plan(root, lock, job)
    ids = [q["id"] for q in items]
    if len(ids) != len(set(ids)):
        raise ValueError("repeated question")
    logs = {}
    if lock["spec"]["track"] == "scale":
        from .certify import approved

        rows = {}
        for family in ("pa", "k2"):
            p = folder / family
            observations = {
                q["id"]: q["observation"] for q in items if q["family"] == family
            }
            status = read(p / "verified.json")
            if status["verification"]["verifier"] != lock["verifier"] or status[
                "caps"
            ] != expected_caps(job):
                raise ValueError("wrong verifier or caps")
            batch = approved(p, observations=observations)
            if [r["id"] for r in batch] != list(observations):
                raise ValueError("wrong assignment of questions to library")
            rows.update({r["id"]: r["results"] for r in batch})
            logs[family] = status
        answers = [rows[uid] for uid in ids]
    else:
        from v3.rewrites.audit import approved
        from v3.rewrites.generate import question

        logs = read(folder / "verified.json")
        if logs["verifier"] != lock["verifier"] or logs["library"] != lock["library"]:
            raise ValueError("unexpected arithmetic proof system")
        batch = approved(folder)
        if [r["id"] for r in batch] != ids:
            raise ValueError("wrong arithmetic questions")
        answers = [r["results"] for r in batch]
        for q, row in zip(items, answers, strict=True):
            if set(row) != set(job["methods"]):
                raise ValueError("missing method")
            for res in row.values():
                if not 0 <= res["expanded"] <= job["cap"] or (
                    res["path"] is not None
                ) != bool(res.get("proof")):
                    raise ValueError("wrong cost or missing proof")
                if res["path"] is not None:
                    if len(res["path"]) > res["expanded"]:
                        raise ValueError("unaccounted moves")
                    question(q).replay(res["path"])
    if job["kind"] != "baseline":
        for uid, pred, ans in zip(
            ids, records(folder / "predictions.jsonl"), answers, strict=True
        ):
            if uid != pred["id"] or set(pred["results"]) != set(ans):
                raise ValueError("methods or questions do not match")
            for k, r in pred["results"].items():
                if not all(ans[k][key] == value for key, value in r.items()):
                    raise ValueError("solution did not match prediction")
    return answers, dict(plan=plan, verification=logs)


def results(root, lock, panel, items):
    """Only score one configuration and budget. No unions or repeated attempts."""
    spec = lock["spec"]
    data = {}
    evidence = {}
    roles = []
    for job in jobs(spec):
        second = job["kind"] == "baseline" and job["panel"] == spec["panels"][
            panel
        ].get("legacy_from")
        if job["panel"] != panel and not second:
            continue
        rows, log = approved_job(root, lock, job, items)
        evidence[job["name"]] = log
        for method in job["methods"]:
            name = job["role"] + "." + method
            if name in data:
                raise ValueError("repeated method")
            data[name] = [r[method + "2" if second else method] for r in rows]
            if job["role"] not in spec["weights"]:
                roles.append(name)
        print("checked", job["name"], flush=True)
    return data, evidence, roles
