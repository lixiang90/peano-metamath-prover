"""Check scoped solutions, their original statements and the budgets independently."""

import argparse
from pathlib import Path

from metamath_generator.token_mm import TokenDatabase
from v3.bridges.search import setup
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import checksum, records, write
from v3.reuse.certify import Certificates
from v3.rounds.data import public_state

from .calculus import Library, Problem, with_dummies
from .data import load
from .verify import verify


def questions(root, split):
    rows = load(root / "data", split, visible=True)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate evaluation question")
    for q in rows:
        if set(q) != {"id", "observation", "family"}:
            raise ValueError("private fields")
        obs = q["observation"]
        if (
            set(obs)
            != {
                "goal",
                "premises",
                "disjoints",
                "proved_intermediates",
                "variable_types",
            }
            or obs["proved_intermediates"]
            or auxiliary_key(obs, obs["goal"]) != q["id"]
        ):
            raise ValueError("changed public state")
    return rows


def exact_statement(assertion, observation):
    """Use the actual public tokens as well as the order-invariant exclusion key."""
    return (
        assertion.expression == ("|-", *observation["goal"].split())
        and [h.expression for h in assertion.essential]
        == [("|-", *formula.split()) for formula in observation["premises"]]
        and assertion.variable_types == observation["variable_types"]
        and {tuple(sorted(p)) for p in assertion.disjoints}
        == {tuple(sorted(p)) for p in observation["disjoints"]}
    )


def check(rows, assertions, caps, observations=None):
    def claim(k):
        return assertions["reuse_" + k]

    for r in rows:
        if set(r["results"]) != set(caps):
            raise ValueError("unpaired methods")
        for strategy, result in r["results"].items():
            limit, budget = caps[strategy]
            if not (0 <= result["work"] <= budget and 0 <= result["expanded"] <= limit):
                raise ValueError("overspent")
            proof = result["proof"]
            if bool(proof) != result["won"]:
                raise ValueError("missing certificate")
            if proof and (
                claim(proof).kind != "$p" or public_key(claim(proof)) != r["id"]
            ):
                raise ValueError("wrong theorem was certified")
            if (
                proof
                and observations is not None
                and not exact_statement(claim(proof), observations[r["id"]])
            ):
                raise ValueError("literal public statement changed")


def publish(folder, cert, rows, caps, exe, observations=None):
    folder.mkdir(exist_ok=True, parents=True)
    text = "\n".join(
        [
            cert.data.source.isolated_source(),
            *cert.data.includes,
            *cert.fragments.values(),
            "",
        ]
    )
    path = folder / "proofs.mm"
    path.write_text(text, encoding="utf-8", newline="\n")
    db = TokenDatabase.from_file(path)
    check(rows, db.assertions, caps, observations)
    approval = verify(path, exe)
    out = folder / "outcomes.jsonl"
    write(out, rows)
    summary = {
        "verification": approval,
        "traces": len(cert.fragments),
        "outcomes": checksum(out),
        "caps": caps,
        "questions": len(rows),
        "wins": {k: sum(r["results"][k]["won"] for r in rows) for k in caps},
    }
    save(folder / "verified.json", summary)
    print(folder, summary["wins"], "/", len(rows), flush=True)
    return summary


def approved(folder, include_proofs=False, observations=None):
    log = read(folder / "verified.json")
    status = log["verification"]
    if not status["logs"] or not status["logs"][-1][2]:
        raise ValueError("proof rejection or missing verification log")
    path = folder / "outcomes.jsonl"
    if (
        checksum(path) != log["outcomes"]
        or checksum(folder / "proofs.mm") != status["sha256"]
        or any(checksum(folder / file) != digest for file, digest, _ in status["logs"])
    ):
        raise ValueError("changed certified data")
    rows = records(path)
    if include_proofs or observations is not None:
        check(
            rows,
            TokenDatabase.from_file(folder / "proofs.mm").assertions,
            log["caps"],
            observations,
        )
    if (
        len(rows) != log["questions"]
        or {k: sum(r["results"][k]["won"] for r in rows) for k in log["caps"]}
        != log["wins"]
    ):
        raise ValueError("incorrect summary")
    return rows


def certify(root, name, exe):
    folder = root / "runs" / name
    plan = read(folder / "plan.json")
    split = plan["split"]
    if (
        checksum(root / "data" / (split + ".public.jsonl")) != plan["public"]
        or checksum(folder / "predictions.jsonl") != plan["predictions"]
        or checksum(exe) != read(root / "warm/plan.json")["verifier"]
    ):
        raise ValueError("changed predictions, public panel or verifier")
    queries = questions(root, split)
    predictions = records(folder / "predictions.jsonl")
    if [r["id"] for r in predictions] != [q["id"] for q in queries]:
        raise ValueError("unpaired solutions")
    for family in ("pa", "k2"):
        data, parser, index = setup(root / "warm" / family, "expanded")
        lib, cert = Library(index), Certificates(data)
        rows = []
        for q, row in zip(queries, predictions, strict=True):
            if q["family"] != family:
                continue
            p = Problem(lib, public_state(q["observation"], parser, q["id"]))
            for res in row["results"].values():
                if not res["program"]:
                    res["proof"] = None
                    continue
                solved = p.replay(res["program"])
                if not solved:
                    raise ValueError("invalid predicted proof")
                actions, depth, middle = solved
                target = with_dummies(p.target, actions)
                key = cert.submit(target, actions, data.rules)
                res.update(
                    proof=key,
                    depth=depth,
                    steps=[a.rule for a in actions],
                    middle=middle,
                    dummy=len(target.variable_types) - len(p.public),
                )
            rows.append(row)
        publish(
            folder / family,
            cert,
            rows,
            plan["caps"],
            exe,
            {q["id"]: q["observation"] for q in queries},
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("names", nargs="+")
    p.add_argument("--metamath", type=Path, required=True)
    a = p.parse_args()
    for name in a.names:
        certify(a.root, name, a.metamath)
