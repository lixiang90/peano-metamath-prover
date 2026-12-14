"""Search with sealed proposals, enforcing joint budgets and certifying successful proofs."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

from metamath_generator.model import Node
from metamath_generator.token_mm import TokenDatabase
from v3.bridges.control import automatic
from v3.bridges.search import setup
from v3.generic.study import save
from v3.generic.trace import digest, public_key
from v3.generic.transfer import read
from v3.pipeline.control import propose
from v3.pipeline.dataset import auxiliary_key, spans
from v3.pipeline.measure import search, try_have
from v3.reuse.assets import records, write, checksum
from v3.reuse.certify import Certificates
from v3.reuse.search import Indexed
from v3.rounds.data import public_state
from .data import FAMILIES, PLAN as P, load_panel, graphs


def rules(index, target):
    """Training-free controls. Compare corresponding arguments of predicates to propose equalities."""
    visible = propose(index, target)
    copy = [] if visible is None else [str(visible.args[0])]
    auto = sorted({str(f.args[0]) for f, _, _ in automatic(index, target)}, key=lambda s: (len(s.split()), s))
    env = Indexed(index, target)
    goal = target.conclusion.args[0]
    facts = [h.expr.args[0] for h in target.hypotheses]
    proposals = []

    def compare(x, y):
        if x == y:
            return
        if env.accepts(x, "term") and env.accepts(y, "term"):
            for a, b in ((x, y), (y, x)):
                eq = Node("=", (a, b))
                if eq != goal and eq not in facts and str(eq) not in proposals:
                    proposals.append(str(eq))
        if x.op == y.op:
            for u, v in zip(x.args, y.args, strict=True):
                compare(u, v)

    for f in facts:
        if goal.op == f.op:
            compare(goal, f)
    # A second option connects an equality's free endpoint to a goal argument.
    for f in facts:
        if f.op == "=":
            for x in goal.args:
                for y in f.args:
                    compare(x, y)
    return {"copy": copy, "automatic": auto[:4], "alignment": proposals[:4]}


def usage(row):
    return row["expanded"], row["work"]


def within(cost, cap):
    return all(0 <= a <= b for a, b in zip(cost, cap, strict=True))


def assisted(index, cert, t, formula, budget):
    trial = try_have(index, cert, t, formula, *budget)
    first, last = trial["prepare"], trial.get("finish", {})
    e, w = (first[k] + last.get(k, 0) for k in ("expanded", "work"))
    if not within((e, w), budget):
        raise ValueError("overspent cut")
    return {
        "expanded": e,
        "work": w,
        "prepare": first["proof"],
        "proof": last.get("proof"),
        "won": last.get("won", False),
        "consumed": trial.get("consumed", False),
        "path": first.get("path", []) + last.get("path", []),
    }


def challenge(index, parser, cert, obs, target, hint, cap):
    formula = public_state(dict(obs, goal=hint), parser, "hint").conclusion
    if not Indexed(index, target).accepts(formula.args[0], "wff") or str(formula.args[0]) != hint:
        raise ValueError("untyped or noncanonical formula")
    if formula == target.conclusion or any(h.expr == formula for h in target.hypotheses):
        raise ValueError("public fact used as cut")
    name = digest((target.name, hint))
    return assisted(index, cert, replace(target, name=name), formula, cap)


def trial(index, parser, cert, q, options, split):
    uid, obs = q["id"], q["observation"]
    t = public_state(obs, parser, uid)
    if any(spans(obs, text) for predictions in options.values() for text in predictions):
        raise ValueError("copied neural output")
    choices = {**rules(index, t), **options}
    direct = {}
    for policy in (
        ["primary_first", "primary_budget", "secondary_budget"]
        if split == "main"
        else ["primary_budget", "secondary_budget"]
    ):
        d = search(index, t, cert, *P[policy])
        if not within(usage(d), P[policy]):
            raise ValueError("overspent direct search")
        direct[policy] = d
    if split == "hard" and direct["primary_budget"]["won"]:
        raise ValueError("mismatched direct control")
    trials = {}
    for policy in ("primary", "secondary") if split == "main" else ("challenge",):
        if policy == "challenge":
            cap = P["challenge_budget"]
            count = P["predictions"]
        else:
            before = direct["primary_first" if policy == "primary" else "primary_budget"]
            if before["won"]:
                if not direct[policy + "_budget"]["won"]:
                    raise ValueError("inconsistent direct proof")
                continue
            # Primary receives true residual. In the 2x comparison cap each leg at the original amount.
            cap = (
                [b - a for b, a in zip(P[policy + "_budget"], usage(before), strict=True)]
                if policy == "primary"
                else P["secondary_first"]
            )
            count = 1
        attempts = {}
        for hints in choices.values():
            for hint in hints[:count]:
                if hint not in attempts:
                    attempts[hint] = challenge(index, parser, cert, obs, t, hint, cap)
                if attempts[hint]["won"]:
                    break
        trials[policy] = attempts
    return {"id": uid, "choices": choices, "direct": direct, "trials": trials}


def batch(job):
    folder, split, rows = job
    data, parser, index = setup(folder, "expanded")
    cert = Certificates(data)
    return [trial(index, parser, cert, q, p, split) for q, p in rows], cert.fragments


def verify(db, rows, questions):
    for r, q in zip(rows, questions, strict=True):
        if r["id"] != q["id"]:
            raise ValueError("result misalignment")

        def claim(name):
            return public_key(db.assertions["reuse_" + name])

        for answer in r["direct"].values():
            if answer["won"] != bool(answer["proof"]) or (
                answer["won"] and claim(answer["proof"]) != r["id"]
            ):
                raise ValueError("incorrect direct proof")
        for table in r["trials"].values():
            for hint, result in table.items():
                prep, final = result["prepare"], result["proof"]
                if prep and claim(prep) != auxiliary_key(q["observation"], hint):
                    raise ValueError("changed auxiliary claim")
                if result["won"] != bool(final) or (final and claim(final) != r["id"]):
                    raise ValueError("changed target")
                if result["consumed"] and not (prep and final):
                    raise ValueError("missing proof")


def evaluate(root, split, exe, workers):
    folder, plan = graphs(root)
    pred = root / ("predictions-" + split)
    manifest = read(pred / "manifest.json")
    if (
        manifest["models"] != checksum(root / "models/manifest.json")
        or manifest["split"] != split
        or manifest["choices"] != checksum(pred / "choices.jsonl")
        or checksum(exe) != plan["verifier"]
    ):
        raise ValueError("wrong predictions or verifier")
    guesses = {r["id"]: r["choices"] for r in records(pred / "choices.jsonl")}
    methods = {f"{a}-{seed}" for a in P["data"] for seed in P["seeds"]}
    if len(guesses) != manifest["n"] or any(set(v) != methods for v in guesses.values()):
        raise ValueError("incomplete run")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for family in FAMILIES:
            path = root / ("scores-" + split) / family
            questions = load_panel(root, family, split)
            jobs = [(q, guesses[q["id"]]) for q in questions]
            if (path / "manifest.json").exists():
                raise ValueError("do not overwrite certified scores")
            path.mkdir(parents=True, exist_ok=True)
            cert = Certificates(setup(folder / family, "expanded")[0])
            chunks = [(folder / family, split, jobs[i : i + 3]) for i in range(0, len(jobs), 3)]
            logs = []
            for i, (rows, fragments) in enumerate(pool.map(batch, chunks)):
                if cert.fragments.keys() & fragments.keys():
                    raise ValueError("certificate collision")
                cert.fragments.update(fragments)
                logs.extend(rows)
                if i % 8 == 0:
                    print(split, family, len(logs), "/", len(jobs), flush=True)
            checked = cert.verify(path, exe)
            verify(TokenDatabase.from_file(path / "proofs.mm"), logs, questions)
            write(path / "trials.jsonl", logs)
            save(
                path / "manifest.json",
                {
                    "cases": len(logs),
                    "predictions": manifest["choices"],
                    "trials": checksum(path / "trials.jsonl"),
                    "verification": checked,
                },
            )
            print(family, checked, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("split", choices=["hard", "main"])
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=10)
    a = p.parse_args()
    evaluate(a.root, a.split, a.metamath, a.workers)
