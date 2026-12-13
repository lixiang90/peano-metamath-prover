"""Propose auxiliary formulas by a deterministic match without guessing any missing variable."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse

from metamath_generator.model import Node
from metamath_generator.token_mm import TokenDatabase
from metamath_generator.unification import substitute_simultaneous as subst
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import checksum, records, write
from v3.reuse.certify import Certificates
from v3.reuse.search import Indexed, match
from v3.rounds.data import public_state
from .search import setup, with_hint, copies


def automatic(index, t):
    """One forward or backward inference. No private cut, trace, or solver scores."""
    env = Indexed(index, t)
    goal = t.conclusion
    facts = tuple(h.expr for h in t.hypotheses)
    seen = {goal, *facts, *copies(index, t)}
    for rule in (*index.database.logical_assertions.values(), *index.lemmas):
        parents = [h.expr for h in rule.hypotheses]
        result = rule.conclusion
        f = result.args[0]
        if not parents and f.op == "implies":
            parents = [Node("|-", (f.args[0],))]
            result = Node("|-", (f.args[1],))
        if not parents:
            continue
        # Backward. Fill every slot using the goal alone.
        envmap = {}
        if match(result, goal, rule.variable_types, envmap) and env.valid(rule, envmap):
            for parent in parents:
                proposal = subst(parent, envmap)
                if proposal not in seen:
                    seen.add(proposal)
                    yield proposal, "backward", rule.name

        # Forward. Match every premise against a public fact under the same substitution.
        def bind(i, mapping):
            if i == len(parents):
                if env.valid(rule, mapping):
                    yield subst(result, mapping)
                return
            for fact in facts:
                trial = mapping.copy()
                if match(parents[i], fact, rule.variable_types, trial):
                    yield from bind(i + 1, trial)

        for proposal in bind(0, {}):
            if proposal not in seen:
                seen.add(proposal)
                yield proposal, "forward", rule.name


def harder(folder):
    d = folder / "search" / "expanded"
    status = read(d / "status.json")
    if (
        checksum(d / "trials.jsonl") != status["trials"]
        or checksum(d / "questions.jsonl") != status["questions"]
    ):
        raise ValueError("changed main trials")
    questions = records(d / "questions.jsonl")
    return [q for r, q in zip(records(d / "trials.jsonl"), questions, strict=True) if r["strict"]]


def count(folder):
    _, parser, index = setup(folder, "expanded")
    lens = []
    found = 0
    for q in harder(folder):
        t = public_state(q["observation"], parser, q["key"])
        proposals = list(automatic(index, t))
        lens.append(len(proposals))
        found += any(str(h.args[0]) == q["hint"] for h, _, _ in proposals)
    print(folder.name, len(lens), found, sum(lens), max(lens, default=0))


def check_chunk(job):
    folder, questions = job
    data, parser, index = setup(folder, "expanded")
    cert = Certificates(data)
    rows = []
    for q in questions:
        t = public_state(q["observation"], parser, q["key"])
        proposals = list(automatic(index, t))
        match_hint = any(str(h.args[0]) == q["hint"] for h, _, _ in proposals)
        controls = []
        for h, direction, rule in proposals:
            trial = with_hint(index, cert, t, h)
            controls.append(dict(trial, direction=direction, rule=rule))
            if trial["won"]:
                break
        won = any(x["won"] for x in controls)
        if (match_hint and not won) or (not won and len(controls) != len(proposals)):
            raise ValueError("inconsistent control")
        rows.append(
            {
                "key": q["key"],
                "available": len(proposals),
                "matched_reference": match_hint,
                "solved": won,
                "controls": controls,
            }
        )
    return rows, cert.fragments


def run(root, exe, workers):
    plan = read(root / "plan.json")
    if checksum(exe) != plan["verifier"]:
        raise ValueError("wrong verifier")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for family in plan["families"]:
            folder = root / family
            dest = folder / "search" / "automatic"
            dest.mkdir(parents=True, exist_ok=False)
            cert = Certificates(setup(folder, "expanded")[0])
            questions = harder(folder)
            jobs = [(folder, questions[i : i + 8]) for i in range(0, len(questions), 8)]
            rows = []
            for trials, fragments in pool.map(check_chunk, jobs):
                rows.extend(trials)
                if cert.fragments.keys() & fragments.keys():
                    raise ValueError("repeated proof")
                cert.fragments.update(fragments)
            verification = cert.verify(dest, exe)
            db = TokenDatabase.from_file(dest / "proofs.mm")
            for r, q in zip(rows, questions, strict=True):
                if r["key"] != q["key"]:
                    raise ValueError("misaligned control")
                for trial in r["controls"]:
                    for key, ref in [
                        ("prepare", auxiliary_key(q["observation"], trial["formula"])),
                        ("proof", q["problem"]),
                    ]:
                        if trial[key] and public_key(db.assertions["reuse_" + trial[key]]) != ref:
                            raise ValueError("wrong control certificate")
            write(dest / "trials.jsonl", rows)
            save(
                dest / "status.json",
                {
                    "verification": verification,
                    "trials": checksum(dest / "trials.jsonl"),
                    "cases": len(rows),
                    "solved": sum(r["solved"] for r in rows),
                },
            )
            print(family, len(rows), sum(r["solved"] for r in rows), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=8)
    a = p.parse_args()
    run(a.root, a.metamath, a.workers)
