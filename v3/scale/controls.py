"""Prepare public controls: the old challenge, reordering, and redundant proved facts."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
from random import Random

from metamath_generator.token_mm import TokenDatabase
from metamath_generator.unification import substitute_simultaneous
from neural_prover.environment import Tactic
from v3.bridges.search import setup
from v3.generic.study import save
from v3.generic.transfer import read
from v3.pipeline.dataset import auxiliary_key
from v3.reuse.assets import records, write, checksum
from v3.reuse.certify import Certificates
from v3.rounds.data import public_state

from .calculus import Library, with_dummies
from .consequence import implied
from .certify import questions
from .data import HERE, public
from .permutation import reorder
from .verify import verify


def old(root, name):
    path = HERE.parent / "creation" / "results" / "questions.jsonl"
    data = root / "data"
    out = data / f"{name}.public.jsonl"
    if out.exists():
        raise ValueError("existing panel")
    rows = records(path)
    write(out, map(public, rows))
    meta = {
        "n": len(rows),
        "base": "creation",
        "source": checksum(path),
        "public": checksum(out),
        "groups": Counter(q["split"] for q in rows),
    }
    save(data / f"{name}.json", meta)
    questions(root, name)
    print(name, meta)


def extra_facts(lib, target, rng, requested, space):
    """Sample instances from zero-premise theorems, retaining original variables only."""
    candidates = defaultdict(list)
    avoid = set()
    for formula in [target.conclusion, *(p.expr for p in target.hypotheses)]:
        avoid.add(formula)
        for x in formula.args[0].walk():
            label = target.variable_types.get(x.op, lib.types.get(x.op))
            typ = lib.outputs.get(label, label)
            if len(str(x).split()) <= 9:
                candidates[typ].append(x)
                if typ == "var":
                    candidates["term"].append(x)
    sources = [
        s for s in lib.labels if lib.arities[s] == 0 and not lib.rules[s].d_constraints
    ]
    rng.shuffle(sources)
    out = []
    for label in sources:
        if len(out) >= requested or space < 2:
            break
        rule = lib.rules[label]
        if any(not candidates[t] for t in rule.variable_types.values()):
            continue
        args = {
            v: rng.choice(candidates[t]) for v, t in sorted(rule.variable_types.items())
        }
        formula = substitute_simultaneous(rule.conclusion, args)
        cost = len(str(formula).split())
        if cost > min(32, space) or formula in avoid:
            continue
        if not any(x.op in target.variable_types for x in formula.walk()):
            continue
        space -= cost
        avoid.add(formula)
        out.append((formula, Tactic.create(label, args)))
    return out


def noisy(root, base, name, exe, derived=False):
    data = root / "data"
    batch = questions(root, base)
    dest = data / f"{name}.public.jsonl"
    if dest.exists() or checksum(exe) != read(root / "warm/plan.json")["verifier"]:
        raise ValueError("existing panel or changed verifier")
    source = root / "controls" / name
    source.mkdir(exist_ok=True, parents=True)
    versions = {}
    num = Counter()
    rows = {}
    evidence = {}
    for family in ("pa", "k2"):
        db, parser, index = setup(root / "warm" / family, "expanded")
        lib, cert = Library(index), Certificates(db)
        for q in batch:
            if q["family"] != family:
                continue
            rng = Random(f"controls/76107/{q['id']}")
            obs = q["observation"]
            hs = obs["premises"].copy()
            space = 254 - len(obs["goal"].split()) - sum(1 + len(h.split()) for h in hs)
            target = public_state(obs, parser, q["id"])
            sample = implied if derived else extra_facts
            additional = sample(lib, target, rng, min(8 - len(hs), 2), space)
            labels = []
            for i, (fact, tactic) in enumerate(additional):
                if derived:
                    claim = replace(target, name=f"side_{q['id']}_{i}", conclusion=fact)
                    key = cert.submit(with_dummies(claim, tactic), tactic, db.rules)
                    labels.append("reuse_" + key)
                    hs.append(str(fact.args[0]))
                    continue
                # Discharge each distractor independently, with no $e or $d at all.
                scope = {
                    x.op: target.variable_types[x.op]
                    for x in fact.walk()
                    if x.op in target.variable_types
                }
                goal = replace(
                    target,
                    name=f"decoy_{q['id']}_{i}",
                    hypotheses=[],
                    conclusion=fact,
                    variable_types=scope,
                    d_constraints=set(),
                )
                key = cert.submit(goal, (tactic,), db.rules)
                labels.append("reuse_" + key)
                hs.append(str(fact.args[0]))
            num[len(labels)] += 1
            variant = reorder(dict(q, observation=dict(obs, premises=hs)), rng)
            o = variant["observation"]
            variant["id"] = auxiliary_key(o, o["goal"])
            rows[q["id"]] = variant
            evidence[q["id"]] = {
                "source": q["id"],
                "result": variant["id"],
                "facts": labels,
            }
        path = source / family
        path.mkdir(exist_ok=True)
        file = path / "proofs.mm"
        file.write_text(
            "\n".join(
                [
                    db.source.isolated_source(),
                    *db.includes,
                    *cert.fragments.values(),
                    "",
                ]
            ),
            encoding="utf-8",
            newline="\n",
        )
        replay = TokenDatabase.from_file(file)
        for key in cert.fragments:
            fact = replay.assertions["reuse_" + key]
            if fact.kind != "$p" or (
                not derived and (fact.essential or fact.disjoints)
            ):
                raise ValueError("conditional distractor")
        versions[family] = verify(file, exe)
    file = source / "added.jsonl"
    write(file, (evidence[q["id"]] for q in batch))
    write(dest, (rows[q["id"]] for q in batch))
    info = {
        "base": base,
        "n": len(batch),
        "public": checksum(dest),
        "verification": versions,
        "evidence": checksum(file),
        "added": num,
        "derived": derived,
    }
    save(data / f"{name}.json", info)
    questions(root, name)
    print(name, len(batch), num)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("source")
    p.add_argument("name")
    p.add_argument("--metamath", type=Path)
    p.add_argument("--derived", action="store_true")
    a = p.parse_args()
    if a.source == "creation":
        old(a.root, a.name)
    else:
        if not a.metamath:
            p.error("verify every extra premise")
        noisy(a.root, a.source, a.name, a.metamath, a.derived)
