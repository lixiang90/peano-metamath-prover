"""Compare direct search and an oracle cut, then exhaust all public subformula controls."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

from metamath_generator.model import Node
from metamath_generator.parser import MetamathParser, parse
from metamath_generator.token_mm import TokenDatabase
from v3.extraction.study import library, visible
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.pipeline.measure import search, try_have
from v3.reuse.assets import SOURCE, checksum, schema, write
from v3.reuse.certify import Certificates
from v3.reuse.search import Index, Indexed
from v3.rounds.data import public_state
from .cases import freeze
from .generator import RULES

E, W = 24, 16000


@lru_cache(maxsize=4)
def setup(folder, solver):
    source, meta = library(folder)
    parser = MetamathParser()
    parser.database = parse(SOURCE)
    names = visible(meta, RULES if solver == "expanded" else "base")
    rules = {k: schema(parser, source.assertions[k], k) for k in names if source.assertions[k].kind == "$p"}
    data = SimpleNamespace(source=source, rules=rules, includes=[], db=parser.database)
    return data, parser, Index(parser.database, rules.values())


def copies(index, t):
    """Every proper, distinct visible wff, even an atomic formula."""
    env = Indexed(index, t)
    roots = {t.conclusion, *[h.expr for h in t.hypotheses]}
    seen = {f.args[0] for f in roots}
    for expr in [t.conclusion, *[h.expr for h in t.hypotheses]]:
        for node in expr.args[0].walk():
            if node not in seen and env.accepts(node, "wff"):
                seen.add(node)
                yield Node("|-", (node,))


def with_hint(index, cert, t, hint):
    out = try_have(index, cert, t, hint, E, W)
    prep = out["prepare"]
    finish = out.get("finish", {})
    cost = {k: prep[k] + finish.get(k, 0) for k in ("expanded", "work")}
    if cost["expanded"] > E or cost["work"] > W:
        raise ValueError("overspent on cut")
    return {
        "formula": str(hint.args[0]),
        "won": bool(finish.get("won")),
        "consumed": out.get("consumed", False),
        "prepare": prep["proof"],
        "proof": finish.get("proof"),
        "path": prep["path"] + finish.get("path", []),
        **cost,
    }


def direct(index, cert, t, scale=1):
    row = search(index, t, cert, E * scale, W * scale)
    if row["work"] > W * scale or row["expanded"] > E * scale:
        raise ValueError("overspent on direct search")
    return row


def trial(parser, index, cert, q):
    obs = q["observation"]
    if auxiliary_key(obs, obs["goal"]) != q["problem"] or obs["proved_intermediates"]:
        raise ValueError("not a public root state")
    t = public_state(obs, parser, q["key"])
    baseline = direct(index, cert, t)
    row = {
        "key": q["key"],
        "problem": q["problem"],
        "direct": baseline,
        "controls": [],
        "rescue": False,
        "strict": False,
        "robust": False,
    }
    if baseline["won"]:
        return row
    # Supply only the formula to a fresh solver. Its derivation is private.
    hint = public_state(dict(obs, goal=q["hint"]), parser, q["key"]).conclusion
    options = list(copies(index, t))
    if hint in options or hint == t.conclusion or any(h.expr == hint for h in t.hypotheses):
        raise ValueError("reference is public")
    reference = row["reference"] = with_hint(index, cert, t, hint)
    if not reference["consumed"]:
        return row
    row["rescue"] = True
    row["available_copies"] = len(options)
    for option in options:
        control = with_hint(index, cert, t, option)
        row["controls"].append(control)
        if control["won"]:
            return row
    row["strict"] = True
    row["twice"] = direct(index, cert, t, 2)
    row["robust"] = not row["twice"]["won"]
    return row


def chunk(job):
    folder, solver, questions = job
    data, parser, index = setup(folder, solver)
    cert = Certificates(data)
    results = [trial(parser, index, cert, q) for q in questions]
    return results, cert.fragments


def verify_results(db, rows, requests):
    for r, q in zip(rows, requests, strict=True):
        if r["key"] != q["key"] or r["problem"] != q["problem"]:
            raise ValueError("unpaired results")
        for result in [r["direct"], r.get("twice"), r.get("reference"), *r["controls"]]:
            if not result:
                continue
            if bool(result["proof"]) != result["won"]:
                raise ValueError("missing certificate")
            if result["won"] and public_key(db.assertions["reuse_" + result["proof"]]) != q["problem"]:
                raise ValueError("changed theorem")
            if result.get("prepare"):
                expected = auxiliary_key(q["observation"], result["formula"])
                if public_key(db.assertions["reuse_" + result["prepare"]]) != expected:
                    raise ValueError("changed hint")
        if r["strict"] and (
            len(r["controls"]) != r["available_copies"] or any(t["won"] for t in r["controls"])
        ):
            raise ValueError("incomplete public controls")


def evaluate(root, exe, workers=8, solvers=("expanded",)):
    plan = read(root / "plan.json")
    if checksum(exe) != plan["verifier"]:
        raise ValueError("use the same verifier as during generation")
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for name in plan["families"]:
            folder = root / name
            requests = freeze(folder, plan)
            for solver in solvers:
                dest = folder / "search" / solver
                dest.mkdir(parents=True, exist_ok=False)
                write(dest / "questions.jsonl", requests)
                print(name, solver, len(requests), "frozen", flush=True)
                cert = Certificates(setup(folder, solver)[0])
                jobs = [(folder, solver, requests[i : i + 10]) for i in range(0, len(requests), 10)]
                rows = []
                for answers, fragments in pool.map(chunk, jobs):
                    rows.extend(answers)
                    if cert.fragments.keys() & fragments.keys():
                        raise ValueError("repeated certificate")
                    cert.fragments.update(fragments)
                verification = cert.verify(dest, exe)
                verify_results(TokenDatabase.from_file(dest / "proofs.mm"), rows, requests)
                write(dest / "trials.jsonl", rows)
                status = {k: sum(bool(r[k]) for r in rows) for k in ("rescue", "strict", "robust")}
                save(
                    dest / "status.json",
                    dict(
                        status,
                        cases=len(rows),
                        solver=solver,
                        expanded=E,
                        work=W,
                        verification=verification,
                        trials=checksum(dest / "trials.jsonl"),
                        questions=checksum(dest / "questions.jsonl"),
                    ),
                )
                print(name, solver, status, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--solvers", choices=["expanded", "original"], nargs="+", default=["expanded"])
    args = p.parse_args()
    evaluate(args.root, args.metamath, args.workers, args.solvers)
