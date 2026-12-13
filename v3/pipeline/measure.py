"""Equal-budget search on training and calibration questions only."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from metamath_generator.model import Hypothesis
from metamath_generator.parser import MetamathParser
from metamath_generator.token_mm import TokenDatabase
from v3.generic.study import save
from v3.generic.trace import public_key
from v3.generic.transfer import read
from v3.reuse.assets import NAME, SOURCE, checksum, records, schema, write
from v3.reuse.certify import Certificates
from v3.reuse.library import load_library
from v3.reuse.search import Index, solve
from .freeze import LIB, statement


def teacher():
    full, values = load_library()
    rules = {r.name: r for r in full.lemmas}
    if list(rules) != list(values):
        raise ValueError("library order changed")
    source = TokenDatabase.from_file(SOURCE)
    text = (LIB/"library.mm").read_text(encoding="utf-8")
    # The compact export first repeats part of the PA+ source, then
    # opens the generated proof scopes. Import only those $p scopes.
    body = text[text.index("${\n$v rl-"):]
    if "$a " in body:
        raise ValueError("extra axiom in lemma scopes")
    data = SimpleNamespace(db=full.database, rules=rules, source=source, includes=[body])
    arms = {"base": Index(data.db, []), "full": full,
            **{n: Index(data.db, [r]) for n, r in rules.items()}}
    return data, arms


def search(index, target, cert, e, w, derived=None):
    if e <= 0 or w <= 0:
        return {"won": False, "expanded": 0, "work": 0, "status": "no_budget", "proof": None, "used": []}
    row, actions = solve(index, target, e, work_limit=w)
    key = cert.submit(target, actions, [r.name for r in index.lemmas], derived=derived)
    return {"won": row["won"], "expanded": row["expanded"], "work": row["checks"]+row["instances"],
            "proof": key, "used": row["used"], "path": row["path"],
            "status": "proved" if key else "work_limit" if row["limited"] else "open"}


def try_have(index, cert, target, hint, e, w):
    first = search(index, replace(target, name=target.name+"-have", conclusion=hint), cert, e, w)
    trial = {"prepare": first}
    if first["won"]:
        extended = replace(target, hypotheses=[*target.hypotheses, Hypothesis("local-have", hint)])
        second = search(index, extended, cert, e-first["expanded"], w-first["work"], first["proof"])
        trial["finish"] = second
        trial["consumed"] = second["won"] and "reuse_"+first["proof"] in cert.fragments[second["proof"]]
    return trial


def collect(item, db, arms, parser, cert, plan, propose=None):
    k, label = item["id"], item["label"]
    raw = db.assertions[label]
    observation, names = statement(raw)
    if observation != item["observation"] or k != public_key(raw):
        raise ValueError("frozen problem changed")
    target = schema(parser, raw, k)
    e, w = plan["expansions"], plan["checks"]
    if propose is not None:
        result = {"id": k}
        hint = propose(arms["full"], target)
        if hint:
            trial = try_have(arms["full"], cert, target, hint, e, w)
            result["have"] = dict(trial, formula=" ".join(names.get(t, t) for t in str(hint).split()[1:]))
        return result
    # The searcher receives only the public statement and the specified library.
    rows = {name: search(index, target, cert, e, w) for name, index in arms.items()}
    result = {"id": k, "arms": rows}
    hint = db.assertions.get(label+"-cut")
    if hint is not None:
        if (hint.kind != "$p" or not hint.disjoints <= raw.disjoints
                or not hint.variable_types.items() <= raw.variable_types.items()
                or [h.expression for h in hint.essential] != [h.expression for h in raw.essential]
                or hint.expression == raw.expression):
            raise ValueError("reference cut escaped public scope")
        formula = schema(parser, hint, hint.label).conclusion
        result["have"] = {"formula": " ".join(names.get(t, t) for t in hint.expression[1:]),
                          "label": hint.label, **try_have(arms["full"], cert, target, formula, e, w)}
    return result


def _batch(job):
    raw, meta, items = job
    data, arms = teacher()
    cert = Certificates(data)
    parser = MetamathParser()
    parser.database = data.db
    tag = items[0]["batch"]
    mm = raw/NAME/tag/"generated.mm"
    if checksum(mm) != meta["batches"][tag]["generated.mm"]:
        raise ValueError("modified generation proof")
    db = TokenDatabase.from_file(mm)
    return [collect(item, db, arms, parser, cert, meta["plan"]) for item in items], cert.fragments


def parallel(items, raw, meta, cert, workers):
    batches = {}
    for row in items:
        batches.setdefault(row["batch"], []).append(row)
    results = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for rows, fragments in pool.map(_batch, [(raw, meta, b) for b in batches.values()]):
            if cert.fragments.keys() & fragments.keys():
                raise ValueError("duplicate proof id")
            cert.fragments.update(fragments)
            results.update((r["id"], r) for r in rows)
            print("measured", len(results), "of", len(items), flush=True)
    return [results[i["id"]] for i in items]


def measure(raw, frozen, dest, verifier, propose=None, *, workers=1):
    meta = read(frozen/"manifest.json")
    data, arms = teacher()
    parser = MetamathParser()
    parser.database = data.db
    if (sha256(" ".join(data.source.source_tokens).encode()).hexdigest() != meta["source"]
            or checksum(LIB/"library.mm") != meta["library"]):
        raise ValueError("formal system or library changed")
    dest.mkdir(parents=True, exist_ok=False)
    result = {"freeze": checksum(frozen/"manifest.json")}
    if propose is None:
        result["arms"] = list(arms)
    cache = {}
    for role in ("train", "calibration"):
        path = frozen/f"{role}.private.jsonl"
        if checksum(path) != meta["cohorts"][role]["private"]:
            raise ValueError("modified cohort")
        cert = Certificates(data)
        logs = []
        directory = dest/role
        directory.mkdir()
        items = records(path)
        if workers > 1 and propose is None:
            logs = parallel(items, raw, meta, cert, workers)
            items = []
        for i, item in enumerate(items, 1):
            tag = item["batch"]
            if tag not in cache:
                mm = raw/NAME/tag/"generated.mm"
                if checksum(mm) != meta["batches"][tag]["generated.mm"]:
                    raise ValueError("modified generation proof")
                cache[tag] = TokenDatabase.from_file(mm)
            logs.append(collect(item, cache[tag], arms, parser, cert, meta["plan"], propose))
            if i % 16 == 0:
                print(role, i, "certificates", len(cert.fragments), flush=True)
        verified = cert.verify(directory, verifier)
        assertions = TokenDatabase.from_file(directory/"proofs.mm").assertions
        for log in logs:
            finals = list(log.get("arms", {}).values())
            if "finish" in log.get("have", {}):
                finals.append(log["have"]["finish"])
            for row in finals:
                if row["won"] and public_key(assertions["reuse_"+row["proof"]]) != log["id"]:
                    raise ValueError("final proof changed the original problem")
        write(directory/"trials.jsonl", logs)
        result[role] = {"verification": verified, "trials": checksum(directory/"trials.jsonl")}
    save(dest/"manifest.json", result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("raw", "frozen", "dest"):
        p.add_argument(field, type=Path)
    p.add_argument("--metamath", type=Path, required=True)
    p.add_argument("--workers", type=int, default=1)
    args = p.parse_args()
    measure(args.raw, args.frozen, args.dest, args.metamath, workers=args.workers)
