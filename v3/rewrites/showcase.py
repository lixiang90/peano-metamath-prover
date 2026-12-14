"""Export and independently replay selected public PA+ theorem examples."""

import argparse
from functools import lru_cache
from pathlib import Path

from metamath_generator.parser import parse
from pa_prover_v21.kernel import N
from v3.depth.certificates import declarations, proof_trace
from v3.depth.divisibility import theorem
from v3.depth.search import Step
from v3.generic.study import save
from v3.generic.transfer import read
from v3.reuse.assets import SOURCE, checksum
from .audit import approved
from .examples import exercises
from .generate import public
from .library import attach, verify
from .proof import TYPES, compiler, derive, goal
from .terms import LAWS, advance


def triple(cert, equality):
    """Fold only the literal PA+ definition. The equality proof is a premise of MP."""
    lhs, rhs = equality.goal.args
    aa, bb = lhs.args
    a, b, c = aa.args[0], bb.args[0], rhs.args[0]
    pred = N("pythagorean", a, b, c)
    db = parse(SOURCE)
    for rule in ("df-pythagorean", "bi2", "ax-mp"):
        cert.rules["mp" if rule == "ax-mp" else rule] = db.logical_assertions[rule]
    definition = N("iff", pred, equality.goal)
    implication = N("implies", equality.goal, pred)
    change = Step(N("implies", definition, implication), "bi2", (pred, equality.goal))
    bridge = Step(definition, "df-pythagorean", (a, b, c))
    route = Step(implication, "mp", (definition, implication), (bridge, change))
    return Step(pred, "mp", (equality.goal, pred), (equality, route))


def materialize(cert, label, row):
    q = exercises()[label]
    if row["public"] != public(q):
        raise ValueError("this is not the advertised public example")
    path = row["path"]
    if not isinstance(path, list) or any(type(code) is not int for code in path):
        raise ValueError("invalid action sequence")
    proof = derive(q, path)
    if proof.goal != goal(q):
        raise ValueError("wrong conclusion")
    if label == "euclid_triple":
        proof = triple(cert, proof)
    target = theorem("example_" + label, [], proof.goal, TYPES)
    key = cert.submit(target, proof)
    fragment = cert.fragments.pop(key)
    if " $e " in fragment or " $a " in fragment or "$[" in fragment:
        raise ValueError("unexpected assumption")
    terms = [q.start]
    for code in path:
        terms.append(advance(terms[-1], code))
    details = dict(
        assertion=str(proof.goal),
        conclusion=f"depth_example_{label}_{key}",
        steps=len(path),
        distinct_steps=len(proof_trace(proof)),
        longest_term=max(map(len, terms)),
        terminal=terms[-1],
    )
    return fragment, details


def extract(root, choices):
    @lru_cache(maxsize=None)
    def answers(name):
        folder = root / "runs" / name
        plan = read(folder / "plan.json")
        if plan["split"] != "named" or plan["public"] != checksum(
            root / "data/named.public.jsonl"
        ):
            raise ValueError("unexpected exercise set")
        return {r["id"]: r for r in approved(folder)}, plan

    items = {}
    for label, run, method in choices:
        q = exercises()[label]
        rows, plan = answers(run)
        answer = rows[q.key()]["results"][method]
        if not answer.get("proof") or answer["path"] is None:
            raise ValueError("no certified program")
        items[label] = dict(
            public=public(q),
            path=answer["path"],
            run=run,
            method=method,
            budget=plan["budget"],
            expanded=answer["expanded"],
            weights=plan.get("weights"),
            selected_atom=answer.get("atom"),
            verified=answer["proof"],
        )
    return items


def replay(root, out, items, exe, wsl):
    cert = compiler()
    summaries = {}
    out.mkdir(parents=True, exist_ok=False)
    path = out / "examples.mm"
    with path.open("wb") as file:
        lib = attach(root, file)
        file.write(("\n${\n" + declarations(TYPES)).encode("ascii"))
        for label, data in items.items():
            code, summary = materialize(cert, label, data)
            file.write(code.encode("ascii"))
            summaries[label] = dict(data, **summary)
            print(label, summary["conclusion"], summary["steps"], flush=True)
        file.write(b"$}\n")
    checked = verify(path, exe, wsl)
    if checked["source"] != lib["source"]:
        raise ValueError("changed source")
    info = {
        "law_order": LAWS,
        "library": lib["sha256"],
        "theorems": summaries,
        "verification": checked,
    }
    save(out / "examples.json", info)
    return info


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--metamath", required=True, type=Path)
    p.add_argument("--wsl", action="store_true")
    p.add_argument("--report", type=Path)
    p.add_argument("--replay", type=Path)
    p.add_argument(
        "--take", action="append", nargs=3, metavar=("LABEL", "RUN", "METHOD")
    )
    a = p.parse_args()
    if bool(a.replay) == bool(a.take):
        p.error("specify either an example file or a selection")
    examples = read(a.replay)["theorems"] if a.replay else extract(a.root, a.take)
    info = replay(a.root, a.out, examples, a.metamath, a.wsl)
    if a.report:
        save(a.report, info)
