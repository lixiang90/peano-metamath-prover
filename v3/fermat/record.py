"""Rebuild the selected lemma programs and summary from verified searches."""

import argparse
from pathlib import Path

from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import checksum
from v3.rewrites.audit import approved
from v3.rewrites.terms import Question
from .questions import equations as direct
from .rows import equations as pascal

SETS = {
    "fermat": (direct, ["primesHand", "primes3e", "primes4", "primes6", "primes7"]),
    "pascal": (pascal, ["rowHand", "row6", "row7"]),
}


def panel(root, name):
    build, runs = SETS[name]
    meta = read(root / "data" / (name + ".json"))
    if checksum(root / "data" / (name + ".public.jsonl")) != meta["public"]:
        raise ValueError("changed illustrations")
    tasks = build()
    if list(tasks) != meta["labels"]:
        raise ValueError("unexpected labels")
    data, examples = {}, {}
    for run in runs:
        base = root / "runs" / run
        rows = approved(base)
        plan, checked = read(base / "plan.json"), read(base / "verified.json")
        if plan["public"] != meta["public"] or plan["split"] != name:
            raise ValueError("wrong run")
        counts = {}
        for (label, q), r in zip(tasks.items(), rows, strict=True):
            if q.key() != r["id"] or set(r["results"]) != set(plan["methods"]):
                raise ValueError("prediction mismatch")
            counts[label] = {}
            for method, result in r["results"].items():
                if result["path"] is None:
                    if "proof" in result:
                        raise ValueError("missing path")
                    continue
                q.replay(result["path"])
                if (
                    not result.get("proof")
                    or len(result["path"]) > result["expanded"]
                    or result["expanded"] > plan["budget"]
                ):
                    raise ValueError("invalid result")
                counts[label][method] = len(result["path"])
                if (
                    run == "primes6"
                    and method == "parts"
                    and label in {"diff3", "collect"}
                    or run == "row7"
                    and method == "first"
                ):
                    examples[label] = dict(
                        start=q.start,
                        target=q.target,
                        method=method,
                        weights=plan["weights"],
                        **result,
                    )
        data[run] = dict(
            weights=plan.get("weights"),
            budget=plan["budget"],
            methods=plan["methods"],
            steps=counts,
            proof_file=checked["sha256"],
        )
    if name == "fermat":
        if set(examples) != {"diff3", "collect"}:
            raise ValueError("incomplete direct program")
        examples["associate"] = dict(
            start="+a+b*cd", target="++ab*dc", method="given", path=[3, 41]
        )
        aux = examples["associate"]
        Question("equal", aux["start"], aux["target"]).replay(aux["path"])
    elif set(examples) != set(tasks):
        raise ValueError("missing local proof")
    spec = dict(
        p=3 if name == "fermat" else 5,
        source="diff3" if name == "fermat" else "pascal",
        lemmas=examples,
    )
    return dict(inputs=meta, runs=data), spec


def record(root, out, names):
    out.mkdir(parents=True, exist_ok=True)
    search, programs, verified = {}, {}, {}
    for group in SETS:
        search[group], programs[group] = panel(root, group)
    for name in names:
        folder = root / name
        info = read(folder / "verified.json")
        check = info["verification"]
        if (
            check["verification"] != "passed"
            or check["sha256"] != checksum(folder / "proofs.mm")
            or check["log"] != checksum(folder / "proofs.log")
            or b"All proofs in the database were verified"
            not in (folder / "proofs.log").read_bytes()
        ):
            raise ValueError("missing verification")
        spec = programs["fermat" if "diff3" in info["lemmas"] else "pascal"]
        if set(info["lemmas"]) != set(spec["lemmas"]) or any(
            x.get("proof", info["lemmas"][k]) != info["lemmas"][k]
            for k, x in spec["lemmas"].items()
        ):
            raise ValueError("wrong proof identity")
        verified[name] = info
        print(name, info["steps"], info["bytes"], check["sha256"][:12])
    save(out / "cube.json", programs["fermat"])
    save(out / "pascal.json", programs["pascal"])
    save(out / "reports.json", dict(search=search, proofs=verified))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("proofs", nargs="*")
    a = parser.parse_args()
    record(a.root, a.out, a.proofs)
