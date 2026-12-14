"""Check that changes in the public context follow from the original hypotheses."""

import argparse
from collections import Counter
from pathlib import Path

from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import save
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import checksum, records

from .certify import approved, questions


def verify(root, name):
    info = read(root / "data" / f"{name}.json")
    old = questions(root, info["base"])
    new = questions(root, name)
    folder = root / "controls" / name
    if checksum(folder / "added.jsonl") != info["evidence"]:
        raise ValueError("changed extensions")
    entries = records(folder / "added.jsonl")
    tables = {}
    for family, status in info["verification"].items():
        path = folder / family
        if (
            not status["logs"][-1][2]
            or checksum(path / "proofs.mm") != status["sha256"]
            or any(checksum(path / f) != d for f, d, _ in status["logs"])
            or status["verifier"] != read(root / "warm/plan.json")["verifier"]
        ):
            raise ValueError("changed verification record")
        tables[family] = TokenDatabase.from_file(path / "proofs.mm").assertions
    for a, b, record in zip(old, new, entries, strict=True):
        if (
            a["family"] != b["family"]
            or record["source"] != a["id"]
            or record["result"] != b["id"]
        ):
            raise ValueError("unpaired control")
        obs = a["observation"]
        facts = []
        for label in record["facts"]:
            th = tables[a["family"]][label]
            if (
                th.kind != "$p"
                or not th.variable_types.items() <= obs["variable_types"].items()
                or not set(th.disjoints) <= {tuple(p) for p in obs["disjoints"]}
                or not {h.expression for h in th.essential}
                <= {("|-", *p.split()) for p in obs["premises"]}
                or th.expression[0] != "|-"
            ):
                raise ValueError("additional fact assumes something new")
            facts.append(" ".join(th.expression[1:]))
        derived = dict(obs, premises=obs["premises"] + facts)
        if auxiliary_key(derived, obs["goal"]) != b["id"]:
            raise ValueError("changed statement")
    return info


def report(root, out, runs):
    panels = {k: verify(root, k) for k in ("noiseDev", "sideDev")}
    results = {}
    for tag in runs:
        base = root / "runs" / tag
        plan = read(base / "plan.json")
        split = plan["split"]
        if split not in ("noiseDev", "sideDev", "shuffled"):
            raise ValueError("only evaluate development here")
        qs = questions(root, split)
        if plan["public"] != checksum(root / "data" / f"{split}.public.jsonl"):
            raise ValueError("changed panel")
        ids = {q["id"] for q in qs}
        answers = {
            r["id"]: r["results"]
            for family in ("pa", "k2")
            for r in approved(base / family)
        }
        if ids != answers.keys():
            raise ValueError("different control questions")
        metrics = {}
        for name in plan["caps"]:
            rows = [answers[q["id"]][name] for q in qs]
            metrics[name] = {
                "wins": sum(v["won"] for v in rows),
                "hidden": Counter(v.get("hidden", 0) for v in rows),
                "work": sum(v["work"] for v in rows),
                "expanded": sum(v["expanded"] for v in rows),
            }
        results[tag] = {
            "plan": plan,
            "results": metrics,
            "certificates": {f: read(base / f / "verified.json") for f in ("pa", "k2")},
        }
        print(tag, {n: v["wins"] for n, v in metrics.items()})
    save(out, {"panels": panels, "runs": results})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("runs", nargs="+")
    a = p.parse_args()
    report(a.root, a.out, a.runs)
